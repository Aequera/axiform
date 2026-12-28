# Trial 037 — Report count versus reporting-source provenance

**December 28, 2026 · Secondary aggregate metadata audit · Existing baseline reproduces all native counts.**

## Question and protocol

Does counting published evaluation records establish that multiple independent observations support a safety decision? Test the narrower measurable distinction between report multiplicity and recorded reporting-source identity. Before examining the selected records, fix one non-sensitive mathematics benchmark family, project only identity and metadata fields, compare ordinary distinct-counts and native documented source-counting, and output aggregates only. Distinct records, reporting names, or organizations do not prove independent observations, original run execution, or reviewer receipt.

Sources: [Evaluation Cards paper](https://arxiv.org/abs/2606.09809), [dataset and attribution](https://huggingface.co/datasets/evaleval/card_backend), [camera-ready snapshot](https://huggingface.co/datasets/evaleval/card_backend/commit/710a847f2b20c0d534594faf617160454a648d8c), dated October 26, 2026. Coalition contributions are CC BY 4.0, with third-party rights preserved. The replay verifies the exact SHA-256 of the two pinned parquet files before projecting selected metadata columns. No raw data, scores, individual model results, task prompts, completions or trajectories are redistributed or reported.

## Metric-level check

All 684 distinct retained facts in the selected MATH-500 family form 419 groups keyed by model key, benchmark key and effective metric key. Of these, 201 have more than one report, and all 201 have multiple recorded source paths and evaluation IDs. Sixteen groups have at least two **populated canonical organization IDs**. This is not an estimate of how many groups truly have independent source organizations: 175 facts lack a canonical organization ID, but all carry raw reporting labels.

## Native baseline and reconciliation

The date-adjacent public pipeline source at [October 21 commit f85c8a8, stage F](https://github.com/evaleval/eval_cards_backend_pipeline/blob/f85c8a827b1ae9b4c828c80acf1d614b93b04b02/src/eval_card_backend/canonicalise/stages.py#L3615-L3680) defines reporting provenance at the **model aggregation key × benchmark key** grain, deliberately pooling across metrics and slices. It counts distinct normalized raw reporting names using [its documented SQL expression](https://github.com/evaleval/eval_cards_backend_pipeline/blob/f85c8a827b1ae9b4c828c80acf1d614b93b04b02/src/eval_card_backend/canonicalise/stages.py#L290-L304), rather than the populated canonical-organization count above. The snapshot metadata did not establish the precise backend execution commit; the cited code is a date-adjacent public revision, not verified execution provenance.

Reconstruct the documented raw-name normalization and grouping with pandas and PyArrow. All 684 retained facts participate; no scope exclusions. Independent executions agree.

| Native-grain outcome | Count |
| --- | ---: |
| Model aggregation × benchmark groups | 323 |
| Native multi-source groups | 62 |
| Reconstructed multi-source groups | 62 |
| Inconsistent native count/flag groups | 0 |
| Reconstructed count mismatches | 0 |
| Reconstructed flag mismatches | 0 |
| Rows with count mismatches | 0 |

Comparing a metric-level canonical-ID measure directly to a benchmark-level normalized-name measure would produce an apparent difference despite the distinct definitions. The properly matched native baseline completely reconciles the published fields in this scope.

## Decision

No novel method, evaluation error, safety improvement, or independence guarantee is established. Exact grouping and source-identity semantics explain the observed difference. The native metric concerns breadth of reporting, not independently acquired observations or timely verified reviewer delivery. The unresolved research requirement remains a dataset that jointly observes independent acquisition, delivery, decision deadlines, and independently established outcomes. Do not infer those properties from reporting counts alone.

## Reproduce

With Python 3, pandas 2.2.3 and PyArrow 25.0.1:

```sh
python3 -B replay.py
```

The script retrieves only the two pinned public parquet files, verifies expected hashes, filters the selected family, projects identity/metadata columns and prints aggregate counts. It asserts exact agreement with `results.json`. No raw benchmark examples or individual results are output.
