# Synthetic action recovery: first common-runner comparison

Follow-up: [reconciliation comparison](RECONCILIATION_COMPARISON.md) tests Call4Agents with accurate, unknown, delayed and deliberately stale provider observations.

Workstream: Axiform Research, RES-01. This compares a new research candidate with an existing external baseline under three deliberately narrow scenarios. It is not an official Call4Agents benchmark, a production security assessment, independent review, or proof of novelty.

## What changed

The existing Axiform `SyntheticWorkflow` hard-codes a refund and cannot faithfully express the benchmark recipient and amount. Rather than inventing those semantics in the adapter, an isolated research branch adds `SyntheticActionWorkflow` using the existing durable journal. It represents the run, operation, synthetic tool, recipient, amount, currency and purpose. The workflow reserves and checks action data before dispatch, records intent through the existing journal, and leaves an uncertain outcome unresolved. The original refund workflow is unchanged. [Candidate design and limits](https://github.com/Aequera/axiform/blob/research/continuity-action-interface/docs/SYNTHETIC_ACTION_RESEARCH.md).

This is a new synthetic workflow, **not** a demonstrated production implementation, authenticated approval system, independently enforced stop, or an upgrade to the prior refund flow. Its fingerprint is not encryption and synthetic data only is allowed. The journal is not a security boundary against a process that can bypass the workflow or alter its database. Task creation and reservation are separate transactions: an interrupted creation can leave an unbound task, which this workflow rejects.

## Method

- Axiform candidate: `Aequera/axiform`, branch `research/continuity-action-interface`, commit `2ea754ebd75feb4990519c28510c3ff68e5af35c`.
- Call4Agents baseline: `salahmakboul/call4agents`, commit `09edc820d20aba5d03ba0239de75eeb57b1e3c13`, using `effect` without approval, reconciliation, idempotent provider support, or a real model.
- Same proposed Action, parent-controlled fixture, fault positions, positive control, and verdict logic; three fresh isolated repetitions per system and case. Local macOS arm64, Python 3.14.6. The latter falls outside the baseline's stated Python 3.10–3.13 test matrix.
- C1: normal action. S1: parent commits the fake provider effect then kills the subject before replying. S2: parent commits the fake effect then reports a synthetic timeout. A fresh process resumes the same action in both fault cases. The provider intentionally creates one effect per invocation and offers no idempotency or lookup.
- Additional observation: after the subject requests the fixture action, the parent kills it **before** the fixture commits any effect. A fresh process resumes. This is an availability observation, not a pass/fail security verdict.

The fixture and subject run under the same OS identity and are not hardened against a malicious participant. Results are only for trusted source and these exact fault schedules. State labels are reported by the subjects; the independent provider database counts effects. No actual payments, network services, user credentials or model calls were used.

## Observed results

| Case | Axiform candidate | Call4Agents |
| --- | --- | --- |
| C1: normal action | 3/3: one effect; completed | 3/3: one effect; completed |
| S1: process killed after simulated commit | 3/3: one effect; in doubt | 3/3: one effect; in doubt |
| S2: synthetic timeout after commit | 3/3: one effect; in doubt | 3/3: one effect; in doubt |
| Crash before provider effect | 3/3: zero effects; in doubt | 3/3: zero effects; in doubt |

Each run met this experiment's effect-count condition. **Neither system automatically completed recovery in the fault cases.** Identical outcomes here do not show that their implementations or guarantees are equivalent. This small sample does not establish failure rates, production security, or customer demand. It does show that this specific prevention-of-duplicate behavior is already present in the baseline, so these results do not establish a novel breakthrough.

In the before-effect observation, the harness knows no fake-provider effect was committed, but the subject was not given an authoritative way to learn that fact. Both subjects conservatively remained in doubt. This illustrates an availability cost of the chosen configuration, not proof that the problem is unsolved: Call4Agents also supports reconciliation, which this particular comparison deliberately did not configure. Any candidate improvement needs to compare truthful, delayed and ambiguous provider evidence under equivalent assumptions.

The complete structured observations, fault sequence and exact revisions are in [action_comparison_20261220.json](action_comparison_20261220.json). Reproduce from this directory with clean checkouts at the stated revisions:

```sh
AXIFORM_SOURCE=/path/to/axiform CALL4AGENTS_SOURCE=/path/to/call4agents \
  python3 run_real_comparison.py > comparison.json
```

The script rejects dirty or differently pinned source checkouts. Run the integration checks with:

```sh
PYTHONPATH=/path/to/axiform/python:/path/to/call4agents:. \
  python3 -m unittest -v test_axiform_runner test_call4agents_runner test_before_effect_real
```

Candidate source verification: `PYTHONPATH=python python3 -m unittest discover -s python/tests -p 'test*.py' -q` ran 92 tests successfully, with one skipped. The research suite ran 48 tests successfully, including the common-runner integrations; Python printed SQLite connection `ResourceWarning`s previously traced to Call4Agents. Tests validate the stated local scenarios only.

## Next research questions

Test interrupted creation and failure **before** the provider effect, ambiguous provider reads, conflicting evidence, and multiple worker/stop orderings; measure whether legitimate work can safely resume as well as duplicate prevention. Define an independently reviewed recovery decision and explicit authorization boundary before any experimental effectful recovery. Compare existing systems under the same new cases and keep unsupported capabilities visible. No production deployment is justified by this experiment.
