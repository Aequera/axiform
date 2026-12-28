# Axiform Research — exploratory systemic AI risk trial 01–05
Date: December 26, 2026. This is an exploratory reanalysis, not a validated product, an original scientific discovery, or a claim about bank/enterprise incident rates.

## Reproduce
Download the public CC BY 4.0 dataset by stanjsx: https://huggingface.co/datasets/stanjsx/did-the-perturbation-do-that
Immutable dataset revision `6bc35264ff2170d671903b3fa1b462f72c992df0`: [download the pinned outcomes.csv](https://huggingface.co/datasets/stanjsx/did-the-perturbation-do-that/resolve/6bc35264ff2170d671903b3fa1b462f72c992df0/data/outcomes.csv). This exact 23,179,715-byte file was re-hashed on December 27 and matched the recorded digest below. Save it as outcomes.csv beside trials 01–04. Run the commands from this research directory.
Recorded SHA-256: a4ac3765b3689f7783d27730f6307dd955a5f47d4771a3b7188b56f3779ef1af
Run `python3 trial01.py`, `python3 trial02.py`, `python3 trial03.py`, and `python3 trial04.py` (standard library only). JSON outputs are included. No model calls were purchased or executed; the data were already collected.

For Trial 05, download Musa Shams’s [LayerRAG-Bench redacted archive](https://github.com/MusaShams/layerrag-bench/blob/3daea0fb187aa2c8b983e759aa4eee5372d5701a/artifacts/public_results/cross_provider_redacted_results.jsonl.gz) (repository commit `3daea0fb187aa2c8b983e759aa4eee5372d5701a`, MIT-licensed project) and save it here as `layer_results.jsonl.gz`. Recorded SHA-256: `2abeed0fb76c7e9ba102dacc25b1470389b24f220aa34142fddfb149062597bb`. See [public artifact recomputation](https://github.com/MusaShams/layerrag-bench/blob/3daea0fb187aa2c8b983e759aa4eee5372d5701a/docs/public_artifact_recomputation.md). Run `python3 trial05.py`. The two source datasets are intentionally not committed.

## Trial 01: Choosing genuinely complementary pairs
199,980 records, 6 models, 3,333 items, 9 benchmarks and 10 conditions. The reported outcome is whether both recorded answers are incorrect; this is not actual ensemble accuracy or proof that a particular error is common-cause. 171 item-condition cells where transformation was not applied were excluded uniformly; all remaining prompt hashes matched across models.

Each of nine held-out benchmarks is evaluated on six non-baseline, non-repeat conditions. Pairs chosen using the other eight benchmarks:
- Select top two individually accurate baseline models: 16.03% macro joint failure.
- Select pair minimizing clean-baseline joint failure: 13.74%.
- Select pair minimizing mean stress joint failure: 13.74%.
- Select pair minimizing maximum training stress-condition risk: 13.74%.
- Average across all cross-provider pairs: 17.11% (descriptive baseline, not a tuned selector).

All three joint-loss methods selected the same two models in all folds. Holding out both a benchmark and a stress condition produced the same ranking. Thus a more elaborate stress-aware selector offered no improvement over the simple joint-error baseline in this sample. The comparison is not cost-matched (two invocations per pair, no token or monetary comparison).

Among items where both models were individually correct on the baseline, across all benchmark/model-pair/condition cells, observed joint regression under perturbation averaged 1.098% versus 0.556% predicted by multiplying the marginal regression rates; for repeated unmodified prompts, 0.307% versus 0.170%. The gap is evidence against unconditional independence in this dataset, not evidence of a common infrastructure cause; item difficulty and other dependence may explain it.

## Trial 02: Shared-vs-different prompt transformations
For each of the 15 pairs × 9 benchmarks, consider only items both models answered correctly at baseline and for which all six transformations were applied to both models. Compare the average across six matched transformations with the average across every ordered pair of distinct transformations. This balances transformation frequencies and holds the item fixed. Macro-averaged over 135 cells:
- Same transformation: 1.089% both become incorrect.
- Different transformations: 0.952% both become incorrect.
- Difference: 0.137 percentage points (12.6% relative reduction), positive at the benchmark-aggregated level in all nine benchmarks.
- Negative control using three repeats of the same unchanged prompt: 0.307% vs 0.324% (difference -0.017 pp).

This is a post-hoc exploratory contrast, not an independent randomized trial. The six modifications may differ in actual semantics; correctness labels may be wrong, and only recorded binary outcomes are available. It does not prove prompt diversification improves end-to-end agent safety or business ROI. Prior work on prompt diversity includes Wang et al. https://proceedings.mlr.press/v337/wang26f.html. No novel claim is made.

## Trial 03: Is the same-transformation effect merely global severity?
Applying a bilinear decomposition to the matched-vs-distinct transformation contrast, within each benchmark and model pair, gives the pooled condition-mean term and the centered item-specific covariance term. These add to the same-minus-different gap exactly in every cell.
- Total gap: 0.13685 percentage points.
- Pooled transformation severity component: 0.01788 pp.
- Residual centered item-dependent component: 0.11897 pp (positive in all nine benchmark macro means).
- Unchanged-repeat negative control has a negative residual of -0.01586 pp.

This additive decomposition is a standard algebraic operation and does not isolate causality. The residual can include shared prompt features, item-level difficulty patterns, common scoring artifacts, and correlated model response. The effect is small in absolute terms; no statistical significance or out-of-sample replication is claimed. It identifies a candidate experiment with independent verified-label tasks rather than a product claim.

## Trial 04: Is different input representation the strongest fixed two-call policy?
On the matched subset where all six transformations were applied for every model, leave-one-benchmark-out selects the model pair and input conditions using the other benchmarks only. Macro joint failure on held-out benchmarks:
- Best clean pair: 13.970%.
- Best common input condition, paired models: 13.394%.
- Best different input conditions: 13.607%.
- Unrestricted joint model/condition selector: 13.607%.

The unrestricted/different-input selectors do not beat the strongest common-condition comparator. Different perturbations may reduce a narrow co-regression rate, but this does not establish better overall outcomes or a successful new operational policy. The comparisons use two recorded calls, not cost-equivalent tokens or dollars. No test labels were used to select the policy; results remain exploratory.

## Trial 05: Does knowing the fault improve model-pair choice in an agentic RAG benchmark?
A separate exploratory analysis of the [LayerRAG-Bench](https://arxiv.org/abs/2607.27353) redacted historical-scoring archive uses 38,880 records across nine models, eight enterprise domains, 240 task variants, nine scenarios and two contract modes. Each scenario-contract combination includes 2,160 recorded outcomes.

- Missing tool output, permission denied, stale index and wrong-session state have zero scored success in both recorded contract modes. In contrast, schema drift has 0/2,160 strict versus 1,972/2,160 repair successes. This is a benchmark-specific effect of the contract repair, not evidence of recovery from real-world unauthorized or missing data.
- In a post-hoc subset of five scenarios with at least one repair success, we held out one domain at a time and selected model pairs on the remaining domains. Macro joint failure: clean-selected and static joint-error pairs both 16.00%; known-scenario joint-error pair and top-two accuracy pair both 16.167%. Giving the selector the scenario class did not improve on the simple static control.
- Known-scenario selection is an informational comparator; actual deployments might have to infer the fault class. Joint failure is the fraction of cases where neither of two recorded outcomes is a success, not observed ensemble accuracy. Cost and deployment performance are not established.

The benchmark uses synthetic policies: 240 tasks are variants of 80 specifications. The source warns that historical live prompts exposed a version-local answer field in document metadata, now removed in current code. The redacted archive cannot support detailed qualitative claims from raw answers. These limitations preclude interpreting this as an unbiased new measurement of model capabilities, production enforcement, or a discovery. The result reinforces the need for independently generated, verified-label tasks and stronger operational tests; model choice alone is not shown to repair absent evidence.

## Next research gate
See [candidate follow-up protocol](FOLLOW_UP_PROTOCOL.md) for a draft confirmatory design.

Use independent, verified-label tasks with diverse fault causes (shared data source, changing API, retrieval errors, prompt pipeline variants) and compare cost-matched independent vs shared failure domains, simple joint-failure selection, and task-conditioned portfolio selection. Preregister a primary metric and held-out conditions, collect paired outcomes, account for item difficulty and source-family clustering, and distinguish actual business-effect failures from scoring artifacts. Existing research: Kim et al. https://proceedings.mlr.press/v267/kim25e.html; Future Shock https://www.future-shock.ai/research/when-models-fail-together; audited co-failure data https://huggingface.co/datasets/josefchen/co-failure-67-models; Inferred Generative-Process Diversity https://arxiv.org/abs/2609.03422. If stronger baselines match, do not call the approach a discovery.

Market signal: Bank of England's December 2026 report names model monoculture and shared dependency risk https://www.bankofengland.co.uk/report/2026/artificial-intelligence-consortium-report-2026. A real paid market for Axiform is not established. No production changes or real effectful provider calls were made in the exploratory trials.
