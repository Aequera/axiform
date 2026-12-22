# One-use synthetic admission: controlled trial

Follow-up: [stopped observation trial](STOPPED_OBSERVATION_TRIAL.md) observes a late simulated provider effect while the toy gate remains stopped and compares a limited case with Call4Agents.

Workstream: Research. Scope: local SQLite fixtures on `research/recovery-durable-stop`; no real approvals, identities, providers, network actions, agent integrations, or product changes. This follows [the durable stop trial](DURABLE_STOP_TRIAL.md), whose initial toy permits the same ticket to be used more than once.

## What was tested

`single_use_gate_trial.py` is a separate toy variant. It records a ticket, action and generation in the local database. Inside one SQLite write transaction it checks the current stop and authorization flags, action and ticket, marks the ticket used, and optionally appends a fake local-effect row. A completed admission cannot use that same ticket again in this toy. The ticket is an enumerable integer and is **not** authenticated; this is concurrency research, not authorization security.

Four tests passed:

- The same ticket produced one local effect, then was refused after reopening in another process.
- Four competing processes using the same ticket produced one admitted local effect. This particular test was also repeated 10 times, with the same assertion passing each time. Scheduling was uncontrolled and this does not prove all possible interleavings.
- Revocation and reauthorization invalidated the older ticket, and a subsequent stop blocked a later ticket.
- A worker admitted an external action and exited abruptly **before** any simulated external effect. The spent ticket remained unavailable and no local effect existed, so the legitimate work could not be completed by repeating that ticket.

The last case exposes the safety/availability tradeoff; this toy does not determine whether an actual provider effect happened and has no reconciliation or recovery operation. It does not claim to prevent a remote duplicate, cancel an in-flight operation or guarantee safe automatic resumption. A local effect is a row in the same database transaction as the ticket update, which is a stronger assumption than an independent service. The fixture also stores its fake authority and stop in a same-user writable database with no authentication or protection from a malicious process. It does not establish novel research: transactional one-use admission is an established design pattern.

## Verification

From this directory, `python3 -m unittest -v test_single_use_gate_trial test_durable_gate_trial` passed **11 tests** on macOS arm64, Python 3.14.6. The single-use concurrency test was separately repeated **10 times**. The combined research suite passed **77 tests**, with the previously observed Call4Agents SQLite `ResourceWarning`s. No real provider or credentials were used, and no independent review was performed.

Next: explicitly represent uncertain external outcomes and test safe evidence-gathering, permission changes, and provider-supported idempotency without allowing a spent ticket to silently authorize another effect. Compare any proposed recovery protocol to established Call4Agents and SOUNDGATE behavior under matching provider and stop assumptions. The research needs trustworthy identity and independent verification before any production use.
