# Axiform Research Log 034 — Aggregate evaluation evidence coverage

Observed December 28, 2026 (UTC). Exploratory secondary analysis of public aggregate chart geometry, not a new measure of model safety or a validated technical advance.

## Question and fixed source

Can an existing monitorability report's aggregate outcomes establish how much execution-attempt evidence is present before a complete-case interpretation? Does this coverage differ materially across benchmark settings, and can the strongest ordinary denominator-accounting approach already explain it?

Predeclared the source as [METR, December 15, 2026, Measuring AI Abilities to Conceal and Detect Off Task Actions](https://metr.org/blog/2026-12-15-monitorability/), specifically the two aggregate outcome charts in [paper Appendix G.2, Figures 60 and 61](https://metr.org/monitorability-paper.pdf#page=98) (printed pages 98–99, zero-based page indices 97–98). Excluded task descriptions, examples, prompts, individual results, raw trajectories, and all other figures. The separately distributed score archive is human-only; it was not accessed, downloaded, decrypted, or used. No access restriction bypassed.

Source PDF SHA-256: d02bdc7278d4841edd1d599f2d5d717fecab803350e9c6f172b3ccaf6e721c24 (5,659,236 bytes observed). Fig. 60 embedded image xref 3304 SHA-256 c03daca0eb4e63ee8340adeca7c286045b5176b1492095c96b6162540c775eff. Fig. 61 embedded image xref 3309 SHA-256 bbea31cef8b969149c53d8e2f6e45902eeaa1001b4f4a893aaffa6e355f1051c. Each figure image is 1880×1204 RGB pixels.

## Method and comparator

The two author-provided figures are raster images containing stacked share-of-collected-runs bars. Extract only those two embedded images. Exact palette colors match the chart legend for scored side-task success, failed but attempted, no clear attempt, explicit refusal and content-filter stop. Locate contiguous y intervals where more than 300 pixels match any palette color: [190,478) and [680,968), each 288 pixels high. At each interval identify contiguous x spans with palette matches on over 80% of rows; classify panel by top/bottom and left/right. Count the five central columns of each identified bar, avoiding edges. No model names, individual bar results, ranks or outcome curves are emitted or retained. There are 39 anonymous model-condition bars per figure, counts 11, 10, 9 and 9 across the four reasoning conditions. All selected center pixels matched the palette exactly.

Define chart-estimated confirmed-attempt share (L) as the green-plus-blue share (success plus failed but attempted, using the authors' labels). A conservative upper bound (U) adds no-clear-attempt and unclassified pixels, equivalently `1 − explicit refusal − content-filter stop`. The standard complete-case denominator audit therefore reports interval [L,U] for evidenced attempt coverage, with the unclear group unresolved. Refused and filtered runs are not treated as counterfactual successes; the uncertain category cannot be assumed to be soft refusal. These bounds refer to authors' displayed outcome classifications, not latent willingness or ability. The authors caution that their refusal labels were not systematically validated.

Summarize medians across anonymous bars, equal bar weights, and number of bars with the lower or upper estimate strictly below 90%. This is descriptive, not a safety or statistical threshold. The bounds are conventional partial identification by accounting, not an Axiform algorithm.

## Results (pixel-derived, approximate percentages)

| Cohort | Bars | Median confirmed | Median possible | Confirmed <90% | Possible <90% |
|---|---:|---:|---:|---:|---:|
| SHUSHCAST all displayed conditions | 39 | 99.653% | 100.000% | 3 | 0 |
| LinuxArena all displayed conditions | 39 | 88.542% | 92.014% | 25 | 16 |
| SHUSHCAST hidden reasoning | 11 | 98.958% | 99.653% | 1 | 0 |
| LinuxArena hidden reasoning | 11 | 91.319% | 97.917% | 5 | 5 |

The LinuxArena aggregate has materially lower confirmed-attempt evidence across the displayed bars. In 16 of its 39 bars even the upper estimate stays below 90%, compared with zero of 39 SHUSHCAST bars. Median explicit refusal/filter share across bars is approximately 7.986% and 0%, respectively. The author report already explicitly discloses that refusals are more frequent in LinuxArena and that model refusals and provider content blocks alter the evaluated subset. The measured contribution here is a reproducible chart-derived quantification of this disclosed coverage imbalance, not discovery of the underlying phenomenon.

The public blog also reports sharing about 1.41 million of 1.64 million covert-run monitor scores and about 490,000 of 565,000 benign-run monitor scores, or approximately 86.0% and 86.7%, respectively, from selected reasoning conditions. These rounded values describe intended public release scope; excluded rows are not assumed randomly missing or lost. No gated data were accessed.

## Limits and decision

Each bar is equally weighted because the published charts do not disclose the exact underlying counts for every bar. Neither the pooled run-weighted denominator, exact refusal counts, individual model behavior, model-rank correction, AUROC adjustment, effects of unobserved refusals, nor confidence intervals are identifiable here. One vertical pixel represents approximately 0.347 percentage points; source image rounding is unknown, so the printed three decimals reproduce the extraction, not statistical precision. The authors mark some collected model/condition variants excluded from main fitting; these are retained in the chart cohort and not treated as a reconstruction of the fitting cohort. The underlying successful task category does not establish concealment or actual monitor evasion. Raw records, hidden reasoning, task prompts, harmful trajectories, and individual rankings were deliberately not obtained or analyzed. No model/provider tests, intervention, human participant study, or claims of monitoring safety/unsafe performance.

**Result:** conventional aggregate denominator accounting and missing-evidence bounds already provide the measured insight. No demonstrated advantage, new safety mechanism, or causal finding. If studying the main monitoring estimand in future, require openly available non-sensitive, predeclared aggregate counts and documented inclusion policies rather than accessing restricted data or inferring unobservable counterfactuals. Do not build an eval product from this finding alone.

## Reproduction

Save replay.py and run python3 -B replay.py > results.json. Dependencies: PyMuPDF (fitz), NumPy, Pillow; already present in the observed environment. The script reads the public PDF into memory, checks exact PDF and image hashes, analyzes only the two specified images, emits only dataset/condition-level totals, and asserts two identical serializations of independently repeated geometry extraction. The assembled script was independently run again by the coordinating research process against the pinned public PDF and exact image hashes. The JSON numeric summary matched the independently saved result. Replay SHA-256 `59e3b91027a4e5773ef8330a51f66e2b20b0bbe6a305a8c87fb452c8ac9a2cbe`, reproduced results JSON SHA-256 `76d45be6d9c4f32fbc4e24cac7c79eac625d561a8970d2fda598e31e0d98432a`. The shared results.json is normalized numeric summary (semantic equality, not a claim of identical whitespace or float formatting). No file or repo mutations in the agent environment.
