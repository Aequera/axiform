# Axiform task register

**Current work — December 28, 2026**

| ID | Owner | State | Next action |
| --- | --- | --- | --- |
| HQ-03 | HQ | Current | Maintain the canonical repository and [public research index](research/README.md); leave separate prototype histories intact. |
| RES-02 | Research | In progress | Evaluate unresolved effects without stable authoritative receipts; native state and retry baselines now tested in isolated fixtures. |
| RES-03 | Research | Gated | Preserve reproducibility, publish verified observations, and abandon hypotheses failing the predeclared gate. |
| HQ-04 | HQ | Review | Repository-quality PR: dedicated branch from current main; README, evidence replay, CI controls, issue/PR templates, branch review. Accept after local replay and verified PR checks; preserve experimental branches and concurrent local changes. |
| INT-01 | HQ / Control | Gated | Assess experimental branches individually; verify before integration or deployment. |

The historical task register follows; it is retained for provenance and is not a statement that all older tasks remain current.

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

