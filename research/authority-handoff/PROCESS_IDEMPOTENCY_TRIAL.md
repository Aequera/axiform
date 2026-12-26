# Separate-process idempotency and lost-reply trial

Workstream: Axiform Research. Scope: synthetic provider retry behavior across OS processes. Branch: `research/provider-fence-trial-20261222`.

## Question

Can two separate coordinator workers safely retry the same mutating request after contention or a crash, when they share an idempotency record at the provider boundary?

## Method and results

`process_idempotency_trial.py` starts spawned worker processes that independently open one SQLite provider-simulator database. The simulated effect and idempotency record commit in one transaction. The crash case exits the worker after commit but before it can return a result.

Three tests passed on Python 3.14.6 with resource warnings treated as errors:

1. Two workers racing with the same key and payload produce one effect; one observes creation and one replay.
2. Reusing the same key with a changed payload produces a conflict without a second effect.
3. A worker crash after effect commit leaves one recorded effect; retrying with the same key returns the saved result without another effect.

Run from the directory containing the file:

```sh
python3 -W error::ResourceWarning -m unittest -v process_idempotency_trial
```

## Finding and limits

The test demonstrates the value of an atomic provider idempotency record across processes in this fixture. The retry result depends on the provider preserving the same key, matching the same payload, and committing the deduplication record atomically with the effect. It does not test retention expiry, multiple hosts, real APIs, network partitions, or provider-specific semantics. It does not prove that any real provider has this guarantee.

AWS documents client-token idempotency for specific EC2 APIs, including parameter-mismatch behavior and regional or zonal scope. That makes provider-specific adapters possible, but it also means an adapter must model the operation’s documented scope rather than assuming one universal retry rule. See the [EC2 idempotency guide](https://docs.aws.amazon.com/ec2/latest/devguide/ec2-api-idempotency.html).

Idempotency addresses duplicate effects. It does not itself enforce stop or revocation; that still requires an applicable provider-side fence or a conservative pending/unknown state.
