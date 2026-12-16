# Axiform architecture map

| Boundary | Observed implementation and authoritative design notes |
| --- | --- |
| Security desktop | React/TypeScript UI in `src/`, Tauri/Rust shell in `src-tauri/`, SQLite migrations and a narrow native picker/registration surface. The five routes and module boundaries exist. The [desktop architecture](docs/ARCHITECTURE.md), [threat model](docs/THREAT_MODEL.md), and [privacy notes](docs/PRIVACY.md) describe runtime and data handling. |
| Control engine | Python reference implementation in `python/axiform_oversight/`, separate from the desktop. It mediates registered tools, applies policy and approvals, and records audit events. The [Control architecture](docs/CONTROL_ARCHITECTURE.md) covers trust boundaries and platform assumptions. |
| Research | Existing [governance framework](docs/GOVERNANCE_FRAMEWORK.md), threat analysis, and Control prototype test evidence. The first benchmark and its publication workflow are proposed. |
| Website | A separately hosted ChatGPT Sites publication. The root Vite entry point renders the Security desktop UI for preview. The Site source checkout was outside the verified local inventory. |

Security’s Control Center may consume a future versioned Control API after reviewing authentication, authorization, data handling, and failure behavior. Research can exercise documented interfaces and attribute evidence to a revision and environment. Website communicates reviewed findings and capabilities. Track decisions affecting these boundaries in [DECISIONS.md](DECISIONS.md).

## Continuity durable-state prototype

A separate Python SQLite journal in `python/axiform_continuity_store/` records synthetic task steps, incidents, handoffs and local events in the same transactions. It provides a CLI and ordered checksum-verified migrations. A separate synthetic refund workflow now records to this store before calling in-memory fixture services. It does not yet connect to the earlier brokered demo, the desktop UI, an external service or a real identity provider. Open intents remain unknown across restarts and are never automatically dispatched. Local events are not the HMAC audit chain and do not prove remote actions. See `docs/CONTINUITY_STORE.md` for data handling and limits.

The Continuity prototype includes a separate Tk read-only review window and an experimental in-memory operator-decision wrapper around the existing action-bound approval primitive. The wrapper defaults to denying authentication, requires a host-supplied verifier, binds decisions to local task state and has no action dispatcher. A separate offline receipt matcher is not provider authentication or remote confirmation. Neither experiment constitutes production authentication or real-service integration. Tk data access is covered by tests; GUI launch remains unverified in the current environment. See `docs/CONTINUITY_STORE.md`.

The continuity store has an optional synthetic operation reservation that records an action fingerprint and rejects mismatched reserved operation keys. It is not mandatory at dispatch and does not validate dispatched payloads. The first proposed external adapter targets Stripe's sandbox, but the current Stripe reader only validates fake response shapes through an injected callable, makes no network calls, and cannot authenticate provider or account identity. No real integration is connected. See `docs/CONTINUITY_STORE.md`.
