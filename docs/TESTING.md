# Testing and verification

## Local checks

```sh
npm install
npm run lint
npm test
npm run build
npm run test:desktop-smoke
cargo fmt --manifest-path src-tauri/Cargo.toml -- --check
cargo test --manifest-path src-tauri/Cargo.toml
cargo clippy --manifest-path src-tauri/Cargo.toml --all-targets -- -D warnings
npm run tauri dev
```

The frontend unit tests verify the empty state, module navigation, absence of fabricated results, and browser-preview import notice. Rust tests verify migration creation/checksum handling and directory registration/deduplication without reading project contents.

## Environment verification record

Offline verification completed Rust formatting, Cargo manifest metadata, JavaScript/JSON/Actions YAML syntax, Bun TSX transpilation, SQLite migration parsing, and Python research tests (5 engine tests and 16 oversight tests passed; 1 oversight test skipped). The SQL migration creates all expected tables and the finding-to-scan foreign key. Frontend project import and folder-picker behavior have Vitest coverage; Rust tests cover migration checksums, metadata-only project registration, canonical-path deduplication, symlink rejection, and picker cancellation, but those suites have not run in this environment.

Full verification is blocked by the environment. No proxy is configured; `npm ping` fails with DNS `ENOTFOUND registry.npmjs.org`, sandbox DNS queries are denied, and Cargo cannot resolve `index.crates.io` (the offline cache lacks `chrono`). The explicit elevated registry-access request was automatically rejected by workspace policy (`sandbox_approval: false`). As a result, npm lint, strict TypeScript build, Vitest, Cargo check/test/Clippy, Tauri build, and native launch have not passed verification. The machine has Command Line Tools and a macOS SDK, but `xcodebuild` confirms full Xcode is not installed. Neither `package-lock.json` nor `src-tauri/Cargo.lock` could be generated locally.

## CI

GitHub Actions is configured for strict frontend lint, Vitest and production build plus Rust formatting, check, test, and Clippy jobs on macOS, Windows, and Ubuntu. Separate jobs build the desktop app on all three platforms and launch the development app on macOS; generated lockfiles are uploaded as artifacts until they can be committed. The workflow has a manual dispatch trigger. It has not run because this local repository has no configured remote. Installed-app packaging and launch tests remain release-hardening work.

## Integration testing

Before production, add desktop integration tests for native picker cancellation/selection, persistence across restart, path normalization and symlink cases, least-privilege capability enforcement, app-data migration/backup behavior, and Windows/Linux permission edge cases. M2 scanner tests must use intentionally vulnerable synthetic fixtures only and verify bounded reads, cancellation/timeouts, redaction, severity, evidence, and report exports.

## Retry results and local recovery commands

On 2026-12-11, the Python suite ran 21 tests: 20 passed and the Linux-only bubblewrap escape test was skipped on macOS. Rust formatting passed. `npm install --fetch-retries=0 --fetch-timeout=15000` failed with `ENOTFOUND registry.npmjs.org`; lint, Vitest, and TypeScript build cannot start because their local executables are absent. `cargo test` and Clippy failed before compilation because `index.crates.io` could not be resolved; Cargo fmt passed. `npm run tauri dev` ran the branding sync but could not launch because the Tauri CLI was not installed. This checkout has neither `package-lock.json` nor `src-tauri/Cargo.lock`, and no lockfiles were generated.

A repository scan found no common credential or private-key patterns. Generated Python bytecode was removed. GitHub Actions is configured locally for frontend, Rust, desktop-build, and Python oversight jobs, but the workflow update is uncommitted. The `Aequera/axiform` GitHub repository is currently empty and public; attempts to change its visibility failed because the GitHub API host could not be resolved. No source code was pushed. The owner must make the repo private before the remote is configured and source publication is considered.

When registry access is available, run these from the repository root to install dependencies, generate and review lockfiles, and verify the project:

```sh
npm install --no-audit --no-fund
npm run lint
npm test
npm run build
/Users/beatriceblackburn/.cargo/bin/cargo generate-lockfile --manifest-path src-tauri/Cargo.toml
/Users/beatriceblackburn/.cargo/bin/cargo fmt --manifest-path src-tauri/Cargo.toml -- --check
/Users/beatriceblackburn/.cargo/bin/cargo test --locked --manifest-path src-tauri/Cargo.toml
/Users/beatriceblackburn/.cargo/bin/cargo clippy --locked --manifest-path src-tauri/Cargo.toml --all-targets -- -D warnings
python3 python/test_engine.py
PYTHONPATH=python python3 -m unittest discover -s python/tests -p 'test*.py'
npm run dev -- --host 127.0.0.1
```

Commit the generated `package-lock.json` and `src-tauri/Cargo.lock` after reviewing them. Then use `npm ci` and locked Cargo commands in CI without regenerating dependency resolution on each run. The Vite command prints the local preview URL, normally `http://127.0.0.1:5173/`.

