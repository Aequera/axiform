# Axiform roadmap

**Updated December 28, 2026.** Research-first; experimental code and earlier product prototypes remain preserved.

| Stage | Exit criterion |
| --- | --- |
| 1. Evidence inventory | Keep the [public log](research/RESEARCH_LOG.md), pinned source references and experimental branches current. Distinguish secondary reanalysis, local tests and planned work. |
| 2. Native provider evidence | Identify a real, safely isolated action provider with authoritative source, receipt, authorization and finality evidence. Verify current contracts and actual outcomes; no production changes. |
| 3. Strong baseline | Compare native preconditions, transactional receipts, current-policy checks, recovery and available source-aware policy/constraint solvers at equal evidence and cost. |
| 4. Held-out experiment | Predeclare zero false approvals on tested held-out cases and at least 20% fewer unnecessary holds versus the strongest compatible baseline. Stop or pivot if there is no meaningful improvement. |
| 5. Integration and review | Only after a measured result, review threat model, independent reproduction, security boundaries, accessibility and code integration before exposing any functionality. |
| 6. Business validation | Verify real practitioner demand and pilot value before commercial or market claims. |

Evening checkpoint: actual local native tests demonstrated partial state after a failed apply and duplicate effects after ephemeral-ID retries. Existing early preconditions and stable logical effect receipts solved the tested cases. Restrict Stage 2 to cases where the endpoint lacks usable authoritative receipts or outcomes truly remain unresolved; do not repackage the matched baselines as a discovery. See [logs 018–025](research/RESEARCH_LOG.md).

December 28 checkpoint: Trials 026–031 tie native attribution, retention, termination and cancellation baselines. Candidate next gate is evidence-dependency freshness across authority changes after handoff. The public GitHub pilot and targeted cases established observable revision invalidation, but native revision pins and conditional GET already solve the measured single-provider case. Log031 observed real partial publications and previous-attempt attribution but native reconciliation matches. Logs 032–040 clarify witness completion, pooled benign review workloads, published aggregate coverage, constructed information value and unresolved design-to-evaluated denominator provenance without a new principle. Require a version-pinned inclusion/exclusion manifest before interpreting discrepancies as errors. Trial 037 matches existing reporting-source provenance after reproducing the native grouping and source-name definitions; do not confuse source names with independent observation. Trial 038 confirms accessible real rebuild metadata, but existing threshold verification matches the use case and neither signed completion nor installer receipt/deadline was established. Trial 039 establishes that recognized model artifact identity is not documentation publication identity; standard revision-pinned metadata detects every observed declaration change. Trial 040 shows exact source-identity deduplication for proof-checker configurations; count of distinct repositories is not proof of independence. Actual matched evidence completeness, source independence, cost and deadlines remain missing. Seek genuinely independent, trusted observations applicable to advanced-AI control; predeclare a test against standard partial identification and best conventional monitoring baselines. Establish an explicit cost model and data access before building. Evaluate full refresh, conditional queries, revision pins, dependency-aware refresh and native authoritative guards with zero additional unsafe permits and >=20% cost reduction on held-out fixtures. Stop when conventional baselines tie; do not claim that terminology or a review protocol is novel.

The prior desktop product roadmap remains documented below; no implementation or release is implied by this update.

| Order | Workstream | Milestone and exit criteria |
| --- | --- | --- |
| 1 | HQ | Inventory checkouts, remotes, and sessions. Resolve the GitHub destination ambiguity and confirm existing owners before new development assignments. |
| 2 | Security | Verify the current desktop foundation. Review lockfiles, pass frontend and Rust checks, and demonstrate native launch and local registration. |
| 3 | Control | Validate the existing Linux integration on an authorized runner. Record platform limits and obtain architecture review for authenticated IPC, trusted approval, and production isolation. |
| 4 | Research | Specify the first unauthorized-action evaluation with synthetic inputs, a baseline, denied-action and false-denial metrics, and reproducible results. |
| 5 | Website | Public HTTPS on `axiform.dev` is verified. Review remaining live copy against each workstream’s evidence and document the publishing path. |
| 6 | Security | Advance the five modules from the existing foundation, starting with Code Inspector after foundation verification. Use the [desktop milestone roadmap](docs/ROADMAP.md) for acceptance details. |
| 7 | HQ | Sequence public technical documentation, early testers, independent review, and release decisions against evidence and founder approval. |

Website hostname validation can proceed while desktop verification is blocked. Control integration into the desktop Control Center depends on agreed interfaces and verified enforcement. Research defines evaluation methods and can publish results through Website after review. Maintain task ownership in [TASKS.md](TASKS.md) and evidence in [STATUS.md](STATUS.md).

