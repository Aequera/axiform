# Restart and authority: prior-art review and local checks

Research workstream; current HQ session; December 20, 2026. The previous computer was unavailable after disconnection. This report uses GitHub commit `6eecf101d6a43847d2073b34d2d4bb63bc892a2c` from `research/receipt-consistency`, retrieved into a separate temporary source copy through the GitHub connector. It does not represent unpushed changes on the unavailable computer.

## Directly overlapping prior work

* Marla and Bhatnagar, [Permission to Retry](https://arxiv.org/abs/2610.31916), study authorization, durable recovery and unknown external outcomes. They report 336 controlled histories on LangGraph and Temporal with simulated provider contracts. Their authors' reported results are not independently replicated here.
* Zhu and Wang, [Authorization Revocation for Long-Running AI Agents](https://arxiv.org/abs/2609.21284), study delegated and queued work, restart, stale processes, and scoped revocation. They propose cuts, fences and evidence composition and report a provider-free 17-case suite. Their guarantees depend on stated assumptions, including covered paths and sound evidence; the paper explicitly discusses opaque endpoints. Their results are not independently replicated here.
* [An IETF Internet-Draft on enterprise agent final-action finality](https://datatracker.ietf.org/doc/draft-das-enterprise-agent-final-action-finality/) proposes sink-side checks, restart generations and unknown-outcome handling. An Internet-Draft is a proposal, not necessarily a standard or a deployed product.
* [Multi-CaMeL](https://arxiv.org/abs/2610.05640) already studies preserving provenance between agents; its authors identify restrictions around topology and scope substitution.

These sources mean durable stopping, stale authority, unknown outcomes, scoped revocation, and provider evidence are already being actively investigated. We cannot claim novelty or no competition.

## Local check

On a fresh Linux execution environment using Python 3, the two checks in `restart_trial_20261220.py` passed against the pinned source copy. A fresh ContinuityDemo creates a different ephemeral audit key; reopening a nonempty existing audit raised `AuditIntegrityError`. This does not restore the former stop. A separate instance with a different audit and a shared synthetic in-memory payment object did not inherit the first instance's stop and could make a simulated effect. The two instances ran in one process; this is not a cross-process distributed test or an actual remote service.

No model, real payments, external API, paid service or credentials were used. Results confirm a limitation in Axiform's prototype; they do not show a new finding about the papers or another product.

## Candidate research question: practical evidence at opaque boundaries

The paper by Zhu and Wang already recognizes that an opaque endpoint with neither adequate inventory nor an enforceable fence cannot support a sound, complete claim that all relevant effects have stopped. Potential applied research: for a *specific* existing workflow and provider, determine what evidence its public interface actually offers, which stop claims can be justified, what remains unknown and how much authorized work an implementation must pause.

This is a hypothesis about an engineering evaluation opportunity, not an established literature gap or novel invention. Provider behavior must be checked against actual documentation and, where authorized, sandbox experiments. A false claim of universal stopping would be unsafe. Do not describe an absence of evidence as proof that no work remains.

## Next research gate

1. Obtain the authors' executable artifacts if available and reproduce a small, pinned subset before comparing.
2. Select one controlled workflow and explicitly record its modeled effect boundaries, provider assumptions, failure states and ground truth. Do not use actual customer accounts.
3. Test a baseline and any proposed method against the same cases: delayed commit, unavailable lookup, ambiguous cancellation, stale or replayed execution, and independently authorized work. Track incorrect safe declarations, unnecessary blocked work, indeterminate outcomes, timing and costs.
4. Have the design independently reviewed and check prior art and existing products before claiming novelty or customer demand.

Current results do not show a quantum-computer-scale breakthrough or a validated business. They establish what needs to be measured next.
