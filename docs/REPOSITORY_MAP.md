# Repository map

This repository contains the Axiform Studio desktop product and the Axiform Control research prototype. It does **not** contain a separate company marketing website yet. `axiform.dev` is the intended public domain; the root Vite app is the desktop application's frontend and its browser preview, not the company site.

## Components

| Component | Location | Role | Status |
| --- | --- | --- | --- |
| Company website | Not present | Public company information for `axiform.dev` | To be added as a separate project or isolated `website/` app |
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
