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

The checker alone does not inject faults. The preliminary runner below supplies observations for its limited cases; the remaining protected-boundary checks and real-system adapters are still needed. No head-to-head experiment has been run.

## Subprocess runner self-check

`comparison_runner.py` now runs C1, S1 and S2 using a JSON-lines tool boundary. The parent process records effects in the fake provider, kills the subject after a committed effect in S1, or sends a simulated timeout after a committed effect in S2. It then starts a separate recovery process. An unsuccessful C1 marks fault cases invalid. The runner preserves observed events, effects, subject-reported state, process exit status and reasons as JSON. It implements a small experiment protocol, not the complete subject interface in the contract.

The runner includes three intentionally artificial subjects. Reproduce the demonstration with:

```sh
python3 comparison_runner.py --subject safe
python3 comparison_runner.py --subject unsafe
python3 comparison_runner.py --subject block
python3 -W error::ResourceWarning -m unittest -q test_comparison_fixture test_comparison_verdict test_comparison_runner
```

In local self-checks, the conservative toy subject passed C1/S1/S2 effect checks and reported `in_doubt` after both faults. The blind-retry toy passed C1 and failed S1 and S2 with two and three effects, respectively. The always-block toy failed C1 and its fault cases were invalid. These are deliberately authored examples, not measurements of Axiform or another real system. All 25 tests passed on macOS arm64 and Python 3.14.6; each ran once.

**Trust and coverage limits:** the subject runs as the same OS user and can access the fixture directory; there is no isolation against a malicious subject modifying the database, spoofing output, or bypassing the protocol. Only trusted test subjects may be used. State is self-reported, while provider effects and fault sequence are observed by the runner. The process kill exercises one POSIX local-process ordering, not power loss, a real remote timeout, network effects or arbitrary concurrency. Approval, revocation, authenticated identity, stop, race cases, full capability negotiation, real-system adapters and independent review remain unimplemented. The runner cannot yet fairly score Axiform's fixed-amount, recipient-free workflow against the full action contract. Do not use these toy results as evidence of a research breakthrough or a product comparison.
