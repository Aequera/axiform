# Remote stop and uncertain outcomes: exploratory trial

## Research question

What can a local stop establish about an action already handed to another service, and what can the operator know if that service's response is lost? The scenarios are deterministic, local fixtures—not real remote calls, experiments on live providers, an original discovery, or evidence of production safety.

## Local fixture

`remote_stop_trial.py` models a deliberately simple, cooperative service with one queued operation, a commit, optional cancellation before commit, and a lookup that may be unavailable. The fixture does not model real networking, concurrency, durable storage, unreliable or dishonest receipts, cancellation races, timeouts, idempotency, authentication, or service-specific guarantees. All observations are consequences of the authored fixture's rules.

```
python3 remote_stop_trial.py
python3 -m unittest -v test_remote_stop_trial
```

Observed: **6 checks passed**. A local-only stop did not prevent the fixture's queued remote operation from committing. Cooperative cancellation before commit prevented that fixture's effect. A cancellation after commit did not reverse the effect. A lost response after commit could be resolved by lookup when available; when lookup was unavailable, the result remained unknown and the trial did not retry or compensate.

This does not imply a real provider supports cancellation, that cancellation always wins races, that a receipt is fresh or trustworthy, or that a later lookup is definitive.

## Existing Axiform work checked

To avoid treating this as an entirely new problem, `test_existing_continuity.py` separately executes `python/axiform_continuity/services.py` from the existing `codex/continuity-stripe-groundwork` checkout at `65b1658` (local checkout; not a statement about GitHub main). It uses the existing simulated payment fixture, not Stripe or a real provider. With `AXIFORM_CONTINUITY_CHECKOUT` pointing to that checkout:

```
AXIFORM_CONTINUITY_CHECKOUT=/tmp/axiform-continuity-demo python3 -m unittest -v test_existing_continuity
```

Observed: **3 checks passed**. In that fixture, a lost response after commit left a receipt discoverable by lookup; an unavailable fixture could not answer a lookup; and replaying the same request key with the same parameters returned the existing receipt, while different parameters conflicted. These are properties of that fixture, not proof of the behavior or safety of a payment API. They do not test actual broker shutdown, orchestration, real provider retries, or remote cancellation.

## Next useful test

Compare the existing broker and continuity components together in a separate integration test using a documented simulated service adapter. Specify whether stop rejects new work, requests cancellation, waits for in-flight work, and records unknown outcomes. Exercise conflicting observations and races, including late commits and partial failures. Use independent review before calling any mechanism safe. Establish what existing open-source and commercial tools already provide before claiming novelty. Never use real payments or credentials for this study.
