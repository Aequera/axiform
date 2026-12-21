# Common comparison fixture: first implementation

Workstream: Research, RES-01. Scope: research-only simulated provider and self-tests on the authority-handoff branch. No product or shared HQ files were changed.

`comparison_fixture.py` defines the draft contract's action fields and an independent SQLite-backed fake provider. Each invocation commits a distinct effect: it deliberately provides no idempotency, lookup, cancellation, approval or security enforcement. Experiment code may read the fixture's database separately from the subject's own reports. Two controlled faults simulate a lost response or process exit **after** the fixture's SQLite transaction commits. This is not a real payment, network timeout, machine power loss, or distributed-system durability test.

Run from this directory:

```sh
python3 -m unittest -v test_comparison_fixture
```

The tests check field preservation, distinct effects for repeated calls, persistence after a timeout and abrupt subprocess exit, rejection of malformed actions, and that absent provider evidence raises an error instead of being mistaken for zero effects. They test the fixture itself; they are not scores for Axiform, Call4Agents or SOUNDGATE.

Observed locally: 6 tests passed on Python 3.14.6, macOS arm64. Each test ran once. No independent review or cross-platform run was performed.

Next: build predeclared scenario runners and verdict logic, including positive controls, fault-ordering evidence, actual attempts at protected boundaries, and explicit unsupported/invalid results. Then inspect and implement faithful adapters without inserting safety behavior. The fixture does not yet implement barriers, revocation, stop semantics, a subject interface, a scoring oracle or a full benchmark. No head-to-head experiment has been run.
