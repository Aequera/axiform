# Provider-side fence trial

Workstream: Axiform Research. Scope: local synthetic concurrency experiment. Base: `research/recovery-epoch-trial-20261222` at `d622ccbe7b69c389125f53489207f433dae4702c`.

## Question

A local check can approve a recovery ticket, then pause before sending it to a provider. If stop or revocation occurs during that gap, can a provider-side fencing token block the stale request?

## Method

`provider_fence_trial.py` models a local coordinator and a synthetic provider. The provider atomically serializes each simulated effect with its active per-action epoch. A deterministic event barrier pauses a dispatch after local preflight and before the provider call.

## Results

Five tests passed on Python 3.14.6:

1. Normal authorized action succeeds (positive control).
2. An acknowledged provider fence blocks a request that passed local preflight before revocation.
3. A local revoke with a deliberately lost, unacknowledged provider fence does not block the stale request.
4. If the simulated effect wins provider ordering before the fence, it occurs before revoke-and-fence returns; the fence blocks later requests.
5. Fencing one action does not block another action.

Run:

```sh
python3 -m unittest -v provider_fence_trial
```

## Interpretation and limits

The model supports a narrow conclusion: local epochs alone cannot close the gap between preflight and an external side effect. A provider boundary that atomically enforces a current fence can reject a stale request after the fence is acknowledged. If revocation cannot be acknowledged at that boundary, the coordinator must report uncertainty; it cannot claim that no later effect will occur. An action already ordered before the fence may complete.

This is a threaded, in-process simulation, not a multi-process test. The provider shares an idealized atomic fence and effect boundary. It does not implement durable epochs, authenticated identity, provider-specific APIs, crash recovery, idempotency, or a production stop mechanism. No real system or network was contacted. It establishes no new security guarantee for Axiform or any provider.

## Next experiment

Model two coordinator processes sharing durable epoch state, then inject crashes between local revocation, provider-fence request, provider acknowledgement, and effect recording. Keep the provider fence contract explicit and test the unavailable/unknown outcomes. A real provider adapter should remain out of scope until its documented fence/idempotency semantics are verified.
