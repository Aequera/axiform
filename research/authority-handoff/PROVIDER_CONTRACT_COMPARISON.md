# Provider recovery contract comparison: Stripe and EC2

Workstream: Axiform Research. Scope: documentation review only; no API calls or credentials. Branch: `research/provider-fence-trial-20261222`.

## Question

Do two documented provider idempotency contracts provide enough evidence for an agent recovery controller to safely infer that a timed-out action can be retried or stopped?

## Findings

| Contract | Supported retry behavior | Important boundaries |
| --- | --- | --- |
| Stripe API v1 idempotency | A repeated POST with the same key returns the first saved status and body after endpoint execution begins, including a saved 500. Parameters are checked for consistency. | Keys can be removed after at least 24 hours; after removal, reuse is treated as new. Validation failures and requests that conflict with another in-flight request do not save an idempotent result. |
| AWS EC2 idempotency | Some operations are idempotent by default; many others require a client token. A successful same-token, same-parameter retry does not perform another action. | The supported operation list and token scope matter. EC2 documents regional and zonal scopes. Parameter mismatch is rejected, with Region/AZ distinctions. A request response may arrive before asynchronous work finishes. |

Primary sources: [Stripe idempotent requests](https://docs.stripe.com/api/idempotent_requests) and [AWS EC2 idempotency](https://docs.aws.amazon.com/ec2/latest/devguide/ec2-api-idempotency.html).

## Answer to the recovery question

These contracts can support **duplicate-safe retry for particular operations** when the adapter knows the endpoint, uses the same key and unchanged parameters, stays inside the key’s scope/retention, and interprets the provider’s response correctly. They do not give a general answer for every agent action or provider.

Neither idempotency contract documents a general revocation fence that cancels or blocks an already-issued request. Idempotency and stop are separate concerns. A safe controller still needs a provider-specific stop/fence guarantee or must keep the external outcome pending/unknown.

A timeout is not proof that an action did not happen. For AWS EC2, the docs explicitly describe timeouts and asynchronous completion as cases that can leave success uncertain. For Stripe API v1, repeated requests can return a stored error response; that response needs interpretation under the documented execution conditions rather than blind retry.

## Adapter acceptance checks

Before allowing automated retry for an operation, an adapter should record and test:

1. Exact provider, API version, endpoint, and operation.
2. Whether idempotency is supported by default or requires a token.
3. Token scope, retention, parameter-matching rules, and behavior for concurrent requests.
4. Which response/error cases are saved, retriable, terminal, or unresolved.
5. Whether a response means request acceptance or completed side effect.
6. How stop/revocation is enforced at the provider boundary, if at all.
7. What evidence lets the controller resolve a lost response without making an unsafe second effect.

The contracts reviewed here do not establish item 6 in a general way. Do not turn a successful idempotency check into a claim that stop is enforced.
