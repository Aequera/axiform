# Privacy

## Current build

Axiform does not require an account and has no telemetry or network client. The native folder picker lets a user select a project directory. The current import implementation stores the canonical folder path, a display name, import time, and local audit event in SQLite. It does not read project files, scan content, execute code, or upload data. The database is stored in the OS application data directory and is not encrypted by the app.

The browser preview cannot import a folder; import is available only from the native desktop application. Five feature routes are shown, but planned routes do not collect data.

## Future collection requirements

Every future feature must disclose what it reads, where processing happens, retention, export behavior, and whether data leaves the device. Session content, agent configuration, telemetry, network/model calls, and project writes need separate explicit user approval. Default reports must redact credentials. API keys must use OS credential storage. Users must be able to inspect and remove locally stored projects, findings, events, and datasets before production release.

