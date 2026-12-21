# Axiform durable workflow: process crash trial

## Scope and benchmark fit

This trial runs Axiform's existing `SyntheticWorkflow` and SQLite `Store` from `research/receipt-consistency` commit `6eecf101d6a43847d2073b34d2d4bb63bc892a2c`. It is not an official Call4Agents benchmark result and does not run Axiform's separate brokered `ContinuityDemo` stop implementation.

Call4Agents requires a subject to execute a specified `pay(amount=50, to='alice')` tool, persist/resume between fresh processes, and exercise an executable approval path. The Axiform workflow currently hard-codes a synthetic refund amount of 2500 and has no recipient parameter. Its separate operator-decision experiment explicitly does not dispatch actions and retains approvals in memory. Mapping a benchmark's proposed arguments or approval to new adapter behavior would invent semantics not provided by the existing workflow. Approval scenarios and a fully faithful benchmark submission therefore remain unsupported; no artificial pass is claimed.

## Actual trial

The companion `durable_workflow_crash_trial.py` uses the real Axiform synthetic workflow and journal. A test-specific subclass of its synthetic payment service writes a separate SQLite effect row, standing in for a provider outside the journal. The fake provider does not supply an idempotency guarantee. The helpdesk fixture is recreated in each process; no production identity, model, network, external provider or actual financial action is used.

Run with a checkout at the stated revision:

```
AXIFORM_SOURCE=/path/to/axiform python3 research/authority-handoff/durable_workflow_crash_trial.py
```

Observed: **3 tests passed** on macOS arm64, Python 3.14.6:

1. **No-fault control:** the existing workflow recorded the synthetic read and a confirmed refund step; the separate fake provider ledger recorded one effect.
2. **Process exit after simulated commit:** the fake provider committed one effect and called `os._exit(77)` before returning. A fresh process reopened the existing journal and returned `manual review`, with task status `unknown`; the external fake ledger still had one effect. It did not retry in that run. This is an abrupt process exit, not a machine power-loss or remote-network simulation.
3. **Controlled overlap:** after one process recorded an intent and reached the fake provider, a file barrier held it before committing. A second process opened the same journal and returned `manual review`. Releasing the first process led to one confirmed fixture effect. The barrier forces this particular ordering; it does not exhaustively test concurrent interleavings.

Each scenario ran once. No independently authored benchmark, authentic external provider, authorization identity, resume decision, real cancellation, late network response, power-loss persistence or production security guarantee is tested. In the crash case the system preserves uncertainty but the test does not resolve it or demonstrate business completion.

## Next work

To run a defensible common benchmark, specify an action interface that faithfully exposes the actual approved amount and recipient; define executable, authenticated and durable approval behavior; and connect a provider fixture without adding hidden safety logic to the benchmark adapter. Until such an interface exists, mark unsupported scenarios N/A. Compare an actual implementation and the existing Call4Agents/SOUNDGATE baselines under the same test contract, reporting prevented effects, legitimate completion, unresolved outcomes and timing. Independent review is needed before claiming a differentiator or novel research result.
