# Continuity durable-state prototype

This early standalone Python component records synthetic task steps, incidents, handoffs and event history in a local SQLite database. It is not yet wired into the earlier simulated helpdesk/payment demo or the desktop application. It makes no network requests and does not operate real services. Use synthetic identifiers only; the store cannot detect all sensitive information.

From the repository root, using a directory you control:

```sh
PYTHONPATH=python python3 -m axiform_continuity_store --db /tmp/axiform-demo.sqlite create-task T1 refund read refund close
PYTHONPATH=python python3 -m axiform_continuity_store --db /tmp/axiform-demo.sqlite begin-step T1 read key-read
PYTHONPATH=python python3 -m axiform_continuity_store --db /tmp/axiform-demo.sqlite record-outcome T1 read confirmed
PYTHONPATH=python python3 -m axiform_continuity_store --db /tmp/axiform-demo.sqlite declare-incident I1 helpdesk
PYTHONPATH=python python3 -m axiform_continuity_store --db /tmp/axiform-demo.sqlite handoff T1 I1
PYTHONPATH=python python3 -m axiform_continuity_store --db /tmp/axiform-demo.sqlite begin-step T1 refund key-refund
PYTHONPATH=python python3 -m axiform_continuity_store --db /tmp/axiform-demo.sqlite status
```

Every command opens and closes the database, so the final status demonstrates persistence across processes. An outstanding intent is reported as `unknown`, including immediately after recording it: the store cannot know whether a separate service has received a request. Reusing the same operation key or replacing it with a new one is refused. The store does not dispatch or automatically replay actions. A later `record-outcome` command is a manually supplied observation, not verified evidence from a provider. Never use that command to assert success without checking the actual provider in a future integration. A handoff can be marked resolved only once all steps are recorded confirmed.

## Storage and limits

Migrations are ordered, transactional and checksum-checked. Task and incident state changes are committed in the same SQLite transaction as their local event. The database file is created owner-only; symlinks, non-regular files, files owned by another user, and files accessible by group or others are rejected at opening. Use a private directory and OS disk protections: ancestor-path races, storage encryption, backups, multi-user access and operating-system differences are not solved. No secrets or real customer data should be entered.

The event table is not an independently protected audit log. No HMAC checkpoint, durable keys, real user authentication, access control, approvals, agent broker integration, automatic incident detection, service adapter, atomic distributed transaction, or provider receipt verification exists here. SQLite cannot prove whether an external action happened, guarantee that a remote service is trustworthy, or provide exactly-once effects. Never reuse an uncertain action without provider-specific checks and an independently reviewed recovery process. The `confirmed` state and resolved handoff indicate only what the local operator recorded, not independently verified completion. A task may remain unknown indefinitely.

No existing production database is migrated by this component. Do not use it with real customer data or payments.
