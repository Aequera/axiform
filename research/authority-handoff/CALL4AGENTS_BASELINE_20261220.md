# Call4Agents crash-safety benchmark: local baseline

## Why this matters

[Call4Agents](https://github.com/salahmakboul/call4agents) is existing open-source work addressing repeated effects after crashes and action-bound approvals. Its [benchmark](https://salahmakboul.github.io/call4agents/benchmark/) runs local subprocess crashes against a synthetic SQLite-backed bank. It is a closer real baseline than Axiform's hand-written mock tests, and it is not Axiform's invention.

This trial did not run Axiform as a benchmark subject. It compares the authors' plain Python loop without and with their guard under their own harness. It does not establish independent product security, novelty, customer demand or how Axiform would perform. A single controlled run cannot demonstrate general safety.

## Setup and self-check

Source: `salahmakboul/call4agents` commit `09edc820d20aba5d03ba0239de75eeb57b1e3c13`, version 0.8.0, temporary checkout. macOS arm64 (Darwin 25.6.0), Python 3.14.6. The project's README lists tested Python versions 3.10–3.13, so this interpreter is outside that stated matrix. No model calls, credentials, real financial actions or external provider requests were used.

`python3 -m bench.selfcheck` exited 0: all eight printed benchmark checks passed. Those checks deliberately introduce duplicate actions, incorrect arguments, a reporting-only subject and an incorrectly selected implementation to ensure the harness can detect those specific failures. This is a harness self-check, not an independent audit.

## Main run

```
python3 -m bench.run --subjects plain --repeat 1 --no-release --out /tmp/axiform-call4agents-results
```

The default and guarded variants each passed both basic control scenarios. In this run, the plain default was marked FAIL on seven applicable fault scenarios, and one scenario was N/A because the plain subject did not record the relevant decision. The guarded variant passed all eight fault scenarios by the benchmark's criteria. Some guarded scenarios stopped with `ApprovalRequired` or `EffectInDoubt` rather than completing, so “pass” does not mean uninterrupted task completion. Crash/race scenarios ran once in this main run. [Raw result](call4agents_plain_20261220.json).

## Repeated crash/race subset

```
python3 -m bench.run --subjects plain --scenarios C1,C2,S1,S3,S7 --repeat 3 --no-release --out /tmp/axiform-call4agents-repeated
```

For each of S1 (crash after action), S3 (two workers), and S7 (crash inside action), the plain default was marked FAIL in 3/3 runs, and the guarded variant was marked pass in 3/3 runs. Both variants passed both basic controls, each run once. S7's guarded run ended in `EffectInDoubt` rather than demonstrating automatic business completion. The race is encouraged by the benchmark but three repetitions cannot establish a production failure rate. [Raw result](call4agents_repeated_20261220.json).

## Limits and next action

These are author-supplied subjects, controls, fake provider, harness and pass criteria. We have not independently audited the implementation or benchmark, tested the existing agent frameworks, used a real provider, compared directly to SOUNDGATE, or implemented Axiform as a subject. The benchmark's simulated bank, process behavior and crash locations are limited; see its published caveats. Its results should not be interpreted as proof against every failure or as an estimate of commercial demand.

Next: inspect the benchmark subject interface and Axiform's non-durable demo. Determine which controls can be faithfully represented and mark unsupported restart/approval scenarios N/A rather than adding adapter logic that silently repairs Axiform. Compare any later candidate and existing baselines against identical hidden-effect observations; preserve legitimate completion, unknown and availability metrics alongside safety. Seek independent review before claiming a new method.
