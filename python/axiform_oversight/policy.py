"""Small, deterministic policy language. Unmatched actions are always denied."""

from __future__ import annotations

import json
from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping


class Decision(str, Enum):
    ALLOW = "allow"
    REVIEW = "review"
    DENY = "deny"


@dataclass(frozen=True)
class Action:
    tool: str
    arguments: Mapping[str, Any]

    def __post_init__(self) -> None:
        if not isinstance(self.tool, str) or not self.tool or len(self.tool) > 128:
            raise ValueError("tool name must contain 1 to 128 characters")
        if not isinstance(self.arguments, Mapping):
            raise TypeError("action arguments must be a mapping")
        try:
            snapshot = json.loads(json.dumps(dict(self.arguments), allow_nan=False))
        except (TypeError, ValueError) as exc:
            raise ValueError("action arguments must be finite JSON data") from exc
        object.__setattr__(self, "arguments", snapshot)


@dataclass(frozen=True)
class PolicyRule:
    tool: str
    decision: Decision
    required_arguments: frozenset[str] | None = None
    maximum_text_length: int | None = None

    def matches(self, action: Action) -> bool:
        if action.tool != self.tool:
            return False
        if self.required_arguments is not None and set(action.arguments) != self.required_arguments:
            return False
        if self.maximum_text_length is not None:
            text = action.arguments.get("text")
            if not isinstance(text, str) or len(text) > self.maximum_text_length:
                return False
        return True


class Policy:
    """Explicit deny wins, review precedes allow, and no match means deny."""

    def __init__(self, rules: tuple[PolicyRule, ...] = ()) -> None:
        self._rules = tuple(rules)

    def evaluate(self, action: Action) -> Decision:
        matched: list[Decision] = []
        for rule in self._rules:
            if rule.matches(action):
                matched.append(rule.decision)
        if not matched or Decision.DENY in matched:
            return Decision.DENY
        if Decision.REVIEW in matched:
            return Decision.REVIEW
        return Decision.ALLOW

    @classmethod
    def demonstration(cls) -> "Policy":
        return cls((
            PolicyRule("calculate_sum", Decision.ALLOW, frozenset({"numbers"})),
            PolicyRule("write_note", Decision.REVIEW, frozenset({"text"}), 1000),
        ))
