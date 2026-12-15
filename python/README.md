# Axiform Python oversight prototype

Axiform Control is a research track for an independent AI oversight engine. It places deterministic policy and human approval between an agent and mediated tools. The model does not police itself.

Python 3.10+; standard library only.

## Run

From this directory:

```sh
python3 -m unittest discover -v
python3 engine.py
```

`engine.py` and `test_engine.py` preserve the downloaded v0.1 simulated demonstration and its original five tests. `axiform_oversight/` is the expanded reference architecture. Tests in `tests/` exercise its enforcement boundaries.

## Implemented in the prototype

- Deterministic deny-by-default policy and typed broker for registered tools.
- Provider-neutral proposal interface; providers return untrusted proposed actions and receive no broker object.
- Action-bound, session-bound, policy-version-bound, expiring, one-use human approvals. Authentication delegates to a trusted host callback; no production identity provider is included.
- Root-relative filesystem mediation with no-follow traversal and size limits.
- Default-deny HTTPS mediation with exact host allowlisting, public-address checks, address pinning, bounded responses, and no redirects.
- Durable JSONL audit records with a local HMAC chain and `fsync`. The key is supplied and protected separately by the host.
- Linux managed-process runner requiring bubblewrap, with isolated networking/mounts, resource limits, wall-time enforcement, and process-group termination. It fails closed if unavailable.
- Emergency stop blocks broker requests and terminates tracked managed children.

## Limits

This is a research prototype, not production security software. Linux plus bubblewrap is the only managed execution backend; macOS and Windows execution fail closed. The broker API is not itself a security boundary: arbitrary agent code must run outside the trusted oversight process under an OS sandbox, and effects must pass through authenticated IPC and broker adapters. That IPC protocol and real provider integration are not implemented yet.

The host must provide real human authentication and protected key provisioning. A local HMAC chain cannot detect coordinated replacement/rollback if an attacker also controls the key; an independent checkpoint is not implemented. Workspace/network helpers do not constrain code that bypasses them. No independent security review has been completed.

See [Control architecture](../docs/CONTROL_ARCHITECTURE.md), [threat model](../docs/THREAT_MODEL.md), [governance](../docs/GOVERNANCE_FRAMEWORK.md), and the [development checklist](../docs/DEVELOPMENT_CHECKLIST.md).
