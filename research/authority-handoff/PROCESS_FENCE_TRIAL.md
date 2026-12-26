# Two-process durable fence and lost-reply trial

Workstream: Axiform Research. Scope: synthetic local concurrency exercise. Branch: `research/provider-fence-trial-20261222`.

## Question

Across separate OS processes, does a durable provider-side fence reject stale actions, and what happens when an effect commits but its reply is lost?

## Method and results

`process_fence_trial.py` starts a spawned worker process that uses its own SQLite connection. The coordinator and synthetic provider keep separate SQLite databases. The provider serializes a fence check and simulated effect in one database transaction. A crash hook exits the worker immediately after the effect transaction commits and before it can send a reply.

Four tests passed on Python 3.14.6 with resource warnings treated as errors:

1. A provider fence committed before dispatch blocks the worker’s stale request.
2. A durable local revocation without a committed provider fence leaves a stale effect possible; local state remains pending.
3. A provider effect committed before a worker crash remains in the provider log despite the lost reply; a later fence blocks a stale retry but cannot undo the effect.
4. The local revocation and fence status persist in SQLite across new connections.

Run from the directory containing the file:

```sh
python3 -W error::ResourceWarning -m unittest -v process_fence_trial
```

## Finding

The separate-process case supports the earlier narrow result: stale-action rejection depends on the provider atomically enforcing a durable fence with its effect. A local revocation awaiting that provider commit cannot establish that an external action is blocked. A lost response after a committed effect leaves the caller uncertain even though the provider has a record of the effect.

## Limits

The worker is a separate OS process, but this is still one host with local SQLite databases and a synthetic provider. It does not test multi-host coordination, network partitions, a real API, authenticated identity, provider idempotency, or real recovery. The provider’s atomic fence-and-effect transaction is an assumption encoded by the test fixture, not a claim about any real provider. This does not establish production protection or a new security guarantee.
