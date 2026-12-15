# Axiform coordination

The coordinator owns assignments, shared files, integration, and this status record. Each assignment records the track, checkout, base commit, owner or session, file scope, acceptance checks, and outcome. Work moves from queued to assigned, review, and integrated. Record a blocker with the command or dependency that prevented progress.

## Current roadmap

| Track | Status on December 11, 2026 | Next milestone |
| --- | --- | --- |
| Studio | Desktop foundation and local project registration are implemented. Frontend checks, Rust compilation, and native launch are pending. | Restore approved npm and Cargo registry access, generate and review lockfiles, and pass the frontend, Rust, and native smoke checks in [TESTING.md](TESTING.md). |
| Control | Independent Python research prototype. On committed base `33e9c08`, 20 tests passed and one Linux/bubblewrap case was skipped on macOS. | Run the existing integration case on an authorized Linux runner and record results and remaining isolation gaps in [DEVELOPMENT_CHECKLIST.md](DEVELOPMENT_CHECKLIST.md). |
| Website | The connected checkout holds Studio and Control. A website source checkout for `axiform.dev` is still unconfirmed. | Confirm the source and owner, then draft a landing page that distinguishes the Studio foundation from Control research and describes verified capabilities. |
| Company and launch | A technical foundation exists. Public release decisions remain with the owner. | Define the first audience and launch criteria after Studio passes its native smoke check and the website source is confirmed. |

Keep detailed Studio milestones in [ROADMAP.md](ROADMAP.md). Use `branding.json` and the project docs to check product names and claims before reviewing copy. Owner approval is required for spending, source publication, repository visibility changes, license selection, production deployments, and destructive operations.

## Assign and review work

1. Check Git status, worktrees, and the latest turn status for relevant sessions. Treat a turn without a completion event as potentially active. Existing sessions keep their assigned files until completion and handoff.
2. Give each writing task a dedicated branch and checkout rooted at a recorded commit. Studio work normally stays in `src/`, `src-tauri/`, and its assigned tests. Control work normally stays in `python/`. Website work belongs in the confirmed website checkout. The coordinator serializes changes to CI, branding, and shared documentation.
3. Start a fresh Codex CLI task with its working directory, file scope, acceptance checks, and permission limits. Begin with a read-only smoke test when enabling a new runner. Use workspace-write mode for implementation in an isolated checkout. Keep new agents away from the original checkout while it holds unintegrated changes.
4. Ask the agent to report its base, changed files, exact check results, and blockers. Review the diff against the assignment and repeat relevant checks before integration. Integrate through the coordinator one change at a time, with a fresh status check before each integration.

## Codex CLI operations

`codex exec` starts a noninteractive task and `--json` streams structured events. `codex exec resume` accepts an exact session ID. Use it only after confirming the session is idle and its checkout still matches the assignment. `codex queue` accepts an exact thread ID or name. Leave off `--resume` when queueing a handoff for an existing thread, since that option attempts to resume it. Use `codex review --commit` or `--base` for focused review in the task checkout. Keep sandbox and approval controls enabled.

For example, start the runner smoke test from an isolated checkout:

```sh
codex -a never exec --sandbox read-only --ephemeral --json -C "$checkout" \
  'Read README.md, docs/TESTING.md and package.json. Report the Studio build and launch commands. Make no changes.'
```

## Runner verification

Codex CLI 0.177.3 exposes the commands above. In the current managed environment, a read-only smoke launch failed during app-server initialization with `Operation not permitted`. The CLI also reported a read-only diagnostic database. The Desktop project connector failed to return a project list. Preserve existing sessions while runner access is unresolved.

Git could read the source checkout, but it could not create linked worktree metadata under `.git/worktrees`. An independent local clone without a remote provided a clean copy of `33e9c08` for checks. Use that fallback for isolated verification while the original Git metadata is protected. Integration requires an authorized writer to the original repository.

In that clean copy, Rust formatting passed. Frontend lint, tests, and build could not start because the local tools were missing. Offline Cargo tests could not resolve `chrono`. Native launch and Linux integration remain pending.
