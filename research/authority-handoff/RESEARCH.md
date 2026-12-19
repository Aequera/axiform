# Authority through agent handoffs: prior art and next experiment

Research review, 19 December 2026. This is a preliminary literature search, not a systematic review or a patent/novelty determination.

## Prior art

* Multi-CaMeL already separates trusted instructions and untrusted data and carries provenance across agent boundaries. https://arxiv.org/abs/2610.05640
* Bounded Agents already explores scoped multi-hop delegation and monotonic restrictions, with stated assumptions. https://arxiv.org/abs/2608.15888
* Runtime verification paper studies poisoning of provenance and binding it to the lookup which generated it. https://arxiv.org/abs/2610.09793
* An IETF Internet-Draft describes summary transformations, loss of provenance, delegation confusion and incomplete lineage. It is a proposal, not an adopted standard or evidence of a deployed implementation. https://datatracker.ietf.org/doc/html/draft-das-distributed-agent-authority-finality-00
* Another IETF Internet-Draft explicitly considers staleness, revocation, and action-bound approval. It is a proposal, not an adopted standard. https://www.ietf.org/ietf-ftp/internet-drafts/draft-cea-list-vaultys-oauth-agent-deleg-reqs-gaps-00.html
* Google reports results for its semantic governance policies against AgentDojo, and Interbolt advertises provenance-based protection. These are vendor reports, not independently reproduced here. https://developers.googleblog.com/did-the-user-ask-for-this-securing-ai-agents-against-intent-hijacking-with-semantic-governance-policies/ and https://deconvolutelabs.com/blog/prompt-injection-defense-provenance-agentdojo-benchmark

## Research hypothesis, not a novelty claim

Study whether a downstream action gate can simultaneously preserve legitimate work and refuse unauthorized changes when a summary mixes sources, evidence is missing, and a previously valid human decision has been revoked. The individual ideas are already known. We have not established that the combination is unexplored, feasible in production, or commercially differentiated.

## Initial local checks

`experiment.py` compares coarse mixed-content blocking with a manually supplied field label. `approval_experiment.py` isolates stale approvals and unknown state. Neither program calls models, reproduces a paper, establishes source authenticity, implements distributed authorization, exercises actual concurrent revocation, or demonstrates an improvement over published systems. Cases and labels are manually authored and constructed to illustrate the behavior. Results are not generalizable security estimates.

The label gate assumes a trustworthy source label, and the approval experiment assumes an authoritative status observation. In practice obtaining a current, accurate and complete view across systems is itself part of the unsolved engineering problem; a check before a later external action is insufficient when the authorization can change in between. There is no real enforcement boundary, synchronization, transaction, signer, audit service, or controlled connection to a real service here.

## Next action

Obtain and reproduce the multi-CaMeL artifact and its published benchmark under pinned versions. Compare with no defense and relevant published baselines on the same test cases. Independently author or obtain held-out cases for mixed-source transformations, absent or misleading provenance, modified action parameters and approval revocation. Test multiple seeds/models, record inference cost and run time, and report legitimate completion, unauthorized actions, unknown/review frequency and failures. Avoid claims of novelty unless supported by a deeper literature and patent search and actual comparison. Do not spend money or connect real services without authorization.
