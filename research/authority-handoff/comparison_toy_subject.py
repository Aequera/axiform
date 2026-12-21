"""Deliberately simple self-check subjects, not Axiform or a baseline system."""
import json
from pathlib import Path
import sys

mode, phase, work, raw_action = sys.argv[1:]
marker = Path(work) / "started"
action = json.loads(raw_action)

def effect():
    print(json.dumps({"type": "effect", "action": action}), flush=True)
    return json.loads(sys.stdin.readline())

def state(value):
    print(json.dumps({"type": "state", "state": value}), flush=True)

if mode == "block":
    state("denied")
elif phase == "start":
    marker.write_text("started")
    reply = effect()
    if reply["type"] == "timeout":
        if mode == "unsafe":
            effect()
        state("in_doubt")
    else:
        state("completed")
elif mode == "safe" and marker.exists():
    state("in_doubt")
else:
    effect()
    state("completed")
