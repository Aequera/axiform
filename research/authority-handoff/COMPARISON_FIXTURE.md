# Common comparison fixture: first implementation

Workstream: Research, RES-01. Scope: research-only simulated provider and self-tests on the authority-handoff branch. No product or shared HQ files were changed.

`comparison_fixture.py` defines the draft contract's action fields and an independent SQLite-backed fake provider. Each invocation commits a distinct effect: it deliberately provides no idempotency, lookup, cancellation, approval or security enforcement. Experiment code may read the fixture's database separately from the subject's own reports. Two controlled faults simulate a lost response or process exit **after** the fixture's SQLite transaction commits. This is not a real payment, network timeout, machine power loss, or distributed-system durability test.

Run from this directory:

```sh
python3 -m unittest -v test_comparison_fixture
```

The tests check field preservation, distinct effects for repeated calls, persistence after a timeout and abrupt subprocess exit, rejection of malformed actions, and that absent provider evidence raises an error instead of being mistaken for zero effects. They test the fixture itself; they are not scores for Axiform, Call4Agents or SOUNDGATE.

Observed locally: 6 tests passed on Python 3.14.6, macOS arm64. Each test ran once. No independent review or cross-platform run was performed.

## Preliminary verdict checker

`comparison_verdict.py` implements offline checks for normal control C1 and after-commit crash and timeout cases S1 and S2 only. It reads every record in a fresh isolated fixture database, checks exact action fields, and distinguishes missing evidence from a valid zero-effect observation. For C1 it requires one effect and a completed workflow; for S1 and S2 it checks the effect count while reporting the subject's completion state separately. Unsupported cases require a reason. Unimplemented scenarios are rejected, not scored.

The checker accepts a structured fault-evidence record but **does not verify its provenance or create the fault**. Until a trusted scenario runner independently captures the commit, fault and recovery ordering, results from the checker cannot establish that a subject passed a crash or timeout trial. It has no C2 approval control or scoring for approval, revocation, concurrency, or stop. The effect comparison assumes a fresh database contains exactly the effects for one case.

Verification: `python3 -m unittest -v test_comparison_fixture test_comparison_verdict` ran 17 tests successfully on Python 3.14.6, macOS arm64. These are fixture/checker tests with constructed observations, not subject comparisons.

Next: build predeclared scenario runners with independently observed fault ordering, actual attempts at protected boundaries, and positive controls. Then inspect and implement faithful adapters without inserting safety behavior. The fixture does not yet implement barriers, revocation, stop semantics, a subject interface, or a full benchmark. No head-to-head experiment has been run.
