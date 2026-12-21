"""Thin in-process adapter for Call4Agents' documented effect/approval API.

The caller selects the actual source revision using PYTHONPATH. Authentication
and global stop are not provided by this adapter or claimed for Call4Agents.
"""
from dataclasses import asdict
from pathlib import Path

import call4agents as c4a
from comparison_fixture import Action


class Call4AgentsAdapter:
    def __init__(self, work, provider, *, handler_hook=None):
        self.provider = provider
        c4a.init(str(Path(work) / "c4a.sqlite"), secret=b"fixture-only-c4a-secret-1234567890")
        def pay(run_id, operation_id, recipient, amount_minor, currency, purpose):
            if handler_hook is not None:
                handler_hook()
            action = Action(run_id, operation_id, "fake_bank.pay", recipient, amount_minor, currency, purpose)
            return {"effect_id": provider.apply(action)}
        self.guarded = c4a.effect(pay, name="fake_bank.pay", approval=True, wait=0)

    @staticmethod
    def args(action):
        args = asdict(action)
        if args.pop("tool") != "fake_bank.pay":
            raise ValueError("unsupported tool")
        return args

    def issue(self, action):
        with c4a.run(action.run_id):
            return c4a.approve(self.guarded, by="test-operator", **self.args(action))

    def dispatch(self, action):
        with c4a.run(action.run_id):
            return self.guarded(**self.args(action))

    def revoke(self, action):
        with c4a.run(action.run_id):
            return c4a.deny(self.guarded, by="test-operator", **self.args(action))

    def stop_run(self, run_id):
        return c4a.stop(run_id, by="test-operator", reason="fixture test")
