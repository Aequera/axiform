# Contributing

Axiform accepts focused research proposals and engineering review. Start with the [current research roadmap](ROADMAP.md), [reproducibility guide](research/REPRODUCIBILITY.md), and [repository boundaries](docs/BRANCH_REVIEW.md). Discuss security-boundary, persisted-data, integration or publication changes before implementing them. Public visibility does not establish an open-source license.

## Proposed research

For new findings, state the hypothesis, strongest baseline, decision criteria, exact reproduction steps, and whether the analysis is a new experiment or a reproduction. Preserve negative results. Use only authorized data and disposable systems.

## Pull-request workflow

Create a dedicated branch from current main, inspect concurrent work, and open a focused PR using the template. Run relevant tests locally and inspect the actual GitHub Actions outcome. A green replay verifies selected frozen results, not a production safety claim. Do not merge unrelated experimental branches, force-push, or deploy on a PR's behalf.

## Development

Use Node.js 20+, Rust stable, and the platform prerequisites described by Tauri 2. Run `npm install`, then `npm run tauri dev`. Frontend checks are `npm run lint`, `npm test`, and `npm run build`; Rust checks are in `docs/TESTING.md`.

## Changes

- Keep PRs focused and explain user-visible behavior, security impact, migrations, and test evidence.
- Add tests for changed behavior and update documentation when data collection or permissions change.
- Do not add secrets, real credentials, or unlicensed third-party binaries/fixtures.
- New features must not execute imported code or send source content off-device by default.
- New integrations require documented supported versions and explicit consent boundaries.

