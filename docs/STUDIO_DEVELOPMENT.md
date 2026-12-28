# Historical Studio development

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

The historical CI definition was designed to run frontend lint/tests/build, Rust check/test/Clippy, Python research-track tests, and Tauri builds on macOS, Windows, and Ubuntu. It uploads the generated npm/Cargo lockfiles as workflow artifacts when lockfiles are not yet committed. Native signing and release packaging are not ready.

## Local data

The application database is stored under the operating system's application data directory as `axiform-studio.sqlite3`. Schema changes are ordered SQL migrations with SHA-256 checksums. Imported project paths and explicit import audit events are stored. There is no account, network client, telemetry, scanner, or agent integration in this milestone.

## Security and project status

Read [SECURITY.md](../SECURITY.md), the [threat model](THREAT_MODEL.md), [privacy notes](PRIVACY.md), [architecture](ARCHITECTURE.md), and [roadmap](ROADMAP.md). Project import registers a selected directory only. Later scanners must bound reads, reject symlink escapes, support cancellation/timeouts, and never execute project code.

The separate Python research prototype for mediated agent actions is documented in [Control architecture](CONTROL_ARCHITECTURE.md), with its [governance framework](GOVERNANCE_FRAMEWORK.md), [development checklist](DEVELOPMENT_CHECKLIST.md), and [initial architecture decision](decisions/ADR-0001-control-isolated-research-track.md). It is not integrated into this desktop app and does not yet provide secure containment.

Application name, company, domain, tagline, bundle identifier, and database filename are sourced from [branding.json](../branding.json). The Tauri metadata is synchronized before desktop commands run.

See the [repository map](REPOSITORY_MAP.md) for the boundaries between the company website, Studio desktop application, Control research prototype, and future commercial security product.



