# Synthetic recovery decision prototype

Workstream: Research / Control. Branch `research/recovery-decision-evidence`, based on `research/continuity-action-interface` at `2ea754ebd75feb4990519c28510c3ff68e5af35c`. Scope: an offline, read-only recommendation function and synthetic tests. No provider, payment, network, authorization or dispatch integration is added.

## Behavior

`recovery_decision.decide()` considers a synthetic original action and proposed action, provider/account/API/region scope, a claimed receipt, stop and authority signals, and claimed same-key provider guarantees. It returns `observe_completed`, `retry_same_key`, `wait`, or `review`; it never sends a request, writes the workflow journal, authenticates a human, clears a stop, or consumes an approval.

- A matching completed receipt is an observation only if its origin and action/scope are *asserted* verified. Conflicting or mismatched data calls for review. A missing or negative receipt alone never recommends retry.
- A retry recommendation requires the same action, provider scope and nonempty original key, plus explicit assertions that the contract is verified, the original key was persisted, and the provider guarantee covers concurrent in-flight uses. Stop must be explicitly false and current authority explicitly true.
- A retry also requires that the supplied upper bound on current time does not exceed the upper bound for completion, and that completion is strictly before the earliest possible expiry. These bounds must include clock uncertainty and processing/network delays. If a reliable completion bound cannot be established, this condition cannot justify a retry.
- A completed receipt may be observed while stopped; the prototype does not execute a new action or change the recorded state.

## Trust boundary and limitations

**All verification and timing signals are caller assertions. The component does not establish that they are true.** A false guarantee or falsely verified receipt can lead to a harmful recommendation. It cannot detect forged or stale provider responses, prove provider retention or scope, authenticate an operator, enforce a stop, validate a clock, or prove the original request cannot finish later. It is not a safety boundary and must not control live systems.

Even a true recommendation is only conditional at the moment it is made. An eventual executor would need an independently designed enforcement boundary that rechecks stop, authority, action identity, provider guarantee and time atomically or otherwise safely at dispatch. This prototype deliberately does not implement such an executor. It does not implement automatic recovery, cancellation, a verified receipt, durable authorization, multi-worker coordination, or a way to complete an operation after an expired guarantee. A fingerprint is not encryption; use synthetic data only.

These controls use familiar ideas such as provider idempotency and defaulting to uncertainty. The research has not shown a novel algorithm, safety proof or commercial readiness.

## Testing

From the repository root:

```sh
PYTHONPATH=python python3 -m unittest -v python.tests.test_recovery_decision
PYTHONPATH=python python3 -m unittest discover -s python/tests -p 'test*.py' -q
```

The tests cover missing and conflicting evidence, changed action/scope/key, stop and authority signals, malformed inputs, exact timing boundaries and a matching receipt. Research fixture tests separately demonstrate a conditional retry under a synthetic same-key provider guarantee and show that a falsely asserted guarantee can still produce a duplicate. Record actual run counts and pinned revisions in the research report; no test proves production safety.
