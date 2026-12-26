# Idempotency retention and replay trial

Workstream: Axiform Research. Scope: synthetic provider behavior after a committed effect and lost reply. Branch: `research/provider-fence-trial-20261222`.

## Question

When an external effect may have committed but its reply was lost, under which conditions does retrying create a duplicate?

## Method and results

`idempotency_replay_trial.py` models a provider that stores idempotency keys, action payloads, results, and an expiration time beside its synthetic effect log. Four tests passed on Python 3.14.6 with resource warnings treated as errors:

1. Replaying the same key and same action within retention returns the saved result and does not create a second effect.
2. Reusing a live key with a changed payload returns a conflict and does not create another effect.
3. Retrying the same action with a new key creates a second effect.
4. Retrying the old key after its retention window expires creates a second effect.

Run from the directory containing the file:

```sh
python3 -W error::ResourceWarning -m unittest -v idempotency_replay_trial
```

## Finding and limits

A same-key retry is safe in this toy only while the provider’s key record remains active and the action payload matches. New keys and expired keys permit duplicates. The model’s retention duration and payload rules are invented test-fixture behavior; they do not describe a specific provider. This is not a real API test and does not establish provider guarantees. Before recovery, a real adapter would need verified provider documentation for key scope, retention, concurrency, payload matching, and how to query or replay outcomes.

The test addresses duplicate effects only. It does not replace the separate provider-fence requirement for enforcing stop or revocation.
