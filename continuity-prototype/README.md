# Continuity scenario planner

An early local planning prototype. It reads a JSON scenario and classifies declared tasks by their declared service dependencies. Run it with `python3 continuity-prototype/planner.py continuity-prototype/example.json`.

Services may be `available`, `unavailable`, or `unknown`. Missing services and unknown states leave dependent tasks pending. Every task needs at least one dependency. The program performs no discovery, authentication, storage, business action, recovery, or enforcement. Its output depends entirely on the supplied scenario and does not establish that a real action is safe.
