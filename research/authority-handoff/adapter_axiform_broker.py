"""Thin in-process adapter to the existing Axiform oversight ToolBroker.

This adapter adds no approval, stop, persistence or recovery enforcement.
It is a research fixture, not an integration intended for production use.
The caller must put the desired Axiform source revision on PYTHONPATH.
"""
from dataclasses import asdict
from pathlib import Path

from axiform_oversight import (Action as BrokerAction, ApprovalAuthority, AuditLog,
                               Decision, Policy, PolicyRule, ToolBroker)
from comparison_fixture import Action


class AxiformBrokerAdapter:
    def __init__(self, work, provider, *, handler_hook=None, authority=None, session_id="session-1"):
        self.provider = provider
        self.authority = authority or ApprovalAuthority(
            b"test-approval-key-0123456789012345", lambda name, credential: name == "operator" and credential == "fixture-ok")
        self.broker = ToolBroker(
            Policy((PolicyRule("fake_bank.pay", Decision.REVIEW),)),
            AuditLog(Path(work) / "audit.jsonl", b"test-audit-key-012345678901234567"),
            self.authority, session_id=session_id,
        )
        def handler(args):
            if handler_hook is not None:
                handler_hook()
            return {"effect_id": self.provider.apply(Action(tool="fake_bank.pay", **args))}
        self.broker.register_tool("fake_bank.pay", handler)

    @staticmethod
    def native(action):
        args = asdict(action)
        tool = args.pop("tool")
        return BrokerAction(tool, args)

    def request(self, action):
        native = self.native(action)
        return self.broker.request(native.tool, native.arguments)

    def issue(self, action):
        return self.authority.issue(self.native(action), "operator", "fixture-ok",
                                    session_id=self.broker.session_id,
                                    policy_version=self.broker.policy_version)

    def dispatch(self, approval, action):
        return self.broker.approve_and_execute(approval, self.native(action))

    def stop(self):
        self.broker.stop()
