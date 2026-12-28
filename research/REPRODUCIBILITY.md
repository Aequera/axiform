# Reproducibility

Axiform distinguishes a reproducible outcome, a third-party observation, and a discovered method. Replaying a result does not establish generalization, novelty, or product safety.

## Quick offline replay

```sh
python3 research/reproduce.py
python3 research/reproduce.py --study 027
python3 -m unittest discover -s research -p test_reproduce.py
```

Requires Python 3.12+ with the standard-library SQLite module. No package installation, token, live service access or production writes are required. The replay command runs only four explicitly reviewed scripts, without their optional live-query arguments. It compares the complete JSON structure and outcome rows, not just a hand-picked summary. For study 027, the SQLite runtime version is printed separately rather than treated as an outcome mismatch; all other fields must match. A failure exits nonzero and identifies the first differing JSON path.

| Replay | Source | Frozen result |
| --- | --- | --- |
| 019–020 | [analyze.py](cancellation-artifacts/analyze.py) | [analysis.json](cancellation-artifacts/analysis.json) |
| 022 | [analyze.py](publication-metadata/analyze.py) | [analysis.json](publication-metadata/analysis.json) |
| 026 | [trial026.py](effect-attribution/trial026.py) | [results.json](effect-attribution/results.json) |
| 027 | [trial027.py](receipt-absence/trial027.py) | [results.json](receipt-absence/results.json) |

The Research Reproduction workflow checks these four groups on Python 3.12 and 3.13. Check [Actions](https://github.com/Aequera/axiform/actions) for actual run results. It does not independently re-observe historical public metadata; frozen data reanalysis and fresh data collection are different.

## Other studies

The [public research log](RESEARCH_LOG.md) links to separate methods and source manifests. Some trials require a Linux kernel feature, native OpenTofu, signed provenance tooling, external public data or an exact pinned model/benchmark dataset; they are explicitly outside the fast offline verification suite. Follow each study's notes and use only disposable, authorized systems.

## Review checklist

- State the hypothesis, strongest available baseline, decision criterion, and threat model before comparing outcomes.
- Record tool versions, input sources and licenses, test selection, result files, and limitations.
- Preserve null and negative findings; keep reported outcomes aligned with the measured evidence.
- Report actual pass, fail and skip counts. Do not imply all historical studies can be rerun solely from this repository.
- Make each new fast fixture reviewed and deterministic before adding it to the replay allowlist. Do not execute arbitrary paths or live collectors in CI.
