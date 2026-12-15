# Contributing

Thanks for helping make Axiform safer and more useful. Before implementation, check `docs/ROADMAP.md` and open an issue to discuss scope for changes that affect security boundaries, persisted data, or supported integrations.

## Development

Use Node.js 20+, Rust stable, and the platform prerequisites described by Tauri 2. Run `npm install`, then `npm run tauri dev`. Frontend checks are `npm run lint`, `npm test`, and `npm run build`; Rust checks are in `docs/TESTING.md`.

## Changes

- Keep PRs focused and explain user-visible behavior, security impact, migrations, and test evidence.
- Add tests for changed behavior and update documentation when data collection or permissions change.
- Do not add secrets, real credentials, or unlicensed third-party binaries/fixtures.
- New features must not execute imported code or send source content off-device by default.
- New integrations require documented supported versions and explicit consent boundaries.

