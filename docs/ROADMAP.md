# Roadmap

1. **Foundation (current):** Tauri shell, five routes, typed modular core, SQLite migrations, project registration, threat model, tests and CI.
2. **Code Inspector:** review scanner tools/licenses/provenance, add bounded real scans, findings, suppression, comparisons and redacted reports; verify with intentionally vulnerable synthetic fixtures.
3. **Security Center:** consent-based supported agent discovery, inventory, policies and local audit log. Never auto-run discovered tools.
4. **Control Center:** documented versioned agent adapters, activity history, errors and sourced usage estimates/actuals with explicit session-content permission.
5. **Testing Studio:** datasets, model output comparison, deterministic assertions, schema/task checks, optional evaluator and exports.
6. **Privacy Firewall:** integration-scoped detection/redaction and authorized blocking. No encrypted traffic interception or security-control bypass.
7. **Release hardening:** cross-platform filesystem and storage review, integration tests, accessibility, packaging, signing, update provenance, license and release readiness.

Each stage adds explicit acceptance checks and documents platform/feature limits before enabling it in production mode.

