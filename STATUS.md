# Axiform HQ status

## Isolated receipt-consistency review

On `research/receipt-consistency` based on `65b1658`, the synthetic continuity demo now checks receipt identifier presence, ticket, integer amount, and issued status before clearing an unknown refund outcome. A mismatch remains unknown and records a `receipt_mismatch` event. Regression checks cover mismatched amount, ticket, status, identifier and boolean amount, followed by a matching receipt. This is fixture-level validation, not provider authentication, a real Stripe integration, or a production guarantee. Separate stopped-broker recovery remains unresolved. Python suite: 72 tests run, 71 passed and one Linux-only test skipped on macOS.

CONT-16 adds a narrow simulated receipt observation after the normal broker has stopped, using the existing restricted broker for lookup only. Matching receipts remain unknown; missing, unavailable or mismatched results do not resume work. This is not an operator UI, global stop or recovery workflow, does not verify remote receipts, and does not solve in-flight remote effects or cross-broker concurrency. The separate `recover()` path still uses the stopped normal broker and remains unresolved. Python suite: 75 tests run, 74 passed and one Linux-only test skipped on macOS; separate engine suite: 5 passed.

CONT-17 guards the synthetic `refund()` wrapper against overwriting an earlier request amount while an outcome is unknown or when a different amount is later requested, and avoids recording an amount for a broker-blocked dispatch. This is sequential in-memory behavior, not a durable or universal authorization boundary: callers of generic `action()`, concurrent requests, restart and real providers require separate controls. Python suite: 78 tests run, 77 passed and one Linux-only test skipped on macOS; separate engine suite: 5 passed.

CONT-18 adds demo-instance stop coordination for managed normal/recovery broker actions and a restricted post-stop observation. In-flight handlers can finish before stop returns, and unknown outcomes remain unknown. It does not stop other instances, direct fixture access, remote actions or child processes; it does not authenticate stop, persist it across restarts or cancel a real service operation. See `docs/CONTINUITY_STOP_RESEARCH.md`. Python suite: 81 tests run, 80 passed and one Linux-only test skipped on macOS; separate engine suite: 5 passed. Independent security and concurrency review remains open.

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

## Agent Continuity simulated demo — December 15, 2026

A separate development branch introduces a local, synthetic support-incident demo. It uses the existing oversight broker, action-bound simulated approvals and HMAC audit component with simulated helpdesk and payment services. The exercised scenario classifies five done, three not started, three half-done and one conflict; after simulated approvals it reports twelve done and one refund. A separate case covers a lost refund response and a suspected-compromise flag.

Verification in the isolated checkout: continuity plus oversight discovery ran 30 tests, with 29 passing and one Linux-only sandbox test skipped on macOS; the separate engine suite ran five tests, all passing. The demo also ran under normal Python and Python `-O`. See `docs/CONTINUITY_DEMO.md` for limitations and commands. No real customer data, integrations, production authentication, durable service recovery, or independent security review was exercised. Existing workspace changes and `continuity-prototype/` were left untouched.

### Continuity review follow-up

Claude's supplied review identified stale conflict approvals and missing broker-level compensation coverage. The demo now requires the simulated reviewer to provide the ticket snapshot for conflict recovery, rechecks that snapshot before acting, and relies on the simulated service's version check at the write. Recovery also checks for a REVIEW policy before calling the broker, since a broker request with ALLOW can execute immediately. These are simulation safeguards, not real operator authentication or a guarantee against all external races. On this follow-up, 31 continuity/oversight tests passed and one Linux-only test was skipped; the five engine tests and synthetic scenario also passed.

## Continuity durable-state prototype

On December 15, 2026, a separate Python CLI and SQLite store were added on `codex/continuity-durable-state`. It records synthetic task steps, local events, incident and handoff state in transactional local storage, with ordered checksum-verified migration. Unconfirmed intents remain unknown across process restart; duplicate dispatch attempts are refused. The store is separate from the existing demo and desktop, does not contact a provider or authenticate operators, and its event table is not tamper-evident. A manually recorded confirmation is not verified remote evidence. See `docs/CONTINUITY_STORE.md`.

Verification for this milestone: Python continuity and oversight discovery ran 43 tests (42 passed, one Linux-only sandbox test skipped on macOS); the separate engine suite passed five tests. Restart checks launched separate Python processes, including abrupt termination after an intent, after a separate synthetic receipt write, and during an uncommitted database transaction. The earlier in-memory demo also ran successfully. This does not establish behavior with a real provider.

## Continuity synthetic workflow and review — December 15, 2026

Branch `codex/continuity-workflow-review` connects a separate synthetic support/refund workflow to the persistent SQLite journal. Intent is committed before each simulated service call; a lost response is marked unknown, and a queued handoff blocks dispatch. `simulate-refund` and the read-only `review` terminal command show the incident and pending work across process restarts. Simulated service state is in memory and does not survive the command. This workflow is not the prior brokered demo and has no real integrations or authenticated approvals. The review is terminal-only and cannot approve recovery. Verification: 52 continuity/oversight tests ran, 51 passed and one Linux-only sandbox test skipped on macOS; five separate engine tests passed. The workflow and review tests use synthetic fixtures.

## Operator and integration groundwork — December 15, 2026

Branch `codex/continuity-operator-ui` adds a read-only Tk window over the synthetic continuity store, an in-memory action/snapshot-bound decision experiment with an injected verifier and default denial, and offline receipt-field comparison. The GUI data reader is covered by tests, but a direct Tk window initialization exited with status 134 in the current environment, so visual launch is unverified. There is no real authenticator, approval UI, action dispatch, provider verification or service sandbox integration. Matching a candidate receipt is not proof of its origin. Python continuity/oversight discovery ran 62 tests: 61 passed and one Linux-only sandbox test skipped; the separate engine suite passed five tests.

## Stripe sandbox groundwork — December 15, 2026

The proposed first external target is Stripe's test environment for the refund-recovery story. This branch adds a fake-transport-only, read-only response parser that rejects live/unknown mode and never calls Stripe, plus optional synthetic operation reservations with payload fingerprints and migration 2. Reservation is not a complete or mandatory dispatch control and stores no secrets; no Stripe account, credentials, real provider authentication, external network call or sandbox test was used. Verification: 71 continuity/oversight tests ran, 70 passed and one Linux-only sandbox test skipped; the separate engine suite passed five tests. The previously reported GUI launch limitation remains.
