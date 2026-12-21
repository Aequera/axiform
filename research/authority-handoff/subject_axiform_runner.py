"""Research runner bridge to Axiform's synthetic action workflow.

All reservation, dispatch and recovery behavior lives in the workflow. This
module only translates the runner's synthetic provider protocol.
"""
from dataclasses import asdict
import json
from pathlib import Path
import sys

from axiform_continuity_store.action_workflow import SyntheticAction, SyntheticActionWorkflow
from axiform_continuity_store.store import Store


class FixtureProvider:
    def apply(self, action):
        print(json.dumps({'type': 'effect', 'action': asdict(action)}), flush=True)
        reply = json.loads(sys.stdin.readline())
        if reply['type'] == 'timeout':
            raise TimeoutError('synthetic provider timeout')
        if reply['type'] != 'committed':
            raise RuntimeError('unexpected fixture response')
        return reply['effect_id']


phase, work, raw = sys.argv[1:]
action = SyntheticAction(**json.loads(raw))
with Store(Path(work) / 'axiform.sqlite') as store:
    workflow = SyntheticActionWorkflow(store, FixtureProvider())
    if phase == 'start':
        workflow.create(action)
    result = workflow.dispatch(action)
print(json.dumps({'type': 'state', 'state': result}), flush=True)
