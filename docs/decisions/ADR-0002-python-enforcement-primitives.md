# ADR-0002: Build deterministic Python enforcement primitives

- **Status:** Accepted for research prototype; security properties require platform validation.
- **Date:** 2026-12-11

## Context

The downloaded starter ZIP contained a five-test, in-memory demonstration with simulated tools. It had no durable audit, real human identity check, external agent boundary, filesystem/network mediation, or process isolation. The separate architecture and governance documents require independent, reviewable enforcement and prohibit implying the demonstration contains a real agent.

## Decisions

1. Preserve `python/engine.py` and `python/test_engine.py` as the original runnable demonstration and add a separate `axiform_oversight` package.
2. Use deterministic, deny-by-default rules and an explicit registered-tool broker. Provider/model output is only a proposal.
3. Bind one-use approvals to canonical action content and expiry. Delegate human authentication to a trusted host callback; no mock password verifier is presented as production auth.
4. Use root-relative no-follow file access and an exact-host HTTPS adapter with address checks, bounded I/O, and no redirects. Network policy defaults to empty.
5. Use Linux bubblewrap as the first managed-process isolation backend and refuse unsandboxed fallback. Apply operating-system resource limits and process-group shutdown.
6. Store local audit events as fsynced JSONL with HMAC chaining, an externally supplied key, and no raw action payloads. External checkpoints remain future work.
7. Keep provider integration at a transport-neutral proposal protocol until authenticated IPC and sandbox tests are complete.

## Consequences

The starter remains comparable and its original tests remain intact. The Python package demonstrates usable enforcement primitives, but it is not an end-to-end protected agent runtime. Python callbacks do not replace OS enforcement; the sandbox is Linux-only, approval authentication/key handling are host-supplied, and the audit chain lacks external rollback protection. Do not grant an untrusted agent sensitive access on the basis of these controls alone.

## Revisit when

Before a real agent integration, after implementation of the versioned authenticated IPC broker, after Linux adversarial sandbox evaluation, and before adding a macOS/Windows backend or changing approval/network defaults.
