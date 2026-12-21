# Synthetic recovery recommendation trial

Workstream: Research / Control. Candidate: `Aequera/axiform` branch `research/recovery-decision-evidence`, commit `d514391ac8b6cc8e91bf47d55a5095eb4b3b79de`, built on synthetic action candidate `2ea754ebd75feb4990519c28510c3ff68e5af35c`. This is a read-only research prototype, not a production decision service, authenticated approval system, provider verifier or executor. [Candidate design](https://github.com/Aequera/axiform/blob/research/recovery-decision-evidence/docs/SYNTHETIC_RECOVERY_DECISION.md).

## What it does

Given synthetic evidence, the component recommends observing a completed action, retrying with the same operation key, waiting, or requesting review. A changed action, conflicting or mismatched receipt, or mismatched provider scope/key requires review. A negative lookup alone, unknown stop state, missing authority or missing provider guarantee does not justify retry. A conditional same-key retry recommendation also requires the asserted guarantee to cover concurrent in-flight requests and the retry's latest possible completion to be strictly before the earliest possible key expiry. Observing a matching completed receipt is read-only, including while stopped.

**It does not validate any of these assertions.** The origin of a receipt, provider's idempotency contract, original key, clock bounds, stop state and authority are passed in by the caller. The function neither sends effects nor enforces anything at dispatch. A test also confirms a previously returned retry recommendation remains unchanged after stop or authority changes; a fresh evaluation returns wait, but is not atomic with any execution. A real system would need provider-specific verification, a trusted identity/approval and stop boundary, durable state, and safe revalidation at dispatch. Until then these outputs must not control real actions.

## Synthetic observations

`test_recovery_candidate_experiment.py` combines the real candidate function with the existing fake provider fixture:

1. With a stated same-key guarantee and the matching fake provider's actual deduplication behavior, the decision recommends retry; a concurrent retry joins the first request, yielding one recorded effect.
2. With no asserted guarantee, the decision recommends waiting; no fixture action is issued by the test.
3. When the caller falsely asserts a guarantee but the fake provider does not implement it, the recommendation still permits a retry and the fixture records two effects. This deliberately demonstrates that input assertions cannot prove external behavior.

These tests have one controlled ordering each. They are not real provider behavior, independent validation, or a demonstration that the prototype improves on Call4Agents. Prior comparison showed Call4Agents already supports same-key/idempotency and reconciliation under its own configured guarantees. There is no evidence here of a novel breakthrough.

## Verification

- Candidate at `d514391`: `PYTHONPATH=python python3 -m unittest discover -s python/tests -p 'test*.py' -q` ran **102 tests**, one skipped.
- Combined research and adapter suite, before the additional test-only commit `d514391`: **58 tests passed**, including three candidate/fixture experiments. Python emitted the previously observed Call4Agents SQLite `ResourceWarning`s. macOS arm64, Python 3.14.6; this version is outside the baseline's stated 3.10–3.13 matrix.
- No external APIs, real credentials, payments or customer data were used. No independent review or other platform run occurred.

Reproduce the candidate/fixture experiment from this directory using the candidate checkout:

```sh
PYTHONPATH=/path/to/axiform/python:. python3 -m unittest -v test_recovery_candidate_experiment
```

## Next steps

Build a source-specific **verification design**, not a caller-supplied `verified=True` flag: define evidence provenance, consistency and completeness, key scope and retention, original-request liveness, and time uncertainty for one documented provider. Test contradictory and late evidence, expiry, and stop/authorization changes between observation and any proposed dispatch. Compare against existing systems using the same real-world assumptions. Seek independent review before implementing effectful recovery or claiming safety.
