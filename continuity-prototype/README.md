# Continuity scenario planner

An early local planning prototype. It reads a JSON scenario and classifies declared tasks by their declared service dependencies. Run it with `python3 continuity-prototype/planner.py continuity-prototype/example.json`.

Services may be `available`, `unavailable`, or `unknown`. Missing services and unknown states leave dependent tasks pending. Every task needs at least one dependency. The program performs no discovery, authentication, storage, business action, recovery, or enforcement. Its output depends entirely on the supplied scenario and does not establish that a real action is safe.

Run `python3 continuity-prototype/drill.py` for an in-memory exercise with a simulated identity outage, staged support-ticket changes, and reconciliation against a restored ticket service. A changed or missing ticket is flagged for review. This exercise does not perform real recovery, authorization, synchronization, or network calls.
