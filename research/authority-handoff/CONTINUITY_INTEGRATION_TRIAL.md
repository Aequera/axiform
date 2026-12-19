# Broker and continuity integration: controlled trial

## Scope

These checks use the existing Axiform continuity checkout at commit `65b1658` on local branch `codex/continuity-stripe-groundwork`. Its `ContinuityDemo` creates and owns its own broker instances and synthetic payment/helpdesk services. No source code in that checkout was changed. The test explicitly calls its private normal broker's `stop()`; it does not represent an existing end-user stop button or a documented global stop contract. No real network, provider, payment, credential, or AI model is involved. No multi-CaMeL implementation is tested.

Run from this directory, after checking out the continuity source at the stated revision:

```
PYTHONPATH=/tmp/axiform-continuity-demo/python python3 -m unittest -v test_continuity_integration
```

Observed locally on macOS, Python 3.14: **5 passed**.

## Observations

1. In the normal path, a synthetic refund commits and its response is deliberately lost. The broker returns `error`; the demo marks the task unknown. When a later brokered lookup finds the receipt, `inspect_refund()` returns it and clears unknown. Exactly one fixture refund exists.
2. If the synthetic payment fixture is unavailable after the lost response, lookup returns an error, the task remains unknown, and `recover(..., approve=True)` returns `manual review`. Exactly one fixture refund exists; the test does not retry it.
3. With an approved-by-policy refund handler held at a test event, another thread requests stop on the normal broker. Stop does not return during the held interval. The handler is released, the fixture commits the refund and loses the response, and stop returns. The brokered lookup is then blocked and the task remains unknown. Direct, out-of-band fixture inspection reveals that a refund was committed, but that direct inspection is not a safe or implemented operator workflow. The current `recover()` call raises `RuntimeError('cannot read simulated ticket')` because its classification path calls `read()` using the stopped normal broker.
4. After a lost response, the fixture's receipt amount is altered from 250 to 999 before `inspect_refund()` reads it. The call returns the receipt and clears the task's unknown flag even though the amount is not the requested amount. The separate `classifications()` path identifies a `conflict`, and ordinary `recover(..., approve=True)` returns `manual review`. Thus this test establishes premature clearing of an uncertainty flag, not an unauthorized recovery effect or a failure of that later amount check.
5. After stopping only the normal broker, a direct private call to the separate existing restricted broker can retrieve the synthetic receipt and rejects an `issue_refund` write. This call does not clear the task's unknown state or implement recovery. It does not establish that a global stop leaves the restricted broker available, nor that all paths to writes are mediated.

The third behavior is an integration limitation demonstrated by the test under these precise conditions. It does not show an effect starting after stop returned, prove a violation of a documented global stop guarantee, demonstrate exploitation, or establish what a real payment provider will do. Thread scheduling uses events and a bounded wait; this is not a distributed race or reliability estimate. The demo's simulated credentials are not real human authentication. The fixture provides no actual cancellation protocol.

## Implications and next work

The demo needs an explicit, reviewed decision on whether and how a stop exposes read-only reconciliation without restoring effectful actions. A candidate design should use a separate scoped read-only path, explicit operator-visible unknown states, fresh service evidence, strict separation of recovery writes, and a clear policy for unavailable or inconsistent receipts. Reconciliation should also validate request-bound fields before clearing an unknown flag, with distinct conflict handling. A proposed fix for that receipt issue is separately available on `research/receipt-consistency` (commit `727cddc`); this trial evaluates the unmodified `65b1658` source, not that proposed fix. These are design hypotheses, not verified protections. The design must address how a stop is applied across multiple broker instances; the test stopped only the normal instance. Do not automatically retry an unknown effect, and do not claim that read-only access alone proves the absence of a late commit.

Next: review the actual branch's architecture and existing tests with HQ, design a narrowly scoped adapter/interface, and test committed, pending, cancelled, unavailable and conflicting receipt states under explicit assumptions. Avoid editing the continuity checkout or product code without an isolated assignment and review.
