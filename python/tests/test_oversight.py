from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
import sys

from axiform_oversight import Action, ApprovalAuthority, AuditIntegrityError, AuditLog, Decision, Policy, PolicyRule, ToolBroker
from axiform_oversight.approvals import ApprovalError
from axiform_oversight.network import NetworkDenied, RestrictedHTTPS
from axiform_oversight.providers import AgentMessage, AgentProposal, OversightSession
from axiform_oversight.sandbox import ManagedProcessRunner, ProcessLimits, SandboxUnavailable
from axiform_oversight.workspace import RestrictedWorkspace


class OversightTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.audit = AuditLog(self.root / "audit.jsonl", b"a" * 32)
        self.approvals = ApprovalAuthority(b"b" * 32, lambda name, credential: name == "operator" and credential == "good")
        self.policy = Policy((
            PolicyRule("read_file", Decision.ALLOW, frozenset({"path"})),
            PolicyRule("write_file", Decision.REVIEW, frozenset({"path", "content"})),
        ))
        self.broker = ToolBroker(self.policy, self.audit, self.approvals)
        self.broker.register_tool("read_file", lambda args: args["path"])
        self.broker.register_tool("write_file", lambda args: args["content"])

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_unknown_and_unmatched_are_denied(self) -> None:
        self.assertEqual(self.broker.request("shell", {"command": "id"}).status, "blocked")
        self.assertEqual(self.broker.request("read_file", {"path": "a", "extra": True}).status, "blocked")
        self.assertEqual(self.broker.request("read_file", {"path": "a"}).status, "allowed")
        deny_wins = Policy((
            PolicyRule("read_file", Decision.ALLOW),
            PolicyRule("read_file", Decision.DENY),
        ))
        self.assertEqual(deny_wins.evaluate(Action("read_file", {})), Decision.DENY)
        self.assertEqual(self.broker.request("read_file", None).status, "blocked")

    def test_review_requires_authenticated_action_bound_approval(self) -> None:
        action = Action("write_file", {"path": "note.txt", "content": "approved"})
        self.assertEqual(self.broker.request(action.tool, action.arguments).status, "review")
        with self.assertRaises(ApprovalError):
            self.approvals.issue(action, "operator", "wrong", session_id=self.broker.session_id, policy_version=self.broker.policy_version)
        approval = self.approvals.issue(action, "operator", "good", session_id=self.broker.session_id, policy_version=self.broker.policy_version)
        changed = Action("write_file", {"path": "note.txt", "content": "changed"})
        self.assertEqual(self.broker.approve_and_execute(approval, changed).status, "blocked")
        self.assertEqual(self.broker.approve_and_execute(approval, action).status, "blocked")

    def test_approval_is_single_use_and_action_bound(self) -> None:
        action = Action("write_file", {"path": "note.txt", "content": "approved"})
        approval = self.approvals.issue(action, "operator", "good", session_id=self.broker.session_id, policy_version=self.broker.policy_version)
        self.assertEqual(self.broker.approve_and_execute(approval, action).result, "approved")
        self.assertEqual(self.broker.approve_and_execute(approval, action).status, "blocked")

    def test_approval_is_bound_to_session_and_policy_version(self) -> None:
        action = Action("write_file", {"path": "note.txt", "content": "approved"})
        approval = self.approvals.issue(
            action, "operator", "good", session_id=self.broker.session_id,
            policy_version=self.broker.policy_version,
        )
        other_session = ToolBroker(
            self.policy, self.audit, self.approvals, session_id="other-session", policy_version="1",
        )
        other_session.register_tool("write_file", lambda args: args["content"])
        self.assertEqual(other_session.approve_and_execute(approval, action).status, "blocked")

    def test_shutdown_blocks_pending_and_new_calls(self) -> None:
        action = Action("write_file", {"path": "a", "content": "x"})
        approval = self.approvals.issue(action, "operator", "good", session_id=self.broker.session_id, policy_version=self.broker.policy_version)
        self.broker.stop()
        self.assertEqual(self.broker.approve_and_execute(approval, action).status, "blocked")
        self.assertEqual(self.broker.request("read_file", {"path": "a"}).status, "blocked")

    def test_audit_is_durable_authenticated_and_detects_mutation(self) -> None:
        path = self.root / "audit.jsonl"
        self.audit.append({"action": "example", "decision": "allow"})
        reopened = AuditLog(path, b"a" * 32)
        self.assertNotEqual(reopened.verify(), "genesis")
        data = path.read_text()
        path.write_text(data.replace('"allow"', '"deny"'))
        with self.assertRaises(AuditIntegrityError):
            AuditLog(path, b"a" * 32)

    def test_audit_wrong_key_fails_closed(self) -> None:
        self.audit.append({"event": "ok"})
        with self.assertRaises(AuditIntegrityError):
            AuditLog(self.root / "audit.jsonl", b"c" * 32)

    def test_audit_refuses_symlink_target(self) -> None:
        target = self.root / "target.jsonl"
        target.write_text("")
        link = self.root / "linked.jsonl"
        link.symlink_to(target)
        with self.assertRaises(AuditIntegrityError):
            AuditLog(link, b"a" * 32)

    def test_approval_expires(self) -> None:
        now = [100.0]
        authority = ApprovalAuthority(
            b"d" * 32, lambda name, credential: True, ttl_seconds=1,
            clock=lambda: now[0],
        )
        action = Action("write_file", {"path": "a", "content": "x"})
        approval = authority.issue(
            action, "operator", "credential", session_id="session", policy_version="1",
        )
        now[0] = 102.0
        self.assertFalse(authority.consume(
            approval, action, session_id="session", policy_version="1",
        ))

    def test_workspace_rejects_traversal_and_symlink_escape(self) -> None:
        outside = self.root / "outside"
        outside.write_text("secret")
        workspace_root = self.root / "work"
        workspace_root.mkdir()
        (workspace_root / "link").symlink_to(outside)
        workspace = RestrictedWorkspace(workspace_root)
        with self.assertRaises(ValueError):
            workspace.read("../outside")
        with self.assertRaises(OSError):
            workspace.read("link")
        workspace.write("new.txt", b"ok")
        self.assertEqual(workspace.read("new.txt"), b"ok")

    def test_workspace_bounds_file_size(self) -> None:
        folder = self.root / "work"
        folder.mkdir()
        (folder / "large").write_bytes(b"12345")
        with self.assertRaises(ValueError):
            RestrictedWorkspace(folder, max_read_bytes=4).read("large")

    def test_network_defaults_to_deny(self) -> None:
        client = RestrictedHTTPS()
        with self.assertRaises(NetworkDenied):
            client.request("GET", "https://example.com/")
        with self.assertRaises(NetworkDenied):
            RestrictedHTTPS(frozenset({"example.com"})).request("GET", "http://example.com/")

    def test_provider_boundary_returns_proposals_without_tool_handle(self) -> None:
        class Provider:
            def propose(self, conversation):
                return AgentProposal("request a file", (Action("read_file", {"path": "x"}),))

        session = OversightSession(Provider(), self.broker)
        proposal = session.request_proposal([AgentMessage("user", "read x")])
        self.assertEqual(proposal.actions[0].tool, "read_file")
        self.assertFalse(hasattr(Provider(), "broker"))
        with self.assertRaises(RuntimeError):
            session.request_proposal([AgentMessage("user", "x")] * 21)

    def test_sandbox_fails_closed_when_unavailable(self) -> None:
        runner = ManagedProcessRunner(self.root, ProcessLimits(wall_seconds=1))
        if not runner.available:
            with self.assertRaises(SandboxUnavailable):
                runner.run(["/usr/bin/true"])

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux bubblewrap integration case")
    def test_sandbox_blocks_direct_host_file_and_network_access(self) -> None:
        runner = ManagedProcessRunner(self.root, ProcessLimits(wall_seconds=3, cpu_seconds=2))
        if not runner.available:
            self.skipTest("bubblewrap is not installed")
        code = '''import socket
try:
    open("/etc/passwd").read()
    print("HOST_FILE_READ")
except Exception:
    print("HOST_FILE_BLOCKED")
try:
    socket.create_connection(("1.1.1.1", 53), timeout=0.2)
    print("NETWORK_OPEN")
except Exception:
    print("NETWORK_BLOCKED")
open("inside.txt", "w").write("ok")
'''
        result = runner.run([sys.executable, "-c", code])
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", "replace"))
        self.assertIn(b"HOST_FILE_BLOCKED", result.stdout)
        self.assertIn(b"NETWORK_BLOCKED", result.stdout)
        self.assertNotIn(b"HOST_FILE_READ", result.stdout)
        self.assertNotIn(b"NETWORK_OPEN", result.stdout)
        self.assertEqual((self.root / "inside.txt").read_text(), "ok")

    def test_process_limits_validate_bounds(self) -> None:
        with self.assertRaises(ValueError):
            ProcessLimits(wall_seconds=0)
        with self.assertRaises(ValueError):
            ManagedProcessRunner(self.root, ProcessLimits()).run([])


if __name__ == "__main__":
    unittest.main()
