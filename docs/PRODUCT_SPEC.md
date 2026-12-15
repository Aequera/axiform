# Product specification

## Product goal

Give developers one local desktop workspace to inspect AI-generated software, understand AI coding agent configuration and activity, protect sensitive data at documented integration points, and test AI outputs.

## Product principles

- Local-first, with no required account or default source upload.
- Explicit consent for discovery, session content, telemetry, or network access.
- Evidence before claims: real findings and activity only, with provenance and limitations.
- Least privilege; no automatic execution of imported code, agent tools, MCP servers, or commands.
- Explain severity, evidence, location, remediation, and uncertainty.

## Modules and staged behavior

1. **Code Inspector:** authorized folder import; secret, dependency, static and insecure-pattern checks; real evidence/remediation; reasoned suppressions; result comparison; redacted reports. Folder registration is implemented in M1; scanning starts in M2.
2. **Security Center:** consent-based agent configuration discovery, inventory, risk review, policies, local audit. Planned M3.
3. **Control Center:** documented integrations for supported Codex, Claude Code, Cursor; local sessions/tool activity/errors; usage estimates clearly distinguished from actual usage; content permission. Planned M4.
4. **Privacy Firewall:** integration-scoped sensitive-data detection/redaction and authorized blocking. No encrypted traffic interception or root certificates. Planned M6.
5. **Testing Studio:** local datasets, model comparisons, deterministic assertions, optional AI evaluation, regression/security fixtures and exports. Planned M5.

## Current milestone acceptance

- Desktop shell and all five routes exist.
- User can register a local project via native folder picker and revisit it from the project list.
- No source contents are read during registration.
- Shared Rust models, SQLite migrations, CI and threat/privacy documentation exist.
- Missing modules are clearly labeled and have no simulated production activity.

