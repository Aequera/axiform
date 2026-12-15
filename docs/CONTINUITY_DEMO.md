# Agent Continuity: synthetic demonstration

This is an early, local Python demonstration of a support workflow interrupted by a helpdesk outage. Tickets, payments, agents, incidents and approvals are simulated. No real integrations or customer data are used.

Run from the repository root:

```sh
PYTHONPATH=python python3 -m axiform_continuity.demo
PYTHONPATH=python python3 -m unittest discover -s python/tests -p 'test*.py'
```

The demo records an intent before invoking a simulated service, tracks interrupted work, classifies it for review, and applies recovery actions only after simulated operator approval. Replaying the same recovery should not duplicate a refund. A lost service response is an **unknown outcome**, not proof that a request failed; inspect the original idempotency key before considering a retry. A conflicting edit requires a deliberate operator choice. A suspected compromise triggers review, not an automatic undo.

## Boundaries and limitations

This is not a deployable continuity or payment system. Service state, identities and authentication are simulated and do not survive a process restart. The audit file is separate from services, but the demo uses an ephemeral key and no independent checkpoint. HMAC chaining can detect edits while the key and expected tip remain trustworthy; it does not by itself prevent deletion, truncation, key compromise, or concurrent-writer races. Real-world exactly-once behavior depends on external service guarantees, atomic idempotency, durable recovery and trusted observation. An unavailable or untrustworthy service may leave the outcome unresolved. A proposed compensation can itself fail or have side effects, and is not always a real reversal.

The broker mediates only the actions routed through it. This demo is not OS-level isolation, production authentication, autonomous threat detection, or a guarantee that all work will be recovered. It has no real model calls, external adapters, cloud deployment, multi-tenant controls, or independent security review. Do not use it with real financial transactions or customer data.

## Example run

For the included synthetic scenario, the report records 5 done, 3 not started, 3 half-done and 1 conflict before review. After the scripted operator decisions it reports 12 done and one simulated refund; repeating the completed recovery does not issue another refund. A separate simulated lost-response case and a flagged compromise case are held for review.

For a simulated conflict, the scripted operator supplies the ticket snapshot they reviewed. Recovery checks it against the current ticket, and the simulated helpdesk checks the version again during the write. The approval remains a scripted demonstration, not a real authenticated human decision. These checks do not establish atomicity across external payment and helpdesk systems.
