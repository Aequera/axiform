# Continuity durable-state prototype

This early standalone Python component records synthetic task steps, incidents, handoffs and event history in a local SQLite database. A separate synthetic refund workflow now writes each step to this store before it calls an in-memory simulated service. It is not wired into the earlier oversight-broker demo or the desktop application. It makes no network requests and does not operate real services. Use synthetic identifiers only; the store cannot detect all sensitive information.

From the repository root, using a directory you control:

```sh
PYTHONPATH=python python3 -m axiform_continuity_store --db /tmp/axiform-demo.sqlite create-task T1 refund read refund close
PYTHONPATH=python python3 -m axiform_continuity_store --db /tmp/axiform-demo.sqlite begin-step T1 read key-read
PYTHONPATH=python python3 -m axiform_continuity_store --db /tmp/axiform-demo.sqlite record-outcome T1 read confirmed
PYTHONPATH=python python3 -m axiform_continuity_store --db /tmp/axiform-demo.sqlite begin-step T1 refund key-refund
PYTHONPATH=python python3 -m axiform_continuity_store --db /tmp/axiform-demo.sqlite declare-incident I1 helpdesk
PYTHONPATH=python python3 -m axiform_continuity_store --db /tmp/axiform-demo.sqlite handoff T1 I1
PYTHONPATH=python python3 -m axiform_continuity_store --db /tmp/axiform-demo.sqlite status
```

Every command opens and closes the database, so the final status demonstrates persistence across processes. An outstanding intent is reported as `unknown`, including immediately after recording it: the store cannot know whether a separate service has received a request. Reusing the same operation key or replacing it with a new one is refused. The store does not dispatch or automatically replay actions. A later `record-outcome` command is a manually supplied observation, not verified evidence from a provider. Never use that command to assert success without checking the actual provider in a future integration. A handoff can be marked resolved only once all steps are recorded confirmed.

## Storage and limits

Migrations are ordered, transactional and checksum-checked. Task and incident state changes are committed in the same SQLite transaction as their local event. The database file is created owner-only; symlinks, non-regular files, files owned by another user, and files accessible by group or others are rejected at opening. Use a private directory and OS disk protections: ancestor-path races, storage encryption, backups, multi-user access and operating-system differences are not solved. No secrets or real customer data should be entered.

The event table is not an independently protected audit log. No HMAC checkpoint, durable keys, real user authentication, access control, approvals, agent broker integration, automatic incident detection, service adapter, atomic distributed transaction, or provider receipt verification exists here. SQLite cannot prove whether an external action happened, guarantee that a remote service is trustworthy, or provide exactly-once effects. Never reuse an uncertain action without provider-specific checks and an independently reviewed recovery process. The `confirmed` state and resolved handoff indicate only what the local operator recorded, not independently verified completion. A task may remain unknown indefinitely.

No existing production database is migrated by this component. Do not use it with real customer data or payments.

## Run and review an interrupted synthetic workflow

Use a new database path in a private directory, replacing `PATH` below:

```sh
PYTHONPATH=python python3 -m axiform_continuity_store --db PATH simulate-refund T1 I1
PYTHONPATH=python python3 -m axiform_continuity_store --db PATH review
```

The first command scripts a synthetic ticket read and a refund whose response is deliberately lost, then records an incident and handoff. The second command displays persisted task, step, incident, and handoff state in a read-only terminal view. It does not authenticate an operator or issue approvals, and cannot verify or correct the simulated refund after the fixture exits. Fixture state is in memory and does not survive the command, while SQLite records do. The workflow is separate from the oversight broker: no agent isolation or policy-enforcement claim is made. The database refuses new steps for queued handoffs; there is no authenticated recovery or resume mechanism yet.

## Graphical review prototype

To open a read-only view of an existing database on a computer with a working Python Tk installation and graphical session:

```sh
PYTHONPATH=python python3 -m axiform_continuity_store.gui PATH
```

The window shows the same synthetic review information and provides refresh. It does not create or modify the database, approve actions, authenticate operators, connect to a service, or collect data. The data-reading functions were tested; graphical launch was not verified in the current environment because initializing a Tk window terminated the process. It is not a packaged desktop application.

## Decision and integration groundwork

`operator.py` is an in-memory decision experiment using the existing action-bound approval primitive. It binds a proposed decision to a snapshot, defaults to denying authentication unless a host supplies a verifier, expires tokens, and invalidates them across process instances. It has no built-in human verifier, graphical approval flow, provider evidence, transactional check-and-execute or action dispatcher. A successful test is not authority to perform a real action.

`receipts.py` compares candidate receipt fields to an expected synthetic operation. Missing information remains unknown and differing identity or operation fields are conflicts. Even an exact match requires independent provider authentication and verification; the matching code does not contact a provider, verify its identity or change the journal. The in-memory test verifier and candidate matching are not production security controls.

## Stripe sandbox research and offline adapter groundwork

Stripe is the first proposed sandbox target for the synthetic support/refund story. `stripe_reader.py` accepts an injected fake transport and validates the shape of a test-mode refund response; it does not open a network connection, accept API credentials, verify Stripe's identity or account, change local task state, or create refunds. Matching fields are candidates, not trusted evidence. No real sandbox test has been run.

`operations.py` records a synthetic operation-key reservation and a SHA-256 fingerprint of supplied action fields in a new, ordered migration. It rejects duplicate reservations and mismatched reserved keys when `begin_step` runs. The reservation is optional and the runtime does not validate a later dispatch payload against its hash; it is not an authorization or production dispatch boundary. Hashing does not conceal guessable data. Do not include secrets or customer data. Existing workflow calls do not automatically use the binding.

Stripe documents that v1 idempotency keys can be removed after they are at least 24 hours old; reuse after removal can create a new request. A timeout or absence of a response therefore cannot justify indefinite retries. A real adapter needs a documented account-bound receipt lookup, protected credential storage, explicit user setup, narrowly scoped test-only credentials, a trusted transport, payload binding at dispatch, conservative handling of unavailable or ambiguous results, and independently reviewed tests before any remote mutation. Never paste API keys into chat, source, SQLite, logs or reports.

References: https://docs.stripe.com/api/idempotent_requests and https://docs.stripe.com/testing-use-cases.
