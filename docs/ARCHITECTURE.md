# Architecture

## Runtime boundaries

Axiform is a Tauri 2 desktop app. React/TypeScript renders the user interface in the webview. A narrow Rust invoke surface performs privileged operations and returns serializable typed values. Frontend code cannot call a shell or arbitrary filesystem API. The only project import command opens the native directory picker itself; callers cannot supply a path string.

The application core is split into project management, scanner adapters, findings, agent integrations, policy evaluation, privacy rules, evaluation engine, event collection, secure storage, and reporting modules. Each module uses the common model layer. Future features are not considered implemented merely because their module boundary exists.

## Python oversight engine

`python/axiform_oversight/` is the research reference engine. Provider adapters return typed proposals; trusted code evaluates deterministic rules and dispatches registered tools through `ToolBroker`. No unmatched rule means allow: it means deny. The provider receives no broker, approval authority, or audit key. The current protocol is a Python interface only; a versioned, authenticated IPC service and real provider adapter are still pending. The in-process interface does not contain arbitrary code.

Human approval uses an injected host authentication callback, an action digest, a short expiry, a random one-use nonce, and a process-held HMAC key. The sample has no production identity or credential store. Approval is consumed immediately before tool dispatch. Filesystem access is root-relative and rejects symlinks; HTTPS requests require exact host allowlisting, globally routable resolution pinned to the connection, bounded request/response sizes, and no redirects. Both are mediated adapters; they cannot prevent direct syscalls without an OS sandbox.

Managed process execution is Linux-only and requires bubblewrap. It creates an isolated mount/network namespace, exposes selected system runtime directories read-only and the chosen workspace writable, and applies CPU, address-space, file-size, file-descriptor, process-count, output, and wall-clock limits. It refuses to run if bubblewrap is absent. Emergency stop blocks broker requests and terminates tracked process groups. The desktop app does not currently invoke or display this Python runtime.

The local JSONL audit uses HMAC-linked records, restrictive file creation mode, append writes, and `fsync`, and verifies the chain before extension. Raw arguments are excluded. The key is injected, not stored in the log. The chain cannot detect all rollback/replacement attacks without an independently controlled checkpoint.

## Data and storage

SQLite lives in the OS application data directory. Foreign keys are enabled; the database uses WAL and a bounded busy timeout. `schema_migrations` records monotonic versions and SHA-256 checksums so edited historical migrations fail closed. Current tables cover projects, scans, findings, suppressions, audit events, evaluation datasets/cases, and migration metadata. Project import writes a project record and an audit event in the same local database.

The current app does not store credentials. A future secret-bearing integration must use native OS credential storage (Keychain, Credential Manager, or Secret Service) behind a typed secure-storage interface. Credentials may not be copied to SQLite, logs, reports, or frontend storage.

## Permission model

Tauri capabilities grant the app only core window behavior and dialog use. Rust commands should be purpose-specific. Project selection is user-initiated in a native dialog. Future permissions must be explicit and separately reviewable: read project files, discover agent configuration, collect session content, access a model/network endpoint, or modify project files. Discovery must never invoke discovered MCP servers, skills, hooks, or commands automatically.

## Scanning design (Milestone 2)

Scanner adapters will expose a typed request/result contract and run only reviewed, version-pinned tools. Every adapter must define binary provenance, license, invocation arguments, file limits, timeout, cancellation, output-size cap, redaction, and supported platform/version. A scanner receives only a user-selected project root. Traversal must not follow symlinks outside the root, and imported content remains untrusted. Findings include rule, severity, redacted evidence, path/line, remediation, stable fingerprint, and scan identity. Suppression requires a reason. Reports redact secrets by default.

## Application events and network access

Only explicit user actions are logged locally at this stage. No telemetry or network client is present. Future network access must be opt-in, disclosed, and limited to documented integration endpoints. Privacy blocking may only use supported documented extension points; no TLS interception, certificate installation, or bypass of platform/application security controls.

## Branding and presentation

Product strings and color tokens are centralized. All five routes are established. Screens clearly describe missing features; no production view invents findings, token counts, costs, security scores, or events. Demo fixtures, if added later, must be visibly labeled and isolated from production mode.

