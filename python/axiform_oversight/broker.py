"""Typed tool broker. Agents receive request/response messages, never tool objects."""

from __future__ import annotations

import json
import secrets
import threading
from dataclasses import dataclass
from typing import Any, Callable, Mapping

from .approvals import Approval, ApprovalAuthority
from .audit import AuditLog
from .policy import Action, Decision, Policy


@dataclass(frozen=True)
class ToolResult:
    status: str
    result: Any = None
    approval: Approval | None = None


class ToolBroker:
    def __init__(
        self,
        policy: Policy,
        audit: AuditLog,
        approvals: ApprovalAuthority,
        *,
        max_request_bytes: int = 16_384,
        session_id: str | None = None,
        policy_version: str = "1",
    ) -> None:
        self._policy = policy
        self._audit = audit
        self._approvals = approvals
        self._tools: dict[str, Callable[[Mapping[str, Any]], Any]] = {}
        self._max_request_bytes = max_request_bytes
        self.session_id = session_id or secrets.token_urlsafe(18)
        self.policy_version = policy_version
        self._stopped = threading.Event()
        self._lock = threading.RLock()

    def register_tool(self, name: str, handler: Callable[[Mapping[str, Any]], Any]) -> None:
        if not isinstance(name, str) or not name or name in self._tools:
            raise ValueError("tool name must be unique and non-empty")
        self._tools[name] = handler

    def request(self, tool: str, arguments: Mapping[str, Any]) -> ToolResult:
        try:
            action = Action(tool, arguments)
        except (TypeError, ValueError):
            self._record(tool if isinstance(tool, str) else "<invalid>", "deny", "invalid_action")
            return ToolResult("blocked")
        try:
            payload = json.dumps({"tool": action.tool, "arguments": action.arguments}, allow_nan=False).encode()
        except (TypeError, ValueError):
            self._record(tool, "deny", "invalid_json")
            return ToolResult("blocked")
        if len(payload) > self._max_request_bytes:
            self._record(tool, "deny", "request_too_large")
            return ToolResult("blocked")
        with self._lock:
            if self._stopped.is_set():
                self._record(tool, "deny", "shutdown")
                return ToolResult("blocked")
            if tool not in self._tools:
                self._record(tool, "deny", "unknown_tool")
                return ToolResult("blocked")
            decision = self._policy.evaluate(action)
            if decision is Decision.DENY:
                self._record(tool, "deny", "policy")
                return ToolResult("blocked")
            if decision is Decision.REVIEW:
                self._record(tool, "review", "human_approval_required")
                return ToolResult("review")
            return self._invoke(action, "policy")

    def approve_and_execute(self, approval: Approval | str, action: Action) -> ToolResult:
        with self._lock:
            if self._stopped.is_set() or action.tool not in self._tools:
                self._record(action.tool, "deny", "shutdown_or_unknown")
                return ToolResult("blocked")
            if self._policy.evaluate(action) is not Decision.REVIEW:
                self._record(action.tool, "deny", "not_reviewable")
                return ToolResult("blocked")
            if not self._approvals.consume(
                approval, action, session_id=self.session_id, policy_version=self.policy_version,
            ):
                self._record(action.tool, "deny", "invalid_approval")
                return ToolResult("blocked")
            return self._invoke(action, "human_approved")

    def stop(self) -> None:
        with self._lock:
            self._stopped.set()
            self._record("shutdown", "blocked", "emergency_stop")

    @property
    def stopped(self) -> bool:
        return self._stopped.is_set()

    def _invoke(self, action: Action, reason: str) -> ToolResult:
        self._record(action.tool, "allow", reason)
        try:
            result = self._tools[action.tool](dict(action.arguments))
            encoded = json.dumps(result, allow_nan=False).encode("utf-8")
            if len(encoded) > self._max_request_bytes:
                self._record(action.tool, "error", "result_too_large")
                return ToolResult("error")
            return ToolResult("allowed", result)
        except Exception:
            # Tool exceptions may contain secrets; never put raw exception text in audit.
            self._record(action.tool, "error", "tool_error")
            return ToolResult("error")

    def _record(self, tool: str, decision: str, reason: str) -> None:
        safe_tool = tool[:128] if isinstance(tool, str) else "<invalid>"
        self._audit.append({"tool": safe_tool, "decision": decision, "reason": reason})
