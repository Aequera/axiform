# Trials 019–020 — Cancellation and rerun artifact metadata

December 27, 2026. Exploratory, fixed purposive samples from the public GitHub Actions API. Frozen normalized metadata snapshots include only selected run and artifact IDs, status, attempts, timestamps, expiration and reported sizes; artifact payloads were not downloaded. Direct read-only listing and run-status checks were used; no workflow was actually canceled or rerun for this study.

## Reproduce

```sh
python3 analyze.py > reproduced.json
cmp analysis.json reproduced.json
```

Optional fresh read-only check: `python3 analyze.py --verify-live` queries seven already selected public runs. Artifact expiration/deletion and changing live data can cause differences. The supplied snapshots are the fixed evidence for the recorded observations.

Trial 019: initial four canceled runs returned zero listed artifacts. In a supplementary thirty canceled VS Code, PyTorch and Rust runs, five listed 37 distinct non-expired artifact metadata rows (840,730,110 reported bytes); all five were first attempts. All creation timestamps were at or before the run's last update. This does not prove downloadability, post-cancellation creation, unsafe content, actual harm, or prevalence.

Trial 020: initial sixty completed runs yielded no reruns. A supplementary fixed cohort of ninety yielded two Next.js rerun IDs. Each listed 60 rows; 116/120 were reported created before the latest attempt, comprising 324,401,288 reported bytes. No explicit run_attempt field was in the artifact or nested workflow_run metadata; reported time intervals uniquely classified all 120 rows but are not authenticated causal attribution. The native attempt and timestamp join already excludes the 116 older rows. Intentional artifact reuse can be legitimate.

Sources: [Actions artifact REST API](https://docs.github.com/en/rest/actions/artifacts), [workflow runs and attempts REST API](https://docs.github.com/en/rest/actions/workflow-runs). Native API queries and joins are the strongest applicable baseline; no new protocol or production security claim.
