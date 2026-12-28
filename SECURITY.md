# Axiform security policy

The Axiform Security desktop development build currently supports local project registration. Scanner functionality is planned. Axiform Control is a separate oversight prototype with mediated-tool tests and platform-specific containment limits.

## Requirements by workstream

- **Security:** Use explicit consent, least-privilege Tauri capabilities, bounded reads, redaction, and platform credential storage where credentials are needed. Keep imported content untrusted and prevent execution during import or scanning.
- **Control:** Apply default-deny policy outside the model, bind human approvals to the action, and enforce permissions at trusted boundaries. Document the difference between brokered actions and operating-system containment. Record unsupported environments and residual risks.
- **Research:** Publish scope, methods, reproducibility requirements, and limitations. Use authorized, controlled evaluation data and protect credentials and private material in reports and fixtures.
- **Website:** Publish evidence-backed claims and use clear evidence labels. Limit any future collection to disclosed, consented purposes. Keep product source, credentials, and research data within their authorized release boundaries.

## Reporting a vulnerability

Do not include source code, credentials, or personal data in a public issue. For a confidential initial report, contact [contact@axiform.dev](mailto:contact@axiform.dev) with a brief description and request a suitable disclosure channel before sending sensitive details or files. This mailbox is not a promise of encrypted receipt or a response SLA. Include the affected version, platform, steps to reproduce, and a minimal impact description. Do not test against systems or projects you do not own or have written authorization to assess.

## Security commitments

- Project folders are selected by the user through a native picker. Current import stores only the canonical path and import event; it does not read or execute project files.
- No telemetry, cloud account, upload, network monitoring, or agent session collection exists in the current build.
- The frontend has no shell capability. No arbitrary command execution interface is exposed.
- Future changes that add collection, scanning, or file modification must describe permissions, retention, redaction, and consent before release.

## Scope and disclosure

Supported releases and coordinated disclosure timing will be defined before a public production release. There is no production support SLA during the prototype milestones. See `docs/THREAT_MODEL.md` for assumptions and known gaps.

