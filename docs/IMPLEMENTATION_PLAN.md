# Axiform implementation plan

## Repository and environment inspection

- The app is isolated in the local `axiform/` path with its own Git history. Neighboring workspace files are untouched.
- Node.js 26, npm 11, Rust/Cargo 1.96 through rustup, SQLite 3.51, Git, Apple Command Line Tools, and the macOS SDK are present. `~/.cargo/bin` is absent from the default `PATH` and must be added when invoking Rust commands.
- The active developer directory is Command Line Tools. The macOS SDK is available through `xcrun`, but `xcodebuild` is unavailable because full Xcode is not installed/selected.
- npm is configured for `https://registry.npmjs.org/`; no HTTP(S) proxy variables are set. DNS resolution for `registry.npmjs.org` fails with `ENOTFOUND`, while direct DNS queries are denied by the sandbox. Cargo reports the same inability to resolve `index.crates.io`. An explicit request for escalated registry access was automatically rejected by workspace policy (`sandbox_approval: false`). No TLS verification was disabled. Required dependencies are not cached, and neither `package-lock.json` nor `Cargo.lock` can currently be generated locally.
- GitHub Actions is configured to install and verify dependencies on its network-enabled runners. It will also upload the generated lockfiles for retrieval; those files still need to be committed after a successful workflow run.
- Full Xcode is needed for local native packaging and launch validation. GitHub macOS runners provide a supported host for CI app builds.
- The workspace previously had no root-level `AGENTS.md` or Axiform app code.

## Milestone sequence

1. Establish an isolated Tauri 2 + Rust + React/TypeScript desktop application; define all five navigation routes, a shared typed core, SQLite migrations, local project import, security and architecture documents, automated test scaffolding and CI.
2. Add reviewed, pinned scanner adapters; map real tool output into shared findings; test on synthetic vulnerable fixtures; provide redacted reporting and longitudinal comparison.
3. Add consent-based discovery and risk analysis for supported agent configurations.
4. Add documented integrations for supported agent versions and local activity accounting.
5. Add persistent evaluation datasets, deterministic assertions and optional evaluation adapters.
6. Add privacy detection and blocking only at documented, authorized integration points.
7. Harden storage and filesystem boundaries; validate packaging, signing and release workflows on supported operating systems.

Milestone 2 starts only after Milestone 1 builds and its tests pass. Third-party scanner selection requires license, provenance, version pinning and update verification review before bundling.

## Initial architecture decisions

- Tauri 2 owns the native window and a narrow invoke API. The React UI never receives filesystem or shell capabilities directly.
- Rust modules expose typed project, scan, finding, agent, policy, privacy, evaluation, event, storage and reporting models. Every command validates arguments and authorizes a named capability.
- SQLite is the local source of truth. Ordered, checksummed migrations are applied on startup and schema metadata is versioned.
- Project import records a canonicalized directory selected in a native picker. Import does not execute project code. Scanners must later enforce traversal, size, cancellation and timeout budgets.
- Secret storage will use the OS credential facility through Rust integration; secrets must not be written to SQLite, logs, exports or frontend storage.
- Discovery, session collection, telemetry, network access and file modifications are opt-in and separate capabilities.
- Branding is sourced from `branding.json`; a small synchronization script propagates product metadata into Tauri and HTML configuration.
- Demo fixtures are excluded from production mode and must be visibly marked whenever enabled.
- The agent oversight proof of concept is maintained as a distinct research track until it meets the isolation and adversarial-evaluation gates in `CONTROL_ARCHITECTURE.md` and `DEVELOPMENT_CHECKLIST.md`.

## Verification plan

- Frontend: strict TypeScript, ESLint, Vitest, production Vite build.
- Rust: formatting, Clippy with warnings denied, unit and integration tests, migration tests.
- Desktop: Tauri build and native smoke test where the host SDK allows it.
- CI: separate frontend and Rust checks on macOS, Windows and Ubuntu; package build remains a later release milestone.

## Current blockers and limits

- The machine has only Apple Command Line Tools, not full Xcode, so macOS app bundling may fail at native SDK discovery.
- Network access is restricted. Dependency installation will use cache/offline mode first. If required packages are not cached, that result will be documented rather than silently substituting mock dependencies.
- Initial offline dependency installation was blocked by missing npm/Cargo cache entries and unavailable registry DNS. Frontend and Rust build/test verification remains pending in a network-enabled CI runner.
- Milestone 1 is a project-management foundation; it does not claim scanner, agent-monitoring, firewall or evaluation features are functional.
