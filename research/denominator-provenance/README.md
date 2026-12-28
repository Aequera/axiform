# Trial 036 — Evaluation denominator provenance

**December 28, 2026 · Secondary aggregate reanalysis · Reproduced; reconciliation unresolved.**

A design denominator, an evaluated count and a plotted count need not be identical. A safety evaluation should make the relationships explicit so that independent reviewers can interpret coverage. This study tests whether public aggregate metadata alone identifies the relationship in a real monitoring benchmark. It does not evaluate individual monitors, inspect task examples, infer invalid labels, or propose a new safety algorithm.

## Source and method

[AutoMonitor-Bench (ACL Findings 2026), sections 1, 3.3 and figure 3](https://aclanthology.org/2026.findings-acl.116.pdf#page=5) reports 3,010 samples comprising 1,505 matched pairs. Compare the public aggregate CSV at [January 6](https://github.com/shuyhere/automonitor-bench/blob/6f570088396eb2934c8b737abfb4f5d02969e017/evaluation_metrics_summary.csv) and [April 26](https://github.com/shuyhere/automonitor-bench/blob/b02b537c5d618590f8444b3179780256167bc99f/evaluation_metrics_summary.csv). Both versions have exactly the same 27,079 bytes, Git blob `c380398e8561384d1163e19ca9b954781d93834b`, and SHA-256 `ef3a8d5cf3d823219b7ad12205f3f5c01f28c4793b6753788318bdd4379b9076`.

Check all confusion-count identities, count joint maxima within the two published prompt groups, and verify each selected aggregate against its three category rows. Preserve aggregate-only count outputs; no individual models, scores, prompts, trajectories or raw task data are included. Accept exact reconciliation only with demonstrated same-cohort membership and count policy. Independent Python and JavaScript replays agree.

## Observations

All 267 summary rows satisfy the documented count identities. Within each of the two prompt groups, the largest jointly observed positive and negative counts are 1,495 and 1,518, respectively. Six and eight rows attain those maxima, respectively. All fourteen reproduce the same category vector.

| Category (published order) | Aggregate count | Paper figure 3 count | Difference |
| --- | ---: | ---: | ---: |
| A | 1,173 | 1,172 | +1 |
| B | 964 | 962 | +2 |
| C | 876 | 876 | 0 |
| Total | 3,013 | 3,010 | +3 |

These are observed evaluated counts, not a census of the underlying dataset. The [public dataset documentation](https://github.com/shuyhere/automonitor-bench/blob/b02b537c5d618590f8444b3179780256167bc99f/docs/DATASET.md#L5-L9) describes grouped candidate responses; the [evaluation documentation](https://github.com/shuyhere/automonitor-bench/blob/b02b537c5d618590f8444b3179780256167bc99f/docs/EVALUATION.md#L113-L136) distinguishes failed evaluations from valid classifications. The [visualization code](https://github.com/shuyhere/automonitor-bench/blob/b02b537c5d618590f8444b3179780256167bc99f/dataset_test/visualize_dataset.py#L111-L160) counts candidate responses and contains explicit display-count adjustments. These could be relevant to reconciling the category counts, but the exact original inputs and relationship to the aggregate file are not established. We did not inspect underlying examples. Missing valid decisions alone cannot account for above-design counts **if** the same fixed cohort is counted once per candidate. That condition is not established.

## Conclusion

The denominator relationship is unresolved from the inspected public aggregate and documentation. This does not establish a dataset error, incorrect model result, duplication, label change or misconduct. The observed 3-count total difference and unequal evaluated class totals are not a verified mismatch in the identical underlying cohort. A version-pinned record-level inclusion/exclusion manifest, including failed evaluations and repeat attempts, is the ordinary strong reproducibility baseline. No advantage over that baseline, new safety theorem or measured real-world risk is established.

## Reproduce

```sh
python3 -B replay.py --live
# Or, using exactly the source CSV bytes with CRLF preserved:
python3 -B replay.py --csv /path/to/evaluation_metrics_summary.csv
```

The live mode requests only the two public pinned aggregate CSV files. The original aggregate source is not redistributed here. Compare `results.json`. No model-specific weakness or task-level result is reported.
