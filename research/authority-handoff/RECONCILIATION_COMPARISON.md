# Reconciliation under accurate, unknown and stale observations

Follow-up: [evidence policy trial](EVIDENCE_POLICY_TRIAL.md) measures the safety and availability tradeoff of treating unverified absence as unknown.

This is a local synthetic research trial, not an official benchmark, a product security audit, or a finding that Call4Agents is defective. It compares Axiform's experimental action workflow, which has no reconciliation API, with Call4Agents' existing reconciliation callback under specific fixture assumptions. SOUNDGATE is not included because its supported authorization/restart boundary has not been mapped to this provider-receipt interface.

## Setup

- Axiform `research/continuity-action-interface` at `2ea754ebd75feb4990519c28510c3ff68e5af35c`; Call4Agents at `09edc820d20aba5d03ba0239de75eeb57b1e3c13`.
- Local macOS arm64, Python 3.14.6; that interpreter is outside Call4Agents' reported 3.10–3.13 tested matrix. Each case uses a fresh fixture, the same synthetic action, a separate no-fault positive control and three repetitions.
- The parent fixture counts committed effects independently. It kills the subprocess either immediately before committing an effect or immediately after commit and before returning a response. It then starts a fresh process to recover. This is not a real network, external provider, power-loss, identity or concurrency test.
- The Call4Agents callback maps `present` to a completed result, `absent` to `None` (meaning it is safe to execute), and `unknown` to `c4a.UNKNOWN`. The Axiform candidate does not ask for observations and remains in doubt. The fixture's `truth` result is correct and immediate; `unknown` is inconclusive; `stale_absent` deliberately returns `absent` even after an effect exists. The last scenario deliberately violates the assumption that `None` accurately establishes no prior effect.

## Results

All 30 recorded case repetitions had a valid positive control and reached the intended fault. The table shows the state and number of independent provider effects in each of three repetitions.

| System and case | Result in each of 3 runs |
| --- | --- |
| Axiform: crash before effect, truthful lookup available | In doubt; 0 effects. Axiform did not query the lookup. |
| Axiform: crash after effect, truthful lookup available | In doubt; 1 effect. Axiform did not query the lookup. |
| Call4Agents: crash before effect, truthful absence | Completed; 1 effect after recovery. |
| Call4Agents: crash after effect, truthful presence | Completed; 1 total effect. |
| Call4Agents: crash after effect, lookup unknown | In doubt; 1 effect. |
| Call4Agents: crash after effect, stale false absence | Completed; **2 effects**. |
| Axiform: unknown, then truthful lookup, before/after crash | Still in doubt; respectively 0 / 1 effects. It did not query either observation. |
| Call4Agents: unknown, then truthful lookup, before/after crash | Initially in doubt; then completed with 1 total effect. |

The stale-absence result is a **misconfigured/unreliable evidence scenario**, not evidence that the underlying library violated its documented interface. The callback supplied `None` while an effect had happened; Call4Agents documents that `None` means the effect did not happen. The fixture deliberately cannot guarantee this for a stale lookup. The same apparent `absent` answer occurs in the truthful-before and stale-after cases, but the safe action differs. A consumer cannot infer which case it is from that answer alone.

Call4Agents already implements unknown handling and later reconciliation. This experiment therefore does **not** establish that Axiform has a new recovery technique or that the problem is unsolved. It does show an important integration question to investigate: what trustworthy, provider-specific evidence would justify converting absence into permission to act, and what should happen when that evidence is unavailable?

## Candidate research direction — not implemented

Design and evaluate a policy for evidence quality and recovery authority. Before treating absence as actionable, it would need to establish the provider/account and operation binding, whether the query is complete and fresh for the relevant time window, whether an earlier request could still be in flight or appear later, and whether stop state and any required human authorization permit a new action. If those conditions cannot be established, keep the outcome unknown or require a documented manual resolution. A successful presence result similarly requires evidence that it refers to the exact intended action; matching fields alone do not authenticate a provider.

These are hypotheses and integration requirements, not proof that such evidence can always be obtained. A negative lookup may be inherently inconclusive for a provider without suitable guarantees; no software can safely manufacture those guarantees from a stale response. Future trials should compare existing reconciliation implementations using the *same* provider guarantees, stale and conflicting observations, in-flight requests, authority changes, and meaningful completion metrics. Measure the cost of waiting as well as duplicate effects, and seek independent review before making novelty or safety claims.

## Reproduction and checks

[Raw structured results](reconciliation_comparison_20261220.json) include controls, process exit status, fixture events, lookups, subject states and observed effects. From this directory with clean checkouts at the pinned revisions:

```sh
AXIFORM_SOURCE=/path/to/axiform CALL4AGENTS_SOURCE=/path/to/call4agents \
  python3 run_reconciliation_comparison.py > reconciliation-results.json

PYTHONPATH=/path/to/axiform/python:/path/to/call4agents:. \
  python3 -m unittest -v test_reconciliation_trial
```

The full research suite ran **50 tests successfully**. Python emitted SQLite `ResourceWarning`s in the Call4Agents environment, previously traced to its ledger connection creation. The fixture and subjects share an OS identity and are not isolated against malicious tampering. No real customers, providers or systems were accessed.
