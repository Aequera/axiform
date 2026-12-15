# Axiform architecture map

| Boundary | Observed implementation and authoritative design notes |
| --- | --- |
| Security desktop | React/TypeScript UI in `src/`, Tauri/Rust shell in `src-tauri/`, SQLite migrations and a narrow native picker/registration surface. The five routes and module boundaries exist. The [desktop architecture](docs/ARCHITECTURE.md), [threat model](docs/THREAT_MODEL.md), and [privacy notes](docs/PRIVACY.md) describe runtime and data handling. |
| Control engine | Python reference implementation in `python/axiform_oversight/`, separate from the desktop. It mediates registered tools, applies policy and approvals, and records audit events. The [Control architecture](docs/CONTROL_ARCHITECTURE.md) covers trust boundaries and platform assumptions. |
| Research | Existing [governance framework](docs/GOVERNANCE_FRAMEWORK.md), threat analysis, and Control prototype test evidence. The first benchmark and its publication workflow are proposed. |
| Website | A separately hosted ChatGPT Sites publication. The root Vite entry point renders the Security desktop UI for preview. The Site source checkout was outside the verified local inventory. |

Security’s Control Center may consume a future versioned Control API after reviewing authentication, authorization, data handling, and failure behavior. Research can exercise documented interfaces and attribute evidence to a revision and environment. Website communicates reviewed findings and capabilities. Track decisions affecting these boundaries in [DECISIONS.md](DECISIONS.md).
