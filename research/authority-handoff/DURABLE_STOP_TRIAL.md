# Durable stop and process restart: controlled research trial

Follow-up: [one-use admission trial](SINGLE_USE_GATE_TRIAL.md) tests a toy fix for repeated ticket use and exposes the unresolved crash-after-admission case.

Workstream: Research. Branch `research/recovery-durable-stop`, based on `research/recovery-epoch-trial-20261222` after its three trial commits. Scope: research-only local fixtures and reproducible tests. No production changes, network provider, real payment, real human authentication, or actual agent was involved.

## Why this experiment

The previous [in-process trial](EPOCH_GATE_TRIAL.md) found that an authorization change or stop can invalidate a stale ticket under one lock. That lock disappears on process exit and does not handle multiple workers. This trial asks what a shared local journal changes, and checks existing system behavior in separate processes. It is not a full common benchmark or an independent security review.

## Results

| Subject and case | Observed result |
| --- | --- |
| Existing Axiform `ToolBroker` | Stopping the first broker blocked its synthetic action. A fresh process created a new broker with the same fixture session and audit file; it was not stopped and allowed a synthetic action. This is consistent with the broker's instance-scoped in-memory stop; the audit file is not a persisted global stop control. |
| Existing Call4Agents | A run executed a control action, was stopped, and remained stopped when a fresh process reopened the same fixture record. A different new action did not reach the fixture. This is a run-scoped stop, not evidence of global stop across all runs. |
| SQLite toy gate | Stop and a generation change survived fresh processes; a ticket made before stop or before revocation and reauthorization was rejected. Four workers started after a stop acknowledgement were rejected. |
| SQLite toy gate, raced local admissions | In 10 repeated tests, the recorded successful local admissions preceded the recorded stop in the shared SQLite transaction order; a request after stop was rejected. Worker scheduling was not exhaustively controlled and actual overlap was not established. |
| SQLite toy gate, abrupt process exit | A synthetic row inserted in a transaction that exited without commit was absent on reopening. This is a local process exit, not a power-loss or storage-failure test. |
| SQLite toy gate, external action already admitted | The fixture admitted a request, acknowledged stop, then allowed the simulated external action to finish after release. Stop prevented later admissions but did not cancel the already admitted action. |
| SQLite toy gate, replay | A ticket was reusable: two admissions produced two local effects. This toy does not implement one-use approval or duplicate-effect protection. |

The toy's local effect is a row in the same SQLite database and transaction as its admission check. This deliberately strong setup does **not** model an independent external service transaction. Its simulated external provider is a separate file, and illustrates why a local committed stop cannot roll back an already admitted remote request. Tickets are plain test data and can be forged or replayed; authority is an in-memory-style fixture flag stored in SQLite, not authenticated human authorization. The journal is not protected against a malicious same-user process.

## Verification and source pins

- Existing Axiform source: `research/recovery-decision-evidence` at `d514391ac8b6cc8e91bf47d55a5095eb4b3b79de`.
- Call4Agents source: `09edc820d20aba5d03ba0239de75eeb57b1e3c13`. macOS arm64, Python 3.14.6, outside its previously stated Python 3.10–3.13 test matrix.
- `PYTHONPATH=/path/to/axiform/python:/path/to/call4agents:. python3 -m unittest -v test_existing_broker_restart_stop test_call4agents_restart_stop test_durable_gate_trial`: **9 tests passed**. The toy race test was separately repeated 10 times and passed each assertion.
- Combined relevant research suite: **73 tests passed**. Python emitted the previously observed SQLite `ResourceWarning`s from the Call4Agents environment.

The tests are local, with controlled synthetic actions; a pass is limited to the exact setup and assertions. They do not prove liveness, distributed correctness, durable human authority, a provider guarantee, immediate cancellation, or production security. They do not establish novelty: existing Call4Agents and SOUNDGATE already address durable stop/restart in different scopes.

## Next work

Specify and test a durable, one-use action admission and a separate provider-effect protocol with explicit unknown and in-flight states. Compare the same controlled schedules with existing systems without adding enforcement in adapters. Integrate trustworthy identity, stop scope, evidence provenance and idempotency assumptions only after their trust boundaries are designed and independently reviewed. No recommendation from this report authorizes a real effect or a production deployment.
