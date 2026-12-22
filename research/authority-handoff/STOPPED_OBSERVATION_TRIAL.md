# Observing an admitted action while stop remains active

Workstream: Research. This is a local synthetic trial on `research/recovery-durable-stop`, extending the [one-use admission toy](SINGLE_USE_GATE_TRIAL.md). It is not the Axiform product's recovery system, an authenticated receipt verifier, a global stop, or an independently reviewed security boundary.

## Experiment

The toy writes a one-use admission and ticket ID in one local SQLite transaction. A separate SQLite database represents a fake provider. Once stopped, a read-only observer checks the fake provider for a receipt with the admitted ticket, action and expected fixture account. It reports `matching_fixture_receipt`, `unknown`, or `conflict`; it never sends an effect, marks business work complete, reopens the gate or changes the stop. The fake provider implements one effect per ticket with matching parameters by construction; this is a fixture assumption, not a real provider guarantee.

The observed sequence was:

1. One external action was admitted; stop was recorded.
2. Before the simulated provider completed, observation returned `unknown` and stop remained active.
3. The fake provider then committed the already-admitted action. A fresh process observed a matching fixture receipt; stop remained active, reuse of the ticket was rejected, and the provider contained one effect.

Separate checks covered repeated absence, mismatched fixture account or action, duplicate fake-provider commits with the same parameters, and requests to observe unadmitted or local-only tickets. **Five toy tests passed.** Each test used one controlled sequence, not a production race or remote service.

## Existing baseline comparison

Call4Agents at `09edc820d20aba5d03ba0239de75eeb57b1e3c13` was tested separately using its actual effect and reconciliation APIs. In fresh processes, the test wrote one synthetic effect and exited before its result was recorded; the run was then stopped. A fixture callback reported the existing effect, and Call4Agents returned the reconciled result. A new action remained blocked while stopped and the fixture still had one effect. In another case, the process exited before the effect; a callback returned `UNKNOWN`, the outcome remained in doubt, and a new action stayed blocked. **Two baseline tests passed.**

The baseline has materially different behavior: its reconciliation records the result; the toy observer only reports a read-only comparison. These are not a full head-to-head security or performance comparison. Crucially, the baseline already supports reconciling a known effect while stopped. This experiment therefore does not establish that this behavior is new or that Axiform is better.

## Verification and limitations

- `python3 -m unittest -v test_stopped_observation_trial test_single_use_gate_trial test_durable_gate_trial`: **16 tests passed** on macOS arm64, Python 3.14.6.
- `PYTHONPATH=/path/to/call4agents:. python3 -m unittest -v test_call4agents_stopped_observation`: **2 tests passed** using the pinned source. Python 3.14 is outside its previously reported 3.10–3.13 test matrix.
- Combined research suite: **84 tests passed**. The environment emitted the previously observed Call4Agents SQLite `ResourceWarning`s.

The fixture source is trusted by assumption. Matching action/account fields are **not** evidence of authentic origin. There is no verified provider identity, real receipt, authenticated operator, human approval, clock or idempotency retention, or protection against same-user database modification. Stop cannot cancel an external action already in flight. Absence does not establish nonoccurrence, and a matching receipt does not by itself prove an external action is safe, final or reversible. The toy does not resume work or consume a real approval. The local admission journal is not a distributed transaction with the provider.

## Next question

Investigate a provider-specific evidence verification boundary and a durable recovery decision that stays bound to the current stop and authority state. Test delayed, conflicting and unavailable provider observations and a separately authorized continuation. Compare against Call4Agents and other relevant systems under the same assumptions. There is no basis yet to claim novelty, production safety or a breakthrough.
