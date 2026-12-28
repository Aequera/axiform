# Repository map

Current inventory — December 27, 2026

- `research/`: [public index](../research/README.md), 25-entry evidence log, integrated systemic-risk trial 01–05 code, seven evening study folders with source manifests, normalized metadata, and local reproducibility fixtures.
- Other research and continuity prototypes: [preserved branches](../research/README.md). Branch-specific tests and notes must be read before integration.
- `site/`: earlier landing-page source; a separate `gh-pages` branch exists. Not a claim that this branch is the current hosted website.
- Earlier Studio and Control implementation, tests, and documentation are retained below. This map is an evidence snapshot, not a release or verification claim.

## Historical component map and separation rules

This repository contains the Axiform Studio desktop product and the Axiform Control research prototype. At the time this historical map was authored, a separate marketing website had not been integrated. `axiform.dev` is the intended public domain; the root Vite app is the desktop application's frontend and its browser preview, not the company site.

## Components

| Component | Location | Role | Status |
| --- | --- | --- | --- |
| Company website | Historical snapshot: not present | Public company information for `axiform.dev` | To be added as a separate project or isolated `website/` app |
| Axiform Studio frontend | `src/`, `index.html`, Vite/TypeScript config | React UI used by the desktop shell; Vite preview supports UI review | Present; product modules are explicitly marked planned where appropriate |
| Axiform Studio desktop shell | `src-tauri/` | Tauri commands, local SQLite persistence, migrations, capabilities, native project picker | Present; project registration is implemented |
| Axiform Control prototype | `python/axiform_oversight/` | Provider-neutral proposal boundary, policy, broker, approvals, audit, workspace/network helpers, Linux process runner | Research prototype; not integrated into Studio and not production containment |
| Original simulated demo | `python/engine.py`, `python/test_engine.py` | Preserved v0.1 simulated tools and five baseline tests | Present |
| Python oversight tests | `python/tests/` | Tests for Control research primitives and Linux sandbox | Present; Linux integration requires bubblewrap |
| Product/security documentation | `docs/` | Architecture, threat model, privacy, roadmap, governance, and decisions | Present |

## Separation rules

- Keep company marketing pages in a dedicated website app. Do not turn the Studio desktop frontend into the company site.
- Keep Control enforcement and its claims separate from Studio UI until an integration is deliberately designed, reviewed, and tested.
- Keep any future commercial security product in its own application boundary, data model, and release process.
- Do not imply the Axiform Control Python prototype is wired into the desktop app or can contain arbitrary agents.

## Local entry points

- Desktop/browser UI: `npm run dev`; native desktop: `npm run tauri dev`.
- Python prototype tests: `python3 python/test_engine.py` and `PYTHONPATH=python python3 -m unittest discover -s python/tests -p 'test*.py'` from the repository root.
- Rust core: `src-tauri/`, tested with Cargo commands in `docs/TESTING.md`.

