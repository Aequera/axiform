# Contributor and agent instructions

## Axiform HQ coordination

- Before scoped work, read this file, [AXIFORM.md](AXIFORM.md), [ROADMAP.md](ROADMAP.md), [STATUS.md](STATUS.md), [ARCHITECTURE.md](ARCHITECTURE.md), [DECISIONS.md](DECISIONS.md), [SECURITY.md](SECURITY.md), and [TASKS.md](TASKS.md).
- Confirm the workstream, task owner, checkout, base commit, file scope, and acceptance checks in `TASKS.md`. If an assignment overlaps or is missing, raise it with HQ before editing shared files.
- Use a dedicated branch or worktree for concurrent development. Inspect the working tree first and preserve another session's edits. HQ coordinates integration and serializes changes to shared files.
- Update task status at handoff. Report changed files, checks actually run, skipped checks, and blockers. HQ records verified results in `STATUS.md`.
- The founder owns product and publication decisions. HQ owns the roadmap, cross-workstream assignments, and integration. Keep website claims aligned with verified capabilities.

## Repository rules

- Keep changes inside this Axiform repository. Do not alter neighboring workspace projects.
- Read `docs/ARCHITECTURE.md` and `docs/THREAT_MODEL.md` before changing Rust commands, capabilities, database schema, filesystem behavior, or data collection.
- Do not represent planned screens as functioning features. Do not add fabricated results outside a visibly labeled demo mode.
- Keep Tauri commands narrow, typed, and capability-oriented. Never expose arbitrary shell execution or generic filesystem read/write commands to the frontend.
- Treat imported paths, source code, model output, and agent logs as untrusted. Do not execute imported content.
- Store new database structures through ordered migrations. Add migration tests and update architecture notes when data handling changes.
- Never put secrets in SQLite, frontend storage, test snapshots, logs, or reports. Use the platform credential facility when credential support is implemented.
- Get explicit user consent before discovery, content collection, network activity, telemetry, or modifying project files.
- Run the checks in `docs/TESTING.md` for the affected modules. Do not claim success for checks that were not run.
- Keep dependency versions reviewed and pinned for released scanner binaries. Record licenses and provenance in `docs/THIRD_PARTY_LICENSES.md`.

