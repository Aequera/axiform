# Axiform Control architecture

## Purpose and status

Axiform Control is the research track for mediating actions proposed by AI agents. It is separate from the current Axiform desktop workspace, which does not yet mediate live agents or enforce operating-system isolation. The Python package in `python/` is an early local proof of concept. It is not a secure containment boundary and must not be used to grant an untrusted agent access to sensitive resources.

The security objective is to make a trusted oversight service the only route from a managed agent to explicitly granted capabilities. The agent may propose actions and produce untrusted content; it must not possess tool credentials, approval authority, policy-editing authority, or direct access to protected resources.

## Proposed process boundary

```text
Human operator
      │ authenticated, action-specific decision
      ▼
Trusted oversight service ─────── durable audit sink
      │ policy + capability broker
      ├────────► Filesystem adapter (scoped root)
      ├────────► Network adapter (destination allowlist)
      └────────► Other typed tool adapters
      ▲
      │ bounded, authenticated IPC; proposals only
Untrusted agent process ───────► model/provider endpoint
      │
      └─ OS sandbox limits damage if it reaches the host boundary
```

The service and agent should run as separate OS identities or in a platform sandbox. The agent receives no broker signing keys, approval secrets, unrestricted inherited file descriptors, ambient cloud credentials, or host-wide filesystem mounts. A broker socket should be private to the managed session, authenticated, versioned, length-bounded, and closed when the session stops. The service must validate every message as hostile input.

This architecture only mediates actions routed through its adapters. It cannot claim control over an agent that can reach the same resource through an unmediated path. The launch environment must therefore remove or constrain alternate routes, including inherited credentials, direct network access, shell escape paths, writable shared directories, and user-level IPC. Platform-specific enforcement remains an explicit dependency and must be independently tested.

## Action lifecycle

1. The provider adapter returns a bounded proposal. Provider output is data, never executable authority.
2. The broker validates the protocol version, identity, session, schema, byte limits, and resource references. Invalid or unknown requests fail closed.
3. The policy engine evaluates a normalized action against a versioned policy snapshot. No matching allow rule means deny. Policy evaluation is deterministic and does not call a model.
4. Denied actions are logged and return a non-sensitive reason. Review actions create a canonical action summary and digest.
5. The human approval UI authenticates the operator and presents the exact tool, normalized arguments, resource scope, expected effect, and expiry. Approval binds to the digest, session, policy version, and one-time nonce. Any changed argument requires a new approval.
6. The broker rechecks the policy and session state immediately before execution, consumes the approval once, then invokes a typed adapter with least privilege and explicit limits.
7. The adapter records completion, failure, timeout, or cancellation. Result content is size-limited and treated as untrusted before being returned to the agent.

Approvals should be short-lived, one-use, session-bound, policy-version-bound, and action-bound. Approval is not a blanket permission for future actions. The agent must not be able to call the human authenticator, mint approvals, or spoof the trusted UI.

## Capability and isolation requirements

- **Filesystem:** grants name a canonical root and operations. Resolve paths relative to an already-open root handle; reject traversal, special files, and symlink escapes. Enforce per-file, aggregate-byte, and operation limits. Use platform APIs that avoid time-of-check/time-of-use races. A path string check alone is insufficient.
- **Network:** deny by default. If enabled, proxy requests through a broker that enforces scheme, hostname, port, DNS resolution, redirects, response size, and time limits. Revalidate resolved addresses at connection time and block loopback, link-local, private, and metadata-service ranges unless a narrowly documented policy permits them. Do not give the agent a direct network route around the proxy.
- **Processes:** run the agent under a dedicated low-privilege identity, with a minimal environment, closed inherited handles, bounded CPU/memory/process count, wall-clock deadline, and platform-enforced sandbox. Never expose a generic shell tool as a convenience capability.
- **Secrets:** keep provider and tool credentials in the trusted service or OS credential store. Pass only scoped, short-lived credentials to a specific adapter when necessary. Do not put secrets in prompts, agent-visible environment variables, audit records, or reports.
- **Shutdown:** set a durable stop state, reject queued and new actions, cancel adapter work, close broker channels, and terminate the managed process group/job/container. Report if termination cannot be confirmed. A UI toggle alone is not an emergency stop.
- **Audit:** append policy decisions, approval lifecycle, adapter invocation outcome, shutdown, and integrity events. Exclude raw prompts, file contents, credentials, and full tool arguments by default. Store a canonical digest and safe summary where detailed evidence is not essential.

The exact mechanisms differ across macOS, Windows, and Linux. A capability is not considered implemented until the platform adapter has explicit tests for its boundaries and failure behavior.

## Policy model

Policies should be declarative, typed, versioned, and reviewable. A rule specifies subject/session, action type, resource scope, effect (`allow`, `review`, or `deny`), constraints, and expiry. Explicit deny takes precedence; otherwise the most restrictive matching decision wins. No match is deny. Wildcards and implicit inheritance should be avoided. Policy updates are made by an authenticated human and logged with the prior and new version digests.

Input validation is not authorization. The broker validates schemas and size limits, then the policy engine checks authority, then the adapter enforces the resource boundary again. Each layer must assume the layer before it can fail.

## Audit integrity and recovery

The Python prototype's HMAC chain detects edits only while the key remains secret and available; it does not stop truncation, deletion, rollback to an older valid file, or a compromised host. A future durable design should use an append-only local format with sequence numbers and authenticated chaining, protected key storage, crash-safe writes, and periodic external checkpoints or signed exports under operator control. Verification must detect missing, reordered, duplicated, altered, and truncated records where the checkpoint permits. Audit retention and deletion must be configurable and documented.

## Provider-neutral interface

Provider adapters translate model-specific conversations into a common `AgentProposal` protocol. The provider interface can request a response and return typed proposals; it cannot receive the broker object or invoke a tool directly. Tool adapters implement narrow operations and never accept arbitrary command strings. Provider selection must not change policy semantics, approval semantics, or the sandbox boundary.

Version the protocol and reject unknown fields or unsupported versions. Bound message size, action count, conversation length, tool output, and runtime. Treat model output, tool output, retrieved documents, and all imported content as untrusted; prompt injection defenses are not a substitute for broker enforcement.

## Security invariants

1. All managed external effects pass through a brokered capability or are blocked by the OS sandbox.
2. The agent cannot approve its own actions, alter effective policy, or access oversight secrets.
3. Unknown actions, malformed requests, unavailable policy state, and broker errors fail closed.
4. Human approval authorizes one displayed action for one session and a short interval.
5. Shutdown prevents new work and attempts to stop work already in progress.
6. Audit records contain enough evidence to explain decisions without collecting unnecessary sensitive content.
7. Provider/model changes cannot silently widen authority.

## Validation gates

Before any real agent integration, require unit and property tests for canonicalization, policy precedence, approval replay/tampering/expiry, concurrent requests, broker shutdown races, and audit recovery. Then run adversarial integration tests in disposable sandboxes: direct filesystem access, symlink/path traversal, alternate network routes, DNS rebinding, credential discovery, forged IPC, oversized messages, process spawning, resource exhaustion, prompt injection, approval substitution, and shutdown races. Publish the exact environment, cases, results, known failures, and limitations. Passing a test suite is evidence for tested cases, not proof of universal containment.

## Current implementation gaps

The Python package has a typed broker, deny-by-default policy, in-memory action-bound approvals, simulated preserved starter tools, a local fsynced HMAC audit file, root-relative workspace helper, restricted HTTPS helper, provider-neutral proposal interface, and Linux/bubblewrap managed-process runner with resource limits and process-group termination. The approval authenticator is injectable, not a real OS-backed identity check. The provider and broker are not connected through hardened IPC; the desktop app does not invoke this runtime; no real model is integrated. There is no external audit checkpoint, cross-platform sandbox, or independent review. These gaps keep the prototype unsuitable for production containment.
