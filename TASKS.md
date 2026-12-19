# Axiform task register

## Receipt reconciliation follow-up — isolated review

| ID | Owner | State | Scope and checks |
| --- | --- | --- | --- |
| CONT-15 | HQ / current Codex session | Review | Separate checkout `/tmp/axiform-receipt-review`, branch `research/receipt-consistency`, base `65b1658`; synthetic `ContinuityDemo.inspect_refund` receipt matching and focused regression coverage only. No provider integration, network, real data, or changes to the original checkout. |
| CONT-16 | HQ / current Codex session | Review | Same isolated checkout, based on CONT-15 commit `727cddc`; synthetic post-stop receipt observation through the existing restricted broker. No resumption or effectful action; matching observations retain unknown status. |
| CONT-17 | HQ / current Codex session | Review | Same isolated checkout, based on CONT-16 commit `9bc51b5`; preserve the original refund amount in the synthetic `refund()` wrapper when an outcome is unknown, a changed amount is requested, or the normal broker blocks dispatch. |
| CONT-18 | HQ / current Codex session | Review | Same isolated checkout, based on CONT-17 commit `0da85f7`; single-process demo-managed broker stop and post-stop read-only observation. No real providers, external calls, or production guarantees. |
| CONT-19 | HQ / current Codex session | Review | Same isolated checkout, based on CONT-18 commit `cc5095c`; route synthetic refund writes through task-bound wrapper, block generic writes for unknown tasks, bind close and reverse to task, and require completed coordinated stop for post-stop refund observation. |

Acceptance: unknown remains set for mismatched or malformed receipts; a matching synthetic receipt clears it; recovery remains manual while unknown; full Python suite passes. Follow-up: independently review receipt binding, verify any real provider's response and identity through a separately designed adapter, and address the distinct stopped-broker reconciliation path. Handoff results are in `STATUS.md`.

CONT-16 acceptance: post-stop observation requires a pending unknown refund; unavailable, absent and mismatched receipts do not clear unknown; restricted broker cannot issue a refund; normal broker stays stopped. This is an observation API rather than a global stop, cross-broker coordinator, provider receipt verification, or production recovery workflow. Independent security and concurrency review remain necessary.

CONT-17 checks are sequential wrapper-level tests. The lower-level generic `action()` interface is not covered by this guard; there is no cross-thread atomicity, durable request binding, production dispatch control or provider guarantee. Those remain design and independent-review work.

CONT-18 acceptance: stop blocks later demo-managed actions on normal and recovery brokers; a previously running synthetic handler may finish before stop returns; pending refund uncertainty survives; restricted broker permits observation but not synthetic writes; unavailable or conflicting data remains unresolved. See `docs/CONTINUITY_STOP_RESEARCH.md`. Independent review, durable state, real identities and cancellation are outstanding.

CONT-19 acceptance: direct generic refund calls cannot bypass task state, a different task cannot be used to close or reverse the unresolved task, and a partial one-broker stop does not unlock the post-stop observation method. The controls remain in-process demo checks, not a complete or durable security boundary. See `STATUS.md` for actual test results.

Workstream names in the owner column designate the accountable function. Individual Codex session owners remain unconfirmed unless explicitly recorded. HQ owns assignment and integration. The founder owns decisions about spending, licensing, visibility, and release.

| ID | Owner | State | Scope and dependencies | Next action and acceptance |
| --- | --- | --- | --- | --- |
| HQ-01 | HQ | Active | Root coordination files and pre-existing coordination changes. Local baseline `main` at `33e9c08`. | Review this reconciliation with the founder and record verified branch, file scope, owner, and handoff for each existing session before reassigning work. |
| HQ-02 | HQ, founder decision | Blocked | Two similarly named GitHub destinations. Source publication and CI depend on destination and scope. | Confirm the canonical remote and its intended visibility before source synchronization. |
| SEC-01 | Security | Blocked | `src/`, `src-tauri/`, and existing verification workflow. npm/Cargo dependencies and native tools unavailable locally. | Run the documented checks on an authorized runner. Record lockfile review, frontend lint/tests/build, Rust tests/Clippy, native launch, and registration results. |
| SEC-02 | Security | Queued | Code Inspector follows SEC-01. The desktop retains the original five-module plan. | Scope reviewed scanner provenance, bounded reads, result handling, and redaction before development. |
| SEC-03 | Security | Planned | Security Center, Control Center, Privacy Firewall, Testing Studio, and release hardening follow verified foundations. Control Center enforcement depends on CTRL-02. | Split into narrowly scoped assignments as milestone gates are met. See the [desktop roadmap](docs/ROADMAP.md). |
| CTRL-01 | Control | Blocked | Existing Linux/bubblewrap integration checks need an authorized Linux runner. | Record reproducible pass, fail, and skip results with runner details and platform limits. |
| CTRL-02 | Control | Queued | Architecture for authenticated IPC, host identity, key provisioning, and defense boundaries. Depends on an agreed threat model and CTRL-01 evidence. | Produce a scoped design review before runtime integration. |
| RES-01 | Research | Queued | First independent oversight evaluation. Control supplies documented behavior and testable interfaces. | Specify baseline, cases, metrics, limitations, and procedure for reproducing results. |
| WEB-01 | Website | Integrated | Existing Site and Cloudflare `axiform.dev` apex routing. Public audience is set and Sites reports domain and TLS active. | Homepage and `/products/` loaded over HTTPS. Copy follow-up is tracked in WEB-02. |
| WEB-02 | Website, HQ drafting | Review | Local Products draft in `website-preview/products.html`, prepared from checkout `main` at `33e9c08`. It covers both products, their pricing direction, and their verified and planned capabilities. | Review copy and mobile/keyboard behavior, then integrate into the existing hosted source. |
| WEB-03 | Website, current HQ session | Review | HQ checkout `main` at `33e9c08`. The local homepage uses ivory, charcoal, and amber. A simulated request moves through policy, review, and a result in the browser. The blocked-deletion and approved-export paths were verified in the browser. | Hosted integration remains open. |

## Assignment and handoff

Before editing, record session owner, workstream, task ID, branch/worktree, base commit, file scope, dependencies, and acceptance checks. Use a dedicated branch or worktree for concurrent development. HQ serializes edits to shared documentation, branding, and CI. Pause when another session owns an overlapping scope. At handoff, report changed files, actual checks and results, unresolved blockers, and the next action. Work states are queued, active, blocked, review, and integrated. Keep research and governance discussion scoped to Control and Research, and send specific engineering tasks through HQ after reconciliation.

## Continuity demo assignment — December 15, 2026

| ID | Owner | State | Checkout, scope, and acceptance |
| --- | --- | --- | --- |
| CONT-01 | HQ / current Codex session | Review | `/tmp/axiform-continuity-demo`, branch `codex/continuity-demo`, base `f729068`; integrate simulated brokered workflows, scenario, documentation and checks. No real services or production claims. |
| CONT-02 | Core agent | Review | `/tmp/axiform-continuity-core`, branch `codex/continuity-core`, base `f729068`; ledger, registry and simulated services only; hand off for integration. |
| CONT-03 | Tests agent | Review | `/tmp/axiform-continuity-tests.2qQGFz`, branch `codex/continuity-tests`, base `7032a4a`; continuity tests only; coordinate interface with HQ. |
| CONT-04 | Oversight review agent | Review complete | Read-only analysis of oversight integration; HQ integrates findings. |

Acceptance: synthetic demo, uncertain outcomes never automatically retried, human-approved recovery, idempotency, conflict and suspicious cases, actual Python test and demo results, explicit limitations.

Handoff: CONT-01 through CONT-04 integrated in the demo branch on December 15, 2026. Checks: continuity and oversight 29 passed / 1 Linux-only skipped; separate engine 5 passed; normal and optimized demo runs passed. Next: independent review of recovery semantics and security assumptions, then decide whether to pursue an actual integration. The prior prototype and other sessions' working files remain untouched.

Continuity review follow-up: simulated conflict approvals now bind to a reviewed ticket snapshot; recovery refuses a changed snapshot. A regression test verifies a mistakenly permissive recovery policy cannot execute the write, and another covers brokered compensation approval and auditing. Remaining: durable state, real identity, external service consistency and independent audit checkpoints.

## Continuity durable-state milestone — December 15, 2026

| ID | Owner | State | Scope and checks |
| --- | --- | --- | --- |
| CONT-05 | HQ / current Codex session | Review | Branch `codex/continuity-durable-state`, base `0234b24`; separate local SQLite continuity foundation, ordered migration, CLI, subprocess restart tests, documentation. No real integrations, secrets, or real customer data. Existing demo remains unchanged. |
| CONT-06 | Storage and security review agents | Review complete | Read-only review of persistence design and failure modes; HQ owns integration and shared files. |

CONT-05 handoff: durable-state prototype implemented for isolated review. Outstanding: connect a durable store to a real workflow and verified provider receipt, operator identity/approvals, authenticated or independently checkpointed audit, conflict handling and a practical UI. Do not use with real customers or payments. CONT-06: read-only storage and security design reviews completed; no source edits from reviewers.

## Continuity workflow and review — December 15, 2026

| ID | Owner | State | Scope and checks |
| --- | --- | --- | --- |
| CONT-07 | Workflow agent | Review | Isolated `/tmp/axiform-workflow-next`, branch `codex/workflow-integration`; integrate durable store into synthetic workflow only. No real providers or automatic retry. |
| CONT-08 | HQ / current Codex session | Review | `/tmp/axiform-continuity-demo`, branch `codex/continuity-workflow-review`, base `be6ae93`; integrate workflow, add read-only terminal review, tests, documentation, and handoff. |
| CONT-09 | Interface reviewer | Review complete | Read-only design review; no edits. |

CONT-07 / CONT-08 handoff: synthetic workflow, durable action journal, queued handoff guard and read-only terminal review are ready for review. The synthetic services are ephemeral, and the terminal view cannot approve or authenticate users. Next: independent review of transactional boundaries; specify durable provider adapters, verified receipts, authenticated operator decisions and a graphical interface before real deployments.

## Operator interface and integration groundwork — December 15, 2026

| ID | Owner | State | Scope and checks |
| --- | --- | --- | --- |
| CONT-10 | GUI agent | Review | Isolated `/tmp/axiform-gui-next`, based on `d3e7524`, Tkinter synthetic read-only review and tests; HQ integrates. |
| CONT-11 | HQ / current Codex session | Review | `/tmp/axiform-continuity-demo`, branch `codex/continuity-operator-ui`, base `d3e7524`; integration, offline receipt validation groundwork and tests. No real integration, network, production approval, or real data. |
| CONT-12 | Auth and adapter reviewers | Review complete | Read-only review of trust and external-effect boundaries. |

CONT-10 / CONT-11 handoff: read-only Tk review, fail-closed in-memory decision experiment, and offline receipt comparison implemented for review. Tk data access tests pass, but initializing a Tk window exited 134 in this environment; launch and visual review remain unverified. No real authenticator, action execution, provider verification, or integration was added. Next: select a provider sandbox; define and independently review authenticated host identity, protected keys, durable operation fingerprints and verified provider receipts before implementing real-side effects.

## Provider integration groundwork — December 15, 2026

| ID | Owner | State | Scope and checks |
| --- | --- | --- | --- |
| CONT-13 | Operation bindings agent | Review | Isolated `/tmp/axiform-operation-next`, based on `cd749e6`; durable key and operation fingerprint binding, ordered migration and tests; no network or real data. |
| CONT-14 | HQ / current Codex session | Review | `/tmp/axiform-continuity-demo`, branch `codex/continuity-stripe-groundwork`, based on `cd749e6`; provider-specific read-only design, safe testable adapter groundwork, documentation and integration. No credentials or live calls. |

CONT-13 / CONT-14 handoff: Stripe selected as the proposed first test sandbox. An offline fake-response reader and optional operation reservations are available for review. No actual Stripe connection or test was made. Next: independently review payload binding and secure credential architecture, authenticate and scope a sandbox-only read transport, and conduct a synthetic sandbox test with authorized account access. Do not assume idempotency keys are permanent or auto-retry ambiguous effects.
