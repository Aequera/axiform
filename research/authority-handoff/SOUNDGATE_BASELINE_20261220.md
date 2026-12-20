# SOUNDGATE baseline: partial reproducibility check

## Why this baseline matters

The independent paper [Stop Means Stop](https://arxiv.org/abs/2607.14166) and its [SOUNDGATE artifact](https://github.com/sajjadanwar0/soundgate-paper) address authorization barriers, cancellation, replay and restart. This is substantial prior work directly related to Axiform's proposed control direction. The existence of this work rules out claiming that stopping or resuming agent actions after crashes is a new Axiform concept.

## Source and environment

SOUNDGATE source: GitHub commit `4bcb42cb52aa46be5714af5d28c516caa5e13e39`, downloaded to an isolated temporary checkout. Rust `1.96.0` / Cargo `1.96.0`, macOS arm64. No external model, paid service, real payments or credentials were used. Crate dependencies were resolved from the artifact's lockfile into temporary directories. This note records the actual checks below, not an audit of the project's entire code or an independent security review.

## Actual commands and results

From the artifact root:

```
./reproduce.sh --audit-only
```

Exited 0 and printed “All audit checks passed.” This script compares the authors' committed result files and receipts to the script's expected numbers. It does not re-run the live-model experiments, model checker, network-enforcement tests or performance measurements. Passing checks establish consistency of those saved artifacts with the script, not independent validation of their original collection or real-world efficacy.

From `soundgate/`, using temporary Cargo cache and target directories:

```
cargo test --locked --lib
cargo test --locked --test wal_recovery_barrier -- --nocapture
```

The library unit tests reported **20 passed**. The WAL recovery test reported **3 passed**, including an actual local subprocess crash/restart test with **268 fixture histories**, zero prohibited releases, zero refused restarts and zero malformed logs according to the test's own oracle. Its other two checks reject an already-corrupted merged log and simultaneous use of the same log. These tests invoke the SOUNDGATE executable locally and perform no real financial actions. The result is limited to this single-machine artifact, tested inputs and environment; no external provider or distributed recovery was evaluated.

The accompanying README explains that this restart test was added after a previously reported torn-log recovery flaw in version 0.1.3. We ran the current checked-out 0.1.4 artifact, not the old version, and did not independently reproduce that earlier defect.

## Comparison with Axiform, with limits

Axiform's pinned simulated continuity demo `6eecf101d6a43847d2073b34d2d4bb63bc892a2c` has a stop scoped to one demo instance; [restart checks](RESTART_PRIOR_ART_20261220.md) show a fresh instance cannot reopen an old audit with its new ephemeral key, and a separate instance does not inherit a stop. Axiform and SOUNDGATE have **not** been run under the same harness, event contract or cases. The tests above therefore cannot rank their security or directly compare pass rates. They do establish that SOUNDGATE already implements and tests durable gate recovery that Axiform's demo lacks.

## Candidate next evaluation

Before inventing another gate, compare existing systems under a common, independently reviewable scenario: an action is accepted by a simulated provider, the acknowledgement is lost, authority changes, and a process restarts. Explicitly vary whether the provider supports lookup, cancellation, stable identifiers and trustworthy evidence. Measure unauthorized effects, legitimate completions, unresolved cases and setup cost; keep provider behavior and scorer outside the system under test. Include Axiform, SOUNDGATE where the case is in its supported scope, and a no-gate baseline. Cases that a system cannot meaningfully represent must be marked not applicable rather than passed or failed. Do not claim we discovered a new vulnerability or a novel solution without the actual comparison.

[Call4Agents' published crash-safety benchmark](https://salahmakboul.github.io/call4agents/benchmark/) already exercises related scenarios using scripted models and a fake bank. Assess whether its existing harness can be reused before writing another benchmark. No comparison against Call4Agents was run in this check.
