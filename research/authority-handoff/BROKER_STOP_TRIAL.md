# Existing Axiform broker: stop and approval timing

## Scope

This is an initial, controlled behavioral check of `python/axiform_oversight/broker.py` at the source tree containing the GitHub main base `f729068d89054e144c105eebd92fe16b617e17a1`. It exercises Axiform's own existing prototype, not multi-CaMeL, an actual external service, production infrastructure, a model or an independently reviewed benchmark. The registered test tool appends to an in-memory list only. No code in the broker was modified.

The broker's `approve_and_execute()` holds a lock while consuming the approval and calling the registered handler. `stop()` uses the same lock. `ApprovalAuthority` binds an approval to action arguments, session and policy version, and consumes it once. This prototype exposes a broker-wide stop; it does not expose a general per-approval revocation API. Therefore these checks concern stop ordering, not a full study of distributed revocation or a stale remote authorization service.

## Procedure and observed results

Run from the repository root:

```
PYTHONPATH=python python3 -m unittest discover -s research/authority-handoff -p test_broker_stop_trial.py -v
```

Observed on local macOS/Python 3.14: **3 passed**.

1. Stop returns before execution is attempted: an already-issued approval is blocked and no mock effect occurs.
2. A body is changed after approval: the changed action is blocked and no mock effect occurs.
3. The approved handler begins and waits on a test event; another thread starts calling stop while the handler is held. Stop does not return during the held interval. When the test releases the handler, the mock effect occurs, the action returns allowed, and then stop returns.

The third observation is consistent with the broker's serialization: the action had already entered the handler, so the stop takes effect after that handler returns. It is **not evidence that an action began after stop returned**, an exploit, or a violation of a documented guarantee that already-started actions are cancelled. Nor does this experiment reproduce a real network transfer, a crash, remote cancellation or a time-of-check/time-of-use exploit. The scheduling test uses events and a bounded wait; it is one controlled execution, not a statistical timing study.

## Why it matters

The meaningful product/research question is which behavior the operator is promised when requesting an emergency stop: prevent new actions, interrupt work already running, cancel queued remote work, or recover effects already committed. These are separate properties. A broker cannot undo an external action merely by returning a local stop state; some services cannot cancel a committed operation. A handler that never returns could also delay this particular serialized stop path, subject to details of the actual handler and deployment.

Next research should specify stop semantics and ownership for each effect boundary, include independently reviewed cases and remote service emulators, track when an action was accepted/committed/cancelled, and test bounded stop latency, already-dispatched requests and ambiguous outcomes. Any cancellation or compensation must be designed and independently validated for each service. Do not claim universal or instant shutdown.
