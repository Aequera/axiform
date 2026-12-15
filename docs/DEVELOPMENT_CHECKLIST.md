# Development checklist

## Axiform desktop foundation milestone

- [x] Rebrand the local project and working folder to Axiform.
- [x] Preserve the Python oversight engine and its original tests; keep it separate from the desktop runtime.
- [x] Configure cross-platform GitHub Actions for frontend, Rust, desktop-build, and oversight verification.
- [x] Scan repository files for common credential patterns; no matches found. Remove generated Python bytecode before release.
- [x] Run Rust formatting check.
- [ ] Resolve registry DNS through authorized network access.
- [ ] Install npm dependencies and generate/review `package-lock.json`.
- [ ] Resolve Cargo dependencies and generate/review `src-tauri/Cargo.lock`.
- [ ] Pass frontend lint, tests, and production build.
- [ ] Pass Rust check, tests, and Clippy.
- [ ] Launch the actual Tauri desktop app locally.
- [ ] Owner makes `Aequera/axiform` private and confirms repository settings; then configure the matching remote.
- [ ] Review all files and dependency licenses before any source push.
- [ ] Complete the Code Inspector after the desktop foundation passes.

**Current verification:** Python: 20 passed, 1 Linux/bubblewrap integration test skipped on macOS. Rust formatting passed. Repeated npm and Cargo requests still fail DNS resolution; frontend tools and lockfiles are unavailable. Local Tauri launch stopped at `tauri: command not found`. The local `origin` now points to `Aequera/axiform`. The owner reports the repo is private, but GitHub CLI and API metadata still report public; no source has been pushed pending confirmation. CI source changes remain local, and a prior push attempt was rejected because the GitHub OAuth token lacks `workflow` scope.

This checklist tracks the independent oversight research track. A checked item means the deliverable exists in the repository; it does not mean an unfinished control is production-ready.

## Foundation and design

- [x] Keep the desktop workspace and the agent oversight proof of concept clearly distinguished.
- [x] Document proposed process boundaries, security invariants, and current gaps.
- [x] Document governance commitments, decision rights, evidence standards, and release claims.
- [x] Record the initial architecture decision.
- [ ] Define a versioned broker wire protocol and canonical action encoding.
- [ ] Complete a misuse-case review with an external reviewer.

## Core enforcement

- [x] Preserve the five starter tests and add coverage for deny-by-default policy and unknown actions.
- [x] Validate JSON-compatible action data and bound broker request size and mediated file/network/process output.
- [x] Bind prototype approvals to action digest, session, policy version, expiry, and one-use nonce.
- [ ] Replace the injectable prototype authenticator with a reviewed operator authentication mechanism.
- [x] Add replay, action substitution, tampering, and post-shutdown tests.
- [x] Add expiry test; [ ] add concurrency and shutdown-race tests.
- [ ] Ensure policy changes are authenticated, versioned, auditable, and fail closed.

## Process and resource isolation

- [ ] Run agent and trusted broker in separate processes and identities.
- [x] Add a Linux/bubblewrap managed-process runner with CPU, memory, process-count, output, and wall-clock limits.
- [ ] Add and review macOS and Windows sandbox profiles and test effective restrictions.
- [x] Restrict mediated filesystem operations to an explicit root using handle-relative no-follow traversal.
- [x] Add restricted HTTPS mediation with destination, DNS, redirect, response-byte, and time limits.
- [ ] Verify there is no alternate route to protected resources or inherited credentials.
- [x] Implement emergency stop that blocks broker requests and terminates tracked process groups.

## Audit, privacy, and provider interface

- [x] Add durable HMAC audit records and tamper/wrong-key tests.
- [ ] Add externally verifiable checkpoints and truncation/rollback recovery design.
- [ ] Specify audit retention, export, deletion, and sensitive-field redaction.
- [ ] Finalize a versioned provider-independent proposal protocol.
- [ ] Add one real provider adapter only after the isolation and broker gates pass.
- [ ] Keep provider and tool credentials in the trusted process or OS credential store.

## Adversarial evaluation and release

- [ ] Create a threat-driven bypass test matrix and disposable test fixtures.
- [x] Add unit tests for traversal, symlink escape, approval bypass, and shutdown. [ ] Test direct network escape, DNS rebinding, IPC forgery, prompt injection, resource exhaustion, and sandbox escapes in Linux CI.
- [ ] Publish reproducible results, failures, test environment, and limitations.
- [ ] Review dependencies, licenses, provenance, build reproducibility, and update process.
- [ ] Obtain an independent security review before making stable security claims.
- [ ] Publish coordinated vulnerability disclosure instructions before a stable release.

## Current state

The Python suite has 20 passing tests and one Linux/bubblewrap integration test skipped on this macOS host (21 total). It retains simulated tools. Linux/bubblewrap execution and mediated HTTPS are implemented but are not connected to a real agent via IPC. The desktop shell does not integrate this oversight runtime. No macOS/Windows sandbox, production authentication/key provisioning, external audit checkpoint, license selection, or independent review is complete.
