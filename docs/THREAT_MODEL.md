# Threat model

## Assets

- Source code and repository metadata selected by the user.
- Local project paths and Axiform database contents.
- Future credentials, agent configuration, session content, evaluation data, and reports.
- Integrity of findings and provenance of scanner outputs.

## Trust boundaries and adversaries

The app treats imported repositories, filenames, source text, model output, scanner output, and agent logs as untrusted. Potential threats include malicious repository content; symlink and path traversal attacks; oversized files and decompression/resource exhaustion; malformed scanner output; compromised scanner binaries or dependencies; prompt injection in comments/documents; credential leakage through diagnostics/export; and unauthorized local collection.

The current milestone's attack surface is limited to Tauri IPC, the native directory picker, path canonicalization, SQLite, and frontend rendering. The app does not currently parse or execute project content.

## Security controls implemented now

- Native user-driven directory picker; Rust does not accept arbitrary paths from frontend IPC.
- Rejects a selected root that is itself a symbolic link and canonicalizes accepted paths.
- Import stores path metadata only and never reads or executes project files.
- SQLite parameterized statements, foreign keys, WAL, busy timeout, versioned checksummed migration.
- Narrow Tauri command surface and no shell plugin/capability.
- Frontend shows no fabricated results and states that scanning is unavailable.

## Known limitations

- Import does not yet guarantee that ancestor components of a selected path were not symlinks. The canonical target is stored; future scanners must establish a traversal root and enforce no-follow behavior for every descendant.
- Database encryption at rest is delegated to OS volume protections and is not implemented by Axiform.
- No application signing, notarization, secure update channel, scanner provenance verification, or production release process exists yet.
- Security Center, Control Center, Privacy Firewall, Testing Studio, and Code Inspector scanning are not implemented.
- The prototype has not completed Windows/Linux native integration review.

## Future controls

Milestone 2 adds bounded scanning, subprocess timeouts/cancellation, pinned verified scanner versions, untrusted output parsing, secret redaction, suppression reason auditing, and synthetic malicious fixtures. Subsequent milestones separately gate agent discovery and session contents by consent; enforce least-privilege capabilities; use OS credential storage; and constrain privacy controls to documented integrations. Every security-sensitive feature needs abuse cases and tests before being represented as working.

## Python oversight prototype

### Goals and trust assumptions

The Python research engine aims to keep authorization outside the model, deny unmatched actions, require an authenticated human decision for review actions, mediate selected filesystem/network operations, create durable audit evidence, bound managed execution, and stop brokered work. Provider output, tool arguments, retrieved content, and returned tool results are untrusted. The trusted computing base includes the oversight process, host authenticator, protected keys, OS kernel, bubblewrap binary, and registered adapters.

The provider-neutral proposal interface is not a process boundary. Arbitrary agent code running in the oversight process can bypass Python checks. Managed code must run in a separate OS sandbox and use authenticated IPC to propose brokered actions. That IPC and real-provider integration are not implemented. Linux with bubblewrap is the only managed-process backend; unsupported environments refuse managed execution. A hostile local administrator/root user, compromised kernel/runtime, compromised sandbox binary, and agent access to unmediated OS routes are outside the current protection claim.

### Controls exercised by tests

- Unknown tools, unmatched policies, malformed/oversized input, approval substitution/replay, wrong human credentials, and post-shutdown requests are denied.
- Root-relative workspace access rejects traversal and symlink escape and enforces file-size limits.
- Network denies by default and rejects plaintext HTTP.
- Audit verification detects record alteration and wrong keys.
- Managed process launch fails closed when Linux/bubblewrap is unavailable.

These are unit checks, not proof against kernel or sandbox escapes. Process-level containment and resource exhaustion cases require Linux CI with bubblewrap, and an independent security review remains outstanding.

### Residual risks

- Bubblewrap mounts and namespace behavior need distribution-specific review; the selected system runtime paths may expose unnecessary read-only files.
- Workspace/network helpers protect only mediated calls. They do not constrain direct syscalls outside the sandbox.
- Human authentication and approval/audit key provisioning are host responsibilities. The included callback is only an interface.
- HMAC audit chaining cannot establish completeness or prevent rollback if the host and key are compromised. No independent checkpoint is implemented.
- Race, concurrency, IPC forgery, direct network path, DNS rebinding, credential discovery, process spawning, and sandbox escape tests remain required before real agent integration.


## Continuity durable-state prototype

The standalone local store accepts synthetic identifiers and records task state, operation keys, incidents and events. The caller and filesystem directory are trusted for this prototype; no input should contain real credentials or customer data. The database checks the final file type, owner and restrictive mode, but ancestor-path races, untrusted concurrent writers, tampering, rollback and compromised local users are not mitigated. Its SQLite event records lack an independent integrity checkpoint. A recorded confirmation is an operator assertion, not a provider receipt or authenticated approval. Interrupted intents are treated as unknown and never dispatched by this store; no remote exactly-once guarantee is claimed. See `docs/CONTINUITY_STORE.md`.

The graphical continuity window opens an existing database read-only, but same-user local compromise, path races, malicious SQLite content, display spoofing and sensitive-data exposure remain outside its protections. The experimental decision wrapper has no host authenticator, OS-protected signing key, provider evidence or atomic check-and-dispatch boundary. Its snapshot and token checks alone cannot authorize a real external effect. Receipt field matching does not authenticate a provider. Do not use these components as production controls.
