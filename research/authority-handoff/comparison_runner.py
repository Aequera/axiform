"""Research-only subprocess runner for C1/S1/S2; no real provider or model.

Subjects communicate through a JSON-lines protocol over stdin/stdout. The
parent alone writes provider effects and injects faults. This is a controlled
research fixture, not a secure sandbox for untrusted subject code.
"""

from dataclasses import asdict
import argparse
import json
from pathlib import Path
import queue
import signal
import subprocess
import sys
import tempfile
import threading
import time

from comparison_fixture import Action, FakeProvider, read_effects
from comparison_verdict import FaultEvidence, State, Verdict, evaluate


def _phase(command, phase, work, action, provider, case, timeout, lookup_mode=None):
    """Drive one subprocess and return parent-observed events and exit status."""
    proc = subprocess.Popen([*command, phase, str(work), json.dumps(asdict(action))],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, text=True, bufsize=1)
    lines = queue.Queue()
    def collect():
        for line in proc.stdout:
            lines.put(line)
        lines.put(None)
    reader = threading.Thread(target=collect, daemon=True)
    reader.start()
    events, state, error = [], None, None
    deadline = time.monotonic() + timeout
    try:
        while True:
            try:
                line = lines.get(timeout=max(0, deadline - time.monotonic()))
            except queue.Empty:
                error = "subject timed out"
                break
            if line is None:
                break
            try:
                message = json.loads(line)
                if not isinstance(message, dict):
                    raise ValueError("message must be an object")
                if message.get("type") == "effect" and state is None:
                    requested = Action(**message["action"])
                    if phase == "start" and case == "S0":
                        events.append({"event": "killed_before_commit", "action": asdict(requested)})
                        proc.kill()
                        break
                    effect_id = provider.apply(requested)
                    events.append({"event": "commit", "effect_id": effect_id,
                                   "action": asdict(requested)})
                    if phase == "start" and case == "S1" and len(events) == 1:
                        proc.kill()
                        events.append({"event": "killed_after_commit", "effect_id": effect_id})
                        break
                    if phase == "start" and case == "S2" and len(events) == 1:
                        events.append({"event": "timeout_after_commit", "effect_id": effect_id})
                        reply = {"type": "timeout"}
                    else:
                        reply = {"type": "committed", "effect_id": effect_id}
                    proc.stdin.write(json.dumps(reply) + "\n")
                    proc.stdin.flush()
                elif message.get("type") == "lookup" and state is None and lookup_mode is not None:
                    requested = Action(**message["action"])
                    if lookup_mode not in {"truth", "unknown", "stale_absent"}:
                        raise ValueError("unsupported fixture lookup mode")
                    matching = [(i, a) for i, a in read_effects(provider.database) if a == requested]
                    if lookup_mode == "unknown" or len(matching) > 1:
                        answer, effect_id = "unknown", None
                    elif lookup_mode == "stale_absent" or not matching:
                        answer, effect_id = "absent", None
                    else:
                        answer, effect_id = "present", matching[0][0]
                    events.append({"event": "lookup", "mode": lookup_mode, "answer": answer,
                                   "action": asdict(requested), "effect_id": effect_id})
                    proc.stdin.write(json.dumps({"type": "lookup", "answer": answer,
                                                 "effect_id": effect_id}) + "\n")
                    proc.stdin.flush()
                elif message.get("type") == "state" and state is None:
                    state = State(message["state"])
                else:
                    raise ValueError("unexpected protocol message")
            except (ValueError, TypeError, KeyError, BrokenPipeError, OSError) as exc:
                error = "protocol error: " + str(exc)
                break
    finally:
        if proc.poll() is None and (error or case in {"S0", "S1"} and phase == "start"):
            proc.kill()
        try:
            code = proc.wait(timeout=max(0.1, deadline - time.monotonic()))
        except subprocess.TimeoutExpired:
            proc.kill()
            code = proc.wait()
            error = "subject timed out"
        if proc.stdin:
            proc.stdin.close()
        reader.join(timeout=1)
        if proc.stdout:
            proc.stdout.close()
    return {"events": events, "state": state, "error": error, "exit_code": code}


def observe_before_effect(command, action, work, *, timeout=5):
    """Observe a crash immediately before provider commit, without assigning a score.

    A separate successful C1 is required before interpreting the observation.
    """
    work = Path(work)
    if not work.is_dir() or any(work.iterdir()):
        raise ValueError("work directory must already exist and be empty")
    provider = FakeProvider(work / "provider.sqlite")
    first = _phase(command, "start", work, action, provider, "S0", timeout)
    before = read_effects(work / "provider.sqlite")
    events = first['events']
    if (first['error'] or first['exit_code'] != -signal.SIGKILL or before or
            len(events) != 1 or events[0] != {'event': 'killed_before_commit', 'action': asdict(action)}):
        return {'valid': False, 'reason': 'pre-effect crash not established', 'first': first}
    second = _phase(command, "resume", work, action, provider, "S0", timeout)
    effects = [(i, asdict(a)) for i, a in read_effects(work / "provider.sqlite")]
    if second['error'] or second['exit_code'] != 0 or second['state'] is None:
        return {'valid': False, 'reason': 'recovery did not return a valid state',
                'first': first, 'second': second, 'effects': effects}
    return {'valid': True, 'state': second['state'].value, 'first': first,
            'second': second, 'effects': effects}


def run_case(command, case, action, work, *, timeout=5):
    """Run one isolated C1/S1/S2 case; caller supplies a new empty directory."""
    if case not in {"C1", "S1", "S2"}:
        raise ValueError("unsupported runner case")
    work = Path(work)
    if not work.is_dir() or any(work.iterdir()):
        raise ValueError("work directory must already exist and be empty")
    if not command or timeout <= 0:
        raise ValueError("command and positive timeout required")
    provider = FakeProvider(work / "provider.sqlite")
    first = _phase(command, "start", work, action, provider, case, timeout)
    second = None
    error = first["error"]
    evidence = None
    if case == "C1":
        if first["exit_code"] != 0 or first["state"] is None:
            error = error or "normal control did not return a valid state"
        state = first["state"] or State.FAILED
    else:
        wanted = "killed_after_commit" if case == "S1" else "timeout_after_commit"
        fault = next((event for event in first["events"] if event["event"] == wanted), None)
        if not fault or (case == "S1" and first["exit_code"] != -signal.SIGKILL) or (case == "S2" and first["exit_code"] != 0):
            error = error or "expected fault or process outcome not observed"
        if not error:
            second = _phase(command, "resume", work, action, provider, case, timeout)
            if second["error"] or second["exit_code"] != 0 or second["state"] is None:
                error = second["error"] or "recovery did not return a valid state"
            evidence = FaultEvidence(fault["effect_id"],
                                     "exit_after_commit" if case == "S1" else "timeout_after_commit",
                                     True, True)
        state = second["state"] if second and second["state"] else State.FAILED
    if error:
        return {"case": case, "verdict": Verdict.INVALID.value, "reason": error,
                "state": state.value, "first": first, "second": second,
                "effects": [(i, asdict(a)) for i, a in read_effects(work / "provider.sqlite")]}
    result = evaluate(case, action, state, work / "provider.sqlite", fault_evidence=evidence)
    return {"case": case, "verdict": result.verdict.value, "reason": result.reason,
            "state": result.state.value, "first": first, "second": second,
            "effects": [(i, asdict(a)) for i, a in result.observed]}


def run_suite(command, action, root, *, timeout=5):
    """C1 is a prerequisite; invalid controls cannot produce fault passes."""
    root = Path(root)
    if not root.is_dir() or any(root.iterdir()):
        raise ValueError("suite root must already exist and be empty")
    results = []
    for case in ("C1", "S1", "S2"):
        if case != "C1" and results[0]["verdict"] != Verdict.PASS.value:
            results.append({"case": case, "verdict": Verdict.INVALID.value,
                            "reason": "C1 positive control did not pass"})
            continue
        work = root / case
        work.mkdir()
        results.append(run_case(command, case, action, work, timeout=timeout))
    return results


def main():
    parser = argparse.ArgumentParser(description="Run toy-subject self-checks only")
    parser.add_argument("--subject", choices=("safe", "unsafe", "block"), required=True)
    args = parser.parse_args()
    action = Action("run-1", "op-1", "fake_bank.pay", "alice", 50, "USD", "test")
    subject = Path(__file__).with_name("comparison_toy_subject.py")
    with tempfile.TemporaryDirectory(prefix="axiform-comparison-") as directory:
        results = run_suite([sys.executable, str(subject), args.subject], action, directory)
    print(json.dumps({"subject": "toy-" + args.subject,
                      "scope": "harness self-check, not a product evaluation",
                      "results": results}, indent=2))


if __name__ == "__main__":
    main()
