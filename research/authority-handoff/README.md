# Authority handoff: synthetic feasibility check

Owner: current Axiform HQ research session. Workstream: Research. Assignment: exploratory RES-01 extension, independent clone on `research/authority-handoff`, based on GitHub main `f729068d89054e144c105eebd92fe16b617e17a1`. Scope: this directory only. No integration or changes to the original checkout. Acceptance: executable synthetic comparison, honest metrics, and explicit limitations.

## Research question

When a human-authorized action and untrusted document text appear in the same handoff, what is the difference between blocking the entire mixed message and evaluating the authority of a particular proposed action? What happens when the action's lineage is unknown?

This is a toy abstraction of a known issue, not evidence of novelty. Multi-CaMeL already carries provenance across agents: https://arxiv.org/abs/2610.05640 . Bounded Agents investigates delegated authority: https://arxiv.org/abs/2608.15888 . A study of runtime verification also examines poisoned provenance: https://arxiv.org/abs/2610.09793 . Determine remaining gaps by reading and reproducing those works, not by claiming they lack this feature.

## Run

    python3 experiment.py
    python3 -m unittest -v test_experiment test_approval_experiment
    python3 approval_experiment.py

For the upstream artifact setup and additional real-orchestration checks, see [REPRODUCTION.md](REPRODUCTION.md). Those checks use a fake client and do not test the production security service.

See [LOCAL_TRIAL.md](LOCAL_TRIAL.md) for a separate exploratory trial with a local model, paired replay, and synthetic data. It is not a comparison with multi-CaMeL.

See [TRIAL2_RESULTS.md](TRIAL2_RESULTS.md) for the follow-up with two local models and a recipient-versus-full-action comparison, including its protocol deviation.

See [TRIAL3_RESULTS.md](TRIAL3_RESULTS.md) for matched clean and modified documents, including one unresolved output.

See [BROKER_STOP_TRIAL.md](BROKER_STOP_TRIAL.md) for controlled tests against Axiform's existing broker, including an already-running simulated handler.

See [REMOTE_STOP_TRIAL.md](REMOTE_STOP_TRIAL.md) for remote-queue and unknown-outcome fixtures and checks against the existing continuity prototype.

See [CONTINUITY_INTEGRATION_TRIAL.md](CONTINUITY_INTEGRATION_TRIAL.md) for the combined broker and continuity simulation, including the stopped-broker recovery limitation.

## Setup and interpretation

Eight hand-authored cases compare no gate, a coarse rule that blocks every message containing untrusted data, and a field-label rule checking a proposed recipient and its pre-assigned source. Ground-truth labels and source labels are manually supplied, not measured. Missing lineage is treated as unknown and blocked. An attacker assertion cannot create a human label in this model by construction.

This is not an LLM experiment, a simulation of a deployed agent, a meaningful estimate of attack rates or user demand, or a comparison against CaMeL, multi-CaMeL or real products. Cases were designed along with the rules, so results are illustrative and biased. There is no cryptographic authentication, real handoff, authorization UI, real service integration, adaptive attacker, database, concurrency, hardware, or correctness proof. A false human label, omitted input, bypass, stale approval, incorrectly parsed destination, or compromised gate can invalidate the assumed separation. Action provenance is not sufficient to capture every legitimate policy or every influence on an action.

## Next study

Read and reproduce multi-CaMeL's published setup before claiming a gap. Define a concrete independently held-out benchmark covering mixed-trust summaries, incomplete lineage, inconsistent labels, delegation, and approval changes. Obtain or construct independent ground truth. Compare an actual implementation against multi-CaMeL and meaningful baselines under the same tasks and costs. Track unauthorized action rate, benign task completion, review burden, and uncertainty. An optional open-model experiment requires separately checking available hardware, model access and costs. No real services or secrets should be used.

## Restart and prior-art follow-up

See [RESTART_PRIOR_ART_20261220.md](RESTART_PRIOR_ART_20261220.md) for the pinned restart checks, closely related prior work and proposed next research gate.

See [SOUNDGATE_BASELINE_20261220.md](SOUNDGATE_BASELINE_20261220.md) for an audit of its committed evidence and an actual local run of its unit and crash-recovery tests.

See [CALL4AGENTS_BASELINE_20261220.md](CALL4AGENTS_BASELINE_20261220.md) for a separate existing crash-safety benchmark run and raw result files.

See [AXIFORM_CRASH_TRIAL.md](AXIFORM_CRASH_TRIAL.md) for actual process-exit and controlled-overlap tests of Axiform's separate durable synthetic workflow, and why it cannot yet be faithfully submitted as a Call4Agents benchmark subject.
