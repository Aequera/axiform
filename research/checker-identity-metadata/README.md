# Trial 040 — Checker configuration count versus declared repository identity

**December 28, 2026 · Version-pinned metadata audit · Standard deduplication matches.**

## Question

If a formal proof is assessed by several listed checker configurations, do the number of configurations and number of explicitly distinct source identities necessarily coincide? Count declared repository and revision identifiers in one benign mathematical-library result summary. This is a metadata question, not an audit of checker correctness or an estimate of independent implementations.

Fix the [December 2026 Kernel Arena Mathlib result summary](https://arena.lean-lang.org/round/2026-12/test/mathlib/) generated December 19 at 08:16:49 UTC, Arena revision `1f5c82b5622d84acd6248c59d40edd1db881ae32`, workflow 50462745411, stated Lean 4.36.0 and lean4export 3.1.0. The [test declaration](https://github.com/leanprover/lean-kernel-arena/blob/1f5c82b5622d84acd6248c59d40edd1db881ae32/tests/mathlib.yaml) pins the Mathlib revision, but the test payload and actual export bytes were not acquired or verified. Use only the 50 listed checker configuration declaration files at the same pinned Arena commit. Normalize explicit GitHub repository URL case, trailing slash and optional .git suffix, and compare exact 40-character revision identifiers. Do not infer implementation ancestry or independence by similar names.

## Results

| Scope | Configuration rows | Explicit repository and revision | Distinct normalized repository IDs | Distinct repository–revision pairs |
| --- | ---: | ---: | ---: | ---: |
| All rows | 50 | 48 | 44 | 44 |
| Reported accepted rows | 34 | 32 | 30 | 30 |

Four exact repository–revision identities appeared twice in the full set; two exact identities appeared twice within the accepted subset. Two rows without an explicit repository URL and revision in their declarations refer to official Lean stable/nightly channels, with a common named source repository [stable](https://github.com/leanprover/lean-kernel-arena/blob/1f5c82b5622d84acd6248c59d40edd1db881ae32/checkers/official.yaml) and [nightly](https://github.com/leanprover/lean-kernel-arena/blob/1f5c82b5622d84acd6248c59d40edd1db881ae32/checkers/official-nightly.yaml). If these are included as one additional named repository group, the counts are 45 groups across all 50 rows and 31 across the 34 accepted rows. This is a count of declared source identities, not a count of independent implementations, release versions, maintainers, trust domains or actual executions. The acceptance totals are the publisher's displayed aggregate outcomes; no individual outcome or failure details are reported.

### Reproducibility boundaries

Primary read-only audit verified all 50 pinned checker declaration Git blob identifiers and calculated the aggregate counts. Independent re-fetch verified the exact Mathlib summary (34,362 bytes, SHA-256 `02de03b7eddfa4bb2270c5ef6f6974c601e7e016c18d69c3f816206ef99f81e2`) and all 50 row identifiers, but an HTTP 503 stopped the second declaration fetch after two matching blobs. We did not retry. Root independently re-aggregated the retained primary normalized projection in JavaScript and Python, confirming its exact SHA-256 and all counts. This is an independently reproduced calculation on primary captured metadata, not a complete independently re-fetched 50-declaration snapshot. The private row-level projection is not redistributed, avoiding per-row result disclosure.

## Baseline and limits

[Lean's official proof validation guidance](https://lean-lang.org/doc/reference/latest/ValidatingProofs/) describes comparison against trusted statements and external checking. [Published MIT verification work](https://math.mit.edu/~drew/alpoge-anon-claude/index.html) documents multiple checkers and whole-closure replays for mathematical proofs. Source identities alone cannot establish distinct code lineage, trust independence or actual independent checking. Ordinary equality and deduplication of the exact declared repo/revision metadata already explain the configuration-versus-identity count difference.

**Decision:** no novel algorithm, verified vulnerability, proof error, independent checker count or safety guarantee is established. This is a bounded, harmless metadata example showing why the counting unit matters.

## Optional replay

Run once with Python 3 when the source service is available:

```sh
python3 -B replay.py
```

This fetches only the exact benign summary and 50 pinned declaration metadata files, verifies their Git blob hashes, does not execute any declared commands, stops on errors, and prints aggregate counts only. The public copy is syntax-checked with sequential requests; it was not re-run live after the incomplete independent fetch.
