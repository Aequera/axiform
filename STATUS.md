# Axiform HQ status

**Current checkpoint: December 28, 2026, Pacific time.**

| Surface | Verified status |
| --- | --- |
| Canonical GitHub repository | [Aequera/axiform](https://github.com/Aequera/axiform) is public; 16 branches were observed. The trailing-period repository was separately verified empty; cleanup is tracked independently. |
| Main | The systemic-risk research commit is integrated; the evening sprint adds research logs 018–025 and reproduction artifacts. Existing application code and other branches remain preserved. |
| Research | [39 exploratory research-log entries](research/RESEARCH_LOG.md), including native OpenTofu state/recovery experiments, Linux path effects, and provenance metadata. No demonstrated advantage over strongest relevant baselines. Trial 026 establishes finite-model attribution ambiguity; Trial 027 tests scoped receipt coverage and terminal fencing in native SQLite, with no improvement over native SQL. Trial 028 tests process/pipe finality; native receiver cancellation matches the fence. Trial 029 tests 40 actual asyncio/executor cases; retained native Future state and drain resolve local cancellation ambiguity. Trial 030 finds native GitHub revision pins detect six case-selected approval invalidations; native conditional GET saves 4,179 body bytes. Trial 031 finds real partial registry publication but existing reconciliation matches; Trial 032 confirms standard missing-data non-identification; Trial 033 finds a pooled-versus-worst benign budget caveat from existing aggregate data. Trial 034 quantifies a disclosed evaluation coverage imbalance with chart-derived medians. Trial 035 illustrates established robust optimization with a constructed independent witness; no fresh-evidence or monitor improvement over strongest baseline identified. Trial 036 reproduces differences between observed evaluated counts and published design counts; exact cohort equivalence and cause remain unresolved, not a verified data error. Trial 037 reproduces 684 native reporting-source counts and flags across 323 groups with zero mismatches; matching the documented grouping and name semantics resolves the apparent count difference. Trial 038 observes cross-rebuilder metadata agreement; independent byte integrity matched all 30 responses, not independently repeated pair calculations or verified signatures. Existing threshold verification covers artifact confirmation. Trial 039 finds three first card metadata publications among 16 stable recognized artifact inventories; 32/32 scoped projections independently reproduced. Existing revision+card field comparison detects all. |
| Experimental code | [Research branch index](research/README.md). Separate continuity/recovery prototype heads deliberately not merged or deployed without integration review. |
| Desktop / Control | Earlier Studio shell and Control prototype are retained. This documentation synchronization is not a new build, runtime verification or security certification. |
| Website | [axiform.dev](https://axiform.dev) is the official public site. GitHub contains historic site sources; this commit does not deploy or claim parity with the hosted site's current revision. |
| Next gate | Advance advanced-AI risk reduction by identifying independently checkable evidence not supplied by established monitor/recovery protocols. Compare equal-evidence native and exact baselines; require a predeclared safety/correctness gate and meaningful improvement, or falsify rather than repackage known theory. |

## Historical verification and coordination snapshot

Retained below for traceability. It reflects earlier December 11–12 observations, not the current branch inventory, product priority or deployment status.

Reconciliation snapshot for December 11, 2026 Pacific time. Source baseline `33e9c08` on `main` with pre-existing working tree changes. Implementation observations come from the connected source and service metadata. Test outcomes below come from actual local runs.

## Inventory

| Surface | Verified state |
| --- | --- |
| Connected Git checkout | `axiform/` contains the desktop application, the Python Control prototype, and research documentation. One linked worktree and one branch, `main`, were listed. |
| Local changes predating HQ reconciliation | CI, README, development checklist, and testing notes have tracked edits. `COORDINATION.md`, `docs/COORDINATION.md`, and `docs/REPOSITORY_MAP.md` were present as untracked files. |
| GitHub `Aequera/axiform` | Configured `origin`. GitHub connector reported public with size 0 and `main` metadata. |
| GitHub `Aequera/axiform.` | Separate repository with a trailing period. GitHub connector reported private with size 0 and `main` metadata. |
| Sites | An existing Axiform Site has a published version. HQ set its audience to public, attached the apex custom domain, and added two routing A records and two validation TXT records in Cloudflare. See the Website row for verification. |
| Other sessions and source | Codex app project, thread listing, and Site edit-thread reads failed. Ownership in other sessions, any independent checkouts, and the hosted Site source contents remain unverified. |

## Workstream progress

| Workstream | Observed | Blocker or next action |
| --- | --- | --- |
| Security | Studio desktop foundation has project registration UI, native picker and typed commands, SQLite persistence/migration, and five module routes. The Code Inspector has registration as groundwork for scans. Security Center, Control Center, Privacy Firewall, and Testing Studio are planned UI states. Scanning, monitoring, enforcement integration, interception, evaluations, and report export remain planned. | Obtain registry access in an authorized environment, review generated lockfiles, and verify frontend, Rust, and native launch before advancing Code Inspector. |
| Control | Separate Python prototype has deterministic default-deny rules, typed broker, action-bound approvals, mediated workspace/network helpers, HMAC-linked audit, emergency stop, and a Linux-only process runner. | Authenticated IPC, production identity/key provisioning, real provider adapter, independent audit checkpoint, cross-platform containment, and independent review remain open. Run supported Linux checks before making containment claims. |
| Research | Threat model, governance framework, architecture decisions, and prototype tests exist. The independent oversight benchmark and research publication are proposed. | Write a scoped evaluation plan with reproducibility criteria and synthetic data. |
| Website | Sites reports public audience, active custom domain, and active TLS. The homepage and `/products/` loaded over HTTPS at `axiform.dev`. The homepage uses the approved company tagline and labels its decision walkthrough illustrative. | The Products page currently presents Control as a concept. Add an evidence-backed overview of Security and its five planned modules when HQ assigns a copy update. |

## Verification results

- Python demo engine: 5 passed. Python Control suite: 15 passed, 1 Linux/bubblewrap integration case skipped on macOS. Combined: 20 passed, 1 skipped.
- HQ re-ran both Python suites during the website disclosure review with the same counts. The Control license remains undecided and the draft website notices await confirmation of the operator and actual data practices. [Website disclosure drafts](docs/WEBSITE_DISCLOSURES.md)
- On December 12, Blender 5.3.1 rendered and reopened the Axiform hero scene. The local homepage and Products page passed heading, asset, and local-link checks. Desktop and mobile browser checks remain pending because localhost binding was denied. The draft is unpublished. [Homepage draft](website-preview/index.html)
- The revised homepage uses a 96-frame Blender animation. The 736 × 608 website video is 510 KiB and decoded without errors. Simulated DOM checks covered play, pause, and the reduced-motion fallback. [Animated homepage draft](website-preview/index.html)
- The latest homepage draft replaces the orbital loop with an original full-screen chip sequence and scroll-led oversight explanation. Its 1024 × 576, 84-frame video decoded without errors. Local links and simulated play/pause, offscreen suspension, reduced motion, and chapter highlighting passed. Browser and hosted verification remain open. [Chip homepage draft](website-preview/index.html)
- The current homepage draft replaces the background video with a self-contained Canvas walkthrough. Scroll moves the camera from agent proposal to policy and human review. The sample approval or denial updates the depicted signal and result. Code-level checks covered drawing and motion controls. Live-browser testing was blocked by local URL and localhost restrictions. [Oversight walkthrough draft](website-preview/index.html)
- The visual revision adds faceted frosted-blue stations and pointer-responsive camera movement. The sample read proceeds automatically, the sample export goes to human review, and the sample deletion stops at the policy gate. Simulated checks confirmed each route, pressed states, and reduced-motion behavior. [Revised walkthrough](website-preview/index.html)
- The current visual revision embeds a photographic charcoal-and-violet gateway scene in the HTML. Scrolling changes the scene framing, and the simulated request state appears in the scene. Image, chapter link, scroll, request, and reduced-motion checks passed at code level. [Current walkthrough](website-preview/index.html)
- The chamber revision replaces the previous still zoom with a 72-frame Blender camera sequence. The HTML embeds the frames for scroll scrubbing, and the policy result controls where the signal stops. Key rendered frames were visually reviewed. Playback, frame selection, request branches, and reduced motion passed code-level checks. The draft remains unpublished. [Chamber walkthrough](website-preview/index.html)
- The current chamber draft blends adjacent frames and lets the camera ease toward scroll and pointer input. Code-level checks confirmed that a policy block stops at frame 37, review holds at frame 66, and approval reaches frame 71. Live-browser testing remains open. Both Python suites were re-run for the product review with 20 passes and one Linux-only skip. [Current homepage draft](website-preview/index.html)
- The current homepage draft uses an ivory and charcoal security-tool layout with amber for the simulated request. The browser confirmed a project deletion stops at policy and an approved export reaches a permitted result. The Python prototype tests again recorded 20 passes and one Linux-only skip. The website draft remains unpublished. [Security walkthrough draft](website-preview/index.html)
- Rust formatting and the pre-HQ tracked diff whitespace check passed. Rust tests and Clippy stopped during offline resolution because `chrono` was absent.
- Frontend lint and Vitest could not start because ESLint and Vitest were missing. An offline npm dependency attempt stopped at uncached `@eslint/js`. Frontend production build and native launch remain unverified. The existing testing notes record the missing Tauri CLI and the denied elevated registry request.
- CI workflow configuration is present locally. No completed CI run was verified. Existing npm and Cargo lockfiles were absent from the connected checkout.

## Conflicts and possible overlap

- **GitHub identity:** The configured URL targets the public `Aequera/axiform`. The similarly named private repository is a separate destination. Confirm the intended remote before changing repository settings, pushing source, or dispatching CI.
- **Desktop naming and scope:** Existing README and branding say Axiform Studio. The founder identifies the five-module commercial product as Axiform Security. HQ records the former as the name in the current implementation and the latter as the workstream and product direction. Runtime naming and stored identifiers need a separate decision.
- **Legacy coordination:** The two existing `COORDINATION.md` files are byte-identical. Their website and runner snapshot predates the new HQ record. The existing repository map describes the commercial application as a future separate product. The founder’s brief assigns the existing desktop foundation to Security. Use the root HQ files for current ownership and evidence.
- **Testing and remote notes:** `docs/TESTING.md` and `docs/DEVELOPMENT_CHECKLIST.md` mix historical states. The live local Git and GitHub observations above resolve the remote discrepancy for this snapshot. Use the counted test run above as the baseline.
- **Website product coverage:** The deployed Products page centers on Control. The founding brief identifies Security as a distinct commercial product and preserves the desktop foundation. Website owns the copy correction after HQ reconciliation.
- **Session overlap:** Shared naming, dual coordination files, and overlapping future subject matter are verified. Concurrent duplicate coding cannot be established because the other sessions were unavailable. Leave existing tasks undisturbed until the owners can report their branch, scope, and latest state.

