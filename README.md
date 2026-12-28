# Axiform

[axiform.dev](https://axiform.dev) · [Research](research/README.md) · [Status](STATUS.md) · [Roadmap](ROADMAP.md)

Axiform is an independent research initiative investigating how AI-mediated actions can be verified and recovered when multiple systems have different authorization, evidence and effect semantics. We test hypotheses against strong existing methods and document negative results alongside promising observations.

> **Research in progress.** No breakthrough, commercial advantage, production safety boundary or released security product has been demonstrated. Experimental implementations must not control live systems.

## Latest work — December 28, 2026

- **40 public research-log entries:** [findings, source references, limitations and next steps](research/RESEARCH_LOG.md).
- **Checker identity:** [Trial 040](research/checker-identity-metadata/README.md) audits 50 declared checker configurations against their pinned source metadata. Forty-eight explicit repository/revision rows yield 44 identities; no proof of independent implementations.
- **Model-card artifact identity:** [Trial 039](research/model-card-artifact-identity/README.md) independently reproduces 32 pinned metadata projections; three first card declarations occurred without changing recognized artifact inventories. Native revision/metadata comparison matches.
- **Rebuild witness metadata:** [Trial 038](research/rebuilder-witness-metadata/README.md) audits four matched package pairs, with a 30/30 independent response-hash match. Existing threshold verification is the baseline; signed timing, operator independence and actual installation are not established.
- **Reporting-source provenance:** [Trial 037](research/report-source-provenance/README.md) reproduces all native reporting-source counts across 684 metadata records. Metric-level report counts cannot establish independent observations; existing native grouping exactly matches.
- **Denominator provenance:** [Trial 036](research/denominator-provenance/README.md) compares version-pinned public aggregate counts and a paper's stated design; exact cohort reconciliation remains unresolved, not a verified dataset error.
- **Evaluation evidence coverage and context cost:** [Trial 034](research/evaluation-coverage/README.md) is a secondary aggregate chart audit; [Trial 035](research/witness-budget/README.md) is an exact illustrative robust LP. Both are explained by established methods, not discoveries.
- **Independent witness completeness:** [Trial 032](research/witness-completeness/README.md) shows 16 exact finite worlds sharing observed audit evidence but differing risk; standard partial-identification bounds explain the result. [Trial 033](research/benign-review-budget/README.md) reanalyzes 267 public aggregate records: pooled review workload can obscure group differences; no new method or safety guarantee.
- **Multi-registry release evidence:** [Trial 031](research/release-reconciliation/README.md) audits six stable releases and supplementary failed runs; native registry reconciliation explains observed partial publication and attempt mismatch. Leaf-key checks are not full cryptographic verification.
- **Approval-evidence freshness:** [Trial 030](research/review-freshness/README.md) compares public review-event revisions and real conditional reads; native revision pins detect all six targeted invalidations, and conditional reads avoid 4,179 response-body bytes. No novel advantage.
- **Async cancellation vs native worker finality:** [Trial 029](research/native-async-cancel/README.md) tests 40 CPython executor cases; a cancelled wrapper did not stop running worker actions, but native Future state and drain resolved the local outcome.
- **Local termination vs downstream effects:** [Trial 028](research/process-terminal-effect/README.md) tests 55 native Linux process/pipe cases; terminating the sender does not retract a delivered request, but native receiver cancellation matches a fence.
- **Missing action receipt:** [Trial 027](research/receipt-absence/README.md) tests 24 native SQLite scenarios; scoped retention and fencing beat global evidence but tie the strongest native query.
- **Action attribution vs state equality:** [Trial 026](research/effect-attribution/README.md) compares three object-storage providers' documented evidence and a ten-history finite model. Existing complete correlated logs resolve the modeled ambiguity; no new method has been established.
- **Five systemic-risk experiments:** [scripts, JSON results and reproducibility instructions](research/systemic-ai-risk/README.md) are now on the main branch.
- **Native state-engine experiments:** controlled Git and Git/SQLite trials distinguish idempotency, authorization revocation, downstream fencing and lost acknowledgements; these reproduce established techniques and limitations.
- **Native infrastructure checks:** [source manifest](research/semantic-commitment/README.md), [Linux file-effect tests](research/native-path-effect/README.md), and [OpenTofu native state tests](research/native-plan-apply/README.md) distinguish argument evidence, actual effects and partial failure. No live production apply was tested.
- **Native recovery identity:** [OpenTofu + SQLite](research/native-recovery-key/README.md) shows that a failed apply can leave a committed effect; stable logical receipts prevented duplicate effects in the controlled fixture.
- **Public provenance and cancellation evidence:** [artifact metadata](research/cancellation-artifacts/README.md), [npm attestations](research/npm-provenance/README.md), and [publication markers](research/publication-metadata/README.md) demonstrate boundaries of existing provider evidence. No novel advantage demonstrated.
- **Prototype branches:** [branch index](research/README.md) links to the separate recovery, continuity and provider-contract prototypes. They remain preserved, not deployed or merged indiscriminately.

## Repository structure

| Component | Location | Status |
| --- | --- | --- |
| Research | `research/` | Public evidence summaries, selected frozen metadata, source manifests and reproducible local experiments. |
| Axiform Studio / Security concept | `src/`, `src-tauri/` | Earlier desktop foundation; no production security features claimed. |
| Axiform Control | `python/axiform_oversight/` | Earlier independent oversight prototype; not production containment. |
| Continuity and recovery | [Experimental branches](research/README.md) | Separate research prototypes and synthetic tests. |
| Website | `site/`, `gh-pages` history, [axiform.dev](https://axiform.dev) | Source snapshots and public website; exact deployment source is tracked separately. |
| Coordination | [AXIFORM.md](AXIFORM.md), [STATUS.md](STATUS.md), [ROADMAP.md](ROADMAP.md), [TASKS.md](TASKS.md) | Current overview, evidence, workstream boundaries. |

## Historical Studio milestone and local development

The following retained information is the original Studio prototype description, not the current primary research direction.

Axiform is building Axiform Studio, a local-first desktop workspace for inspecting and testing AI-generated software and AI agents. **Build with AI. Ship with confidence.** The intended website is [axiform.dev](https://axiform.dev). The product is under active development. The current build is Milestone 1: a Tauri desktop shell, explicit module status, SQLite persistence, and consent-based local project registration.

**Implemented now:** choose a folder with the native dialog, record its canonical path locally, list/search registered folders, and use dark or light appearance. Import does not read the files, execute project code, or contact a service.

**Not implemented yet:** scanning, findings, dependency checks, agent discovery, session monitoring, privacy interception, evaluations, reports, telemetry, and credential storage. The module screens label planned functionality. No fabricated findings, usage, score, or monitoring data is included.

## Run locally

Prerequisites: Node.js 20+, Rust stable, and platform Tauri prerequisites. On macOS, install Xcode or the Command Line Tools and ensure the selected developer directory includes the required macOS SDK. See the [Tauri prerequisites](https://v2.tauri.app/start/prerequisites/) before building.

```sh
npm install
npm run tauri dev
```

The browser preview (`npm run dev`) is for UI work only. Project import requires the desktop app and its native folder picker.

## Verify

```sh
npm run lint
npm test
npm run build
cargo fmt --manifest-path src-tauri/Cargo.toml -- --check
cargo test --manifest-path src-tauri/Cargo.toml
cargo clippy --manifest-path src-tauri/Cargo.toml --all-targets -- -D warnings
```

GitHub Actions runs frontend lint/tests/build, Rust check/test/Clippy, Python research-track tests, and Tauri builds on macOS, Windows, and Ubuntu. It uploads the generated npm/Cargo lockfiles as workflow artifacts because registry access is blocked in this local environment. Native signing and release packaging are not ready.

## Local data

The application database is stored under the operating system's application data directory as `axiform-studio.sqlite3`. Schema changes are ordered SQL migrations with SHA-256 checksums. Imported project paths and explicit import audit events are stored. There is no account, network client, telemetry, scanner, or agent integration in this milestone.

## Security and project status

Read [SECURITY.md](SECURITY.md), the [threat model](docs/THREAT_MODEL.md), [privacy notes](docs/PRIVACY.md), [architecture](docs/ARCHITECTURE.md), and [roadmap](docs/ROADMAP.md). Project import registers a selected directory only. Later scanners must bound reads, reject symlink escapes, support cancellation/timeouts, and never execute project code.

The separate Python research prototype for mediated agent actions is documented in [Control architecture](docs/CONTROL_ARCHITECTURE.md), with its [governance framework](docs/GOVERNANCE_FRAMEWORK.md), [development checklist](docs/DEVELOPMENT_CHECKLIST.md), and [initial architecture decision](docs/decisions/ADR-0001-control-isolated-research-track.md). It is not integrated into this desktop app and does not yet provide secure containment.

Application name, company, domain, tagline, bundle identifier, and database filename are sourced from [branding.json](branding.json). The Tauri metadata is synchronized before desktop commands run.

See the [repository map](docs/REPOSITORY_MAP.md) for the boundaries between the company website, Studio desktop application, Control research prototype, and future commercial security product.


