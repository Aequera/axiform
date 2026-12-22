# Durable fence acknowledgement trial

Workstream: Axiform Research. Scope: synthetic durable-state exercise. Base: `research/provider-fence-trial-20261222`.

## Question

Can a coordinator preserve a revocation across restart while provider fencing is unavailable, and recover safely once the provider becomes reachable?

## Method and results

`durable_fence_trial.py` stores epoch, stopped state, and fence status in SQLite. A second coordinator object reopens the same database to model restart. A synthetic provider has a separate in-memory fence and effect boundary.

Five tests passed on Python 3.14.6:

1. A revocation marked pending survives coordinator reconstruction and denies new tickets. An already in-flight old ticket can still reach an unfenced provider, so the external outcome remains unknown.
2. A restarted coordinator can finish a pending fence when the provider returns; the old ticket is then rejected.
3. An acknowledged fence survives coordinator reconstruction in local state and rejects the old ticket in the provider simulation.
4. An effect ordered before the fence remains recorded.
5. Provider unavailability leaves durable state pending after a timeout.

Run:

```sh
python3 -m unittest -v durable_fence_trial
```

## Limits

This is not a multi-process test. Reconstructing a coordinator object exercises SQLite persistence but not independent OS processes, process races, file locking under contention, or crash consistency. The provider is an in-memory fake and does not survive process restart. Its fence acknowledgement and effect serialization are idealized. The result demonstrates no production guarantee and uses no real identity or provider.

## Finding

A persisted local stop can reliably deny new local tickets in this model, but it cannot by itself prevent a stale in-flight request at an external provider. When provider fence acknowledgement is unknown, the safe modeled state remains pending; restart can retry the fence. The implementation must preserve this distinction between durable local stop and externally enforced stop.

## Next step

Move from object reconstruction to two separate OS processes and a provider simulator with durable independent state. Inject termination at each boundary: local epoch commit, provider fence request, provider fence commit, response delivery, and effect commit. Check that a lost response is treated as unknown and that replaying a fence is safe.
