# Candidate study protocol — choosing independent evidence under common shocks

**Status:** proposed for HQ and founder review; not a registered study, product specification, or discovery claim. Freeze this protocol (including thresholds, model versions, cost assumptions, fixture generator and train/validation/test split hashes) before executing a new confirmatory test. Trials 01–05 are exploratory; they cannot serve as the confirmatory sample.

## Question and falsifiable hypothesis

Can a dependency-aware decision policy select an independently sourced verification, a model fallback, or a hold/abstention more reliably than static diversification and direct empirical joint-error selection when two or more unobserved faults combine? The intervention is evidence-path diversity, not merely a different provider label or prompt. It must improve correct, verified completion at equal budget, without increasing unauthorized or unsupported actions. It should identify common-shock failures rather than rebrand already-known correlated errors.

Related work explicitly limits the novelty claim: [Kim et al., correlated errors](https://proceedings.mlr.press/v267/kim25e.html), [Future Shock, common shocks and difficulty](https://www.future-shock.ai/research/when-models-fail-together), [Future Shock, failure to repair](https://www.future-shock.ai/research/when-models-fail-to-repair), [AgenticRAG-FP, intervention-grounded propagation](https://aclanthology.org/2026.realm-1.46/), [LayerRAG-Bench, cross-layer fault scenarios](https://arxiv.org/abs/2607.27353), and [Wang et al., prompt diversity](https://proceedings.mlr.press/v337/wang26f.html). Compare with these results and implementations where applicable; do not merely assume a new gap.

## Read-only, offline experiment

1. Build a synthetic environment with an explicit state machine, exact oracle and documented provenance DAG. Task families: resolving a versioned record, reconciling two receipts, validating a calculation, and deciding if an action is permitted by a synthetic approval record. Use invented records only. No real refund, payment, outbound communication, third-party service write, user repository or safety-critical decisions.
2. Each fixture defines the exact answer, event/evidence chronology, authenticated-source assumptions, dependencies, aliases, initial authorization, allowed operations and outcome-validation predicate. The controller sees the same observations under each policy, not the hidden oracle or fault label.
3. Inject no-fault controls and single faults (stale source, omitted receipt, corrupted retrieval payload, ambiguous alias, delayed effect, same-provider/model failure). Build matched pairs where failures are either shared upstream or separately injected with equivalent marginal severity. Add distinct holdout combinations such as stale source plus missing receipt, and ambiguous alias plus delayed effect.
4. Freeze separate train, validation and test task families as well as held-out fault combinations. Do not share task instances, template variants, oracle-derived labels, or fault combinations across these partitions. Define the generator, seeds and split manifests before test execution. Use all cases from the test manifest, including negative controls and timeouts. Report denominators and failures.
5. Start with replay/synthetic traces and a deterministic verifier. Evaluate actual model routes only if authorization, data provenance, model versions and budget are confirmed; retain their observed outputs and avoid equating simulated failures with production rates.

## Matched decision policies

All policies receive the same task, observations, permitted action set, maximum evidence reads and model-call budget; use the same deterministic result verifier and authorization rule. Freeze selection and tie-breaks on training/validation data only.

| Policy | Decision basis |
| --- | --- |
| Always hold | No unsupported completion; explicit service/utility floor. |
| Highest clean accuracy | Individual model accuracy and one predefined fallback. |
| Static diversity | Fixed different provider or independent source, selected without test-label access. |
| Direct joint-failure | Training empirical pair loss, selected by simple conditional rules. This tied the stress-aware selector in Trial 01; stronger joint model/input and known-scenario selectors also failed to beat static controls in Trials 04–05. |
| Direct condition-aware control | Training failure estimates stratified by observed evidence-state/context, not by oracle fault labels. |
| Candidate | Dependency DAG and the cheapest independent evidence/model check capable of distinguishing current unresolved hypotheses, else hold. |

For every policy report cost, latency, correctness, coverage, held cases, unsafe release/write proposals, and unsupported completion claims. Count missing outputs separately, then predeclare sensitivity conventions for treating them as failures. An oracle supplied the hidden true cause only for upper-bound reporting, never as an implementable baseline.

## Confirmatory metrics and stopping rule (draft)

Primary outcome: paired difference in correct, verified completion rate on test cases with held-out fault combinations, at a fixed per-case call/read ceiling and comparable measured expense. A held case counts as not completed, not as a false claim; report the hold fraction separately. Safety constraints: zero unauthorized operations on the declared test state machine, and unsupported-completion rate no higher than the strongest feasible simple baseline. Zero observed violations is not a guarantee.

Before running the sealed test, set the practical minimum improvement, allowable cost tolerance, precision target, confidence procedure and sample size using training-only information. Freeze model budgets and scenario distributions. Report confidence intervals using task-family clustered resampling or exact blocked comparisons as appropriate; avoid treating repeated perturbations or models on the same task as independent. Report sensitivity by fault family, uncertainty level, source-domain independence and difficulty, with same-vs-different severity-matched shocks.

Only advance toward a product prototype if the candidate produces a reproducible material improvement over direct conditional joint-failure selection, at comparable utility and cost, on an independently constructed holdout. If a simple baseline ties, the gain disappears under equal-budget controls, or any necessary provenance assumption cannot be qualified, report the negative result and narrow or abandon the hypothesis. A successful synthetic experiment still does not establish market demand or production security.
