# Recovery evidence: provider guarantees and an in-flight trial

Workstream: Research, RES-01. This is documentation research and a local synthetic experiment, not an integration, production guarantee, independently reviewed finding, or evidence of novelty. Sources were checked 2026-12-20; provider terms and API versions can change.

## What provider documentation establishes

| Evidence or behavior | What documentation says | Consequence for recovery research |
| --- | --- | --- |
| Stripe Search API | Stripe says search data is not immediately available for read-after-write flows; propagation can be delayed during outages. List APIs have their own scope and pagination limitations. [Stripe Search](https://docs.stripe.com/search) | A missing search result cannot establish that a recently submitted action never happened. Do not infer that any list operation is automatically a complete negative proof. |
| Stripe API v1 idempotency | Stripe documents same-key, same-parameter retry behavior while the key is retained; keys can be removed after they are at least 24 hours old, and a reuse after removal is treated as a new request. It caches the first response after endpoint execution begins, including 500 responses. API v2 differs. [Idempotent requests](https://docs.stripe.com/api/idempotent_requests), [advanced error handling](https://docs.stripe.com/error-low-level) | A key is useful only within the right API version, operation, request identity, scope and retention assumptions. It is not an everlasting guarantee; a cached response is not necessarily proof the business operation completed. |
| Stripe API v1 server errors | Stripe calls a 500 outcome indeterminate and says not to retry with a new key until the original outcome is resolved. Provider reconciliation can produce webhooks but does not necessarily resolve every operation. [Advanced error handling](https://docs.stripe.com/error-low-level) | Treat an error or timeout as uncertain rather than as proof of no effect. Webhook evidence needs verification and correct operation/account binding; no webhooks were tested here. |
| Amazon EC2 reads | EC2 documents eventual consistency: immediately describing a newly created resource can return `NotFound` despite successful creation. [EC2 eventual consistency](https://docs.aws.amazon.com/ec2/latest/devguide/eventual-consistency.html) | A negative EC2 read can be stale; delay and backoff are useful operational practices but do not, by themselves, prove final nonoccurrence. |
| Amazon EC2 client tokens | Selected operations support client-token idempotency; scope varies by Region and sometimes Availability Zone. [EC2 idempotency](https://docs.aws.amazon.com/ec2/latest/devguide/ec2-api-idempotency.html) | Do not generalize a token guarantee to every EC2 API, region or zone. Bind and validate the exact scope. |
| DynamoDB reads | Strongly consistent reads reflect prior successful writes for supported tables/local indexes; global secondary index reads are eventually consistent. AWS also notes read-committed isolation does not prevent a later modification. [DynamoDB consistency](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html) | Even an accurate current read cannot by itself prove that an already accepted but unfinished action will not commit later. This is an inference from the documented semantics, not a claim that DynamoDB offers an external-effect receipt. |

None of these documents authenticates an arbitrary receipt or provides a universal cross-provider negative proof. A system must separately establish identity, operation/account/tenant, permissions, semantics and timing. Provider guarantees must be confirmed for the exact API version and operation; do not plug this research into live systems without design review.

## Controlled in-flight experiment

`inflight_evidence_trial.py` uses a local fake provider and barriers. The first request is accepted but held **before** it commits. A direct read of the fake provider's committed ledger correctly finds no effect. Three strategies then run under identical initial conditions:

| Strategy | Observed effects | Meaning |
| --- | --- | --- |
| Blindly retry after the empty read | 2 | Retry commits, then the original is released and also commits. |
| Hold and do not retry | 1 | The original can still commit; waiting did not cancel it. |
| Retry under the fake provider's same-key guarantee | 1 | The second request joins the first, and both receive its single result. |

These are single deterministic fixture runs, not real Stripe, EC2, or DynamoDB behavior. The fake idempotency fixture reserves keys indefinitely and does not model real provider key expiry, scope, crashes, multi-region behavior, or malicious users. It cannot establish that a particular external provider has those properties. An additional check verifies that the fake fixture rejects a reused key with different action parameters.

The experiment distinguishes two issues: a read may be stale, and a read may be accurate *at the moment* while an earlier request remains in flight. Neither alone proves a duplicate would occur in every deployment. Strong enough provider-side idempotency or a documented terminal outcome can change what recovery is safe; the exact conditions must be verified rather than inferred from a status label.

## Practical research direction

Separate a proposed decision into (1) the provider and account, API/version, operation and full request identity; (2) the source and provenance of positive evidence; (3) whether absence is complete and current for that precise scope; (4) whether prior requests are conclusively terminal; (5) whether a same-key retry is supported and within its retention window; and (6) whether current stop state and human authorization permit the action. If any required condition cannot be established, represent it as unknown and do not treat a missing record as permission to issue a fresh action.

This list is a research specification, not an implemented or independently validated enforcement system. Future work should build a synthetic fixture for expiring idempotency, conflicting receipts and in-flight completion, compare established systems with identical provider contracts, and include both duplicate prevention and legitimate completion in results. It should also test authority changes, stop, and recovery decisions jointly. Do not call a new mechanism better until it improves a reproducible baseline without relying on stronger hidden assumptions.

## Checks

`python3 -m unittest -v test_inflight_evidence_trial` passed 4 local tests on macOS arm64, Python 3.14.6. The combined local research suite passed 55 tests; Python emitted SQLite `ResourceWarning`s previously traced to Call4Agents' ledger connection creation. No independent review, production provider calls or external security testing occurred.
