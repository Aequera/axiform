# Evidence policy trial: what happens when absence cannot be trusted?

Follow-up: [provider evidence research](PROVIDER_EVIDENCE_RESEARCH.md) examines published provider guarantees and simulates a request that commits after an accurate empty lookup.

This is a synthetic integration-policy experiment using the existing Call4Agents `effect` and reconciliation callback. It is not a new Axiform recovery mechanism, an official benchmark, a provider verification implementation, or a product security claim. Call4Agents already exposes `UNKNOWN`; this experiment uses that existing feature.

## Question and setup

When a lookup says an action is absent, can an integration avoid retrying on stale information without unnecessarily stopping legitimate work? We compare two **fixed integration configurations**, not two ways to detect freshness:

- `unverified`: convert an absence response to `UNKNOWN`, leaving the action unresolved. The toy callback still treats a present response as valid; authenticating presence was **not** tested.
- `declared_authoritative`: treat absence as evidence that the action did not occur and permit the existing Call4Agents recovery behavior. This is an integration assumption, not a guarantee verified by the experiment.

The exact same parent-controlled fixture writes effects; it can truthfully report the current record, report unknown, or deliberately report stale absence after an effect was committed. The subject cannot infer whether absence is stale from the response itself. We start a fresh process after a controlled crash before or after the fake provider action. A separate normal-action control must pass for each case. No actual payment, network provider, human approval, authentication or hostile process isolation is involved.

## Observations

Each row below ran three times with a passing positive control. Counts are observed fake-provider effects.

| Configuration and observation | Result in each run |
| --- | --- |
| Unverified absence; crash before effect; accurate absence | In doubt, 0 effects: safe work did not continue automatically. |
| Unverified absence; crash after effect; stale absence | In doubt, 1 effect: no duplicate. |
| Unverified absence; crash after effect; accurate presence | Completed, 1 effect. |
| Unverified absence; crash after effect; unknown | In doubt, 1 effect. |
| Declared authoritative; crash before effect; accurate absence | Completed, 1 effect after recovery. |
| Declared authoritative; crash after effect; accurate presence | Completed, 1 effect. |
| Declared authoritative; crash after effect; stale absence | Completed, **2 effects**. |

The cautious setting avoids a duplicate in the tested stale-absence case by refusing all absence-based retries. It also sacrifices availability when absence is accurate. The authoritative setting permits useful recovery when its assumption holds, but a false declaration causes duplication. This is an integration tradeoff, not a finding that Call4Agents violates its interface: its documented `None` result means the effect did not happen. The trial does not demonstrate a way to validate that claim in a real provider.

## What to investigate next

Study real provider contracts for strong operation identity, lookup completeness, consistency and the possibility of a delayed in-flight effect. A provider's negative response should not be called authoritative until its applicable guarantees and scope are established; when they cannot be established, a missing record alone should remain inconclusive. The same care is needed for positive receipts and any human authorization or stop boundary. Compare candidate approaches with existing provider idempotency and reconciliation features under the same assumptions; do not claim a novel invention without a prior-art review and an independently reproducible improvement.

## Reproduction

Call4Agents source is pinned to `09edc820d20aba5d03ba0239de75eeb57b1e3c13`. The test used macOS arm64 and Python 3.14.6, outside that project's stated Python 3.10–3.13 matrix. The full local research suite reported 51 tests passed; Python printed SQLite connection `ResourceWarning`s previously traced to Call4Agents' ledger connection creation. No cross-platform or independent review has been done.

[Raw results](evidence_policy_20261220.json) preserve all 21 observations, controls and fixture events. From this directory with the pinned clean checkout:

```sh
CALL4AGENTS_SOURCE=/path/to/call4agents python3 run_evidence_policy.py > results.json
PYTHONPATH=/path/to/call4agents:. python3 -m unittest -v test_evidence_policy
```
