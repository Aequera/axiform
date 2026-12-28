# Branch review and integration queue

**Inventory: December 28, 2026 (Pacific).** The canonical repository had 16 branches including main and the website branch, and no open or closed pull requests at the observation. Comparison base: [`76ce3ec6a943`](https://github.com/Aequera/axiform/commit/76ce3ec6a943485bc780cda0076594db33540c4d).

This inventory documents a snapshot, not a claim that all branches are compatible, tested or ready to merge. Ahead/behind counts are relative to the pinned base. The local checkout's changed coordination files are preserved; the six inspected standalone continuity-prototype source files match their blobs on the published prototype branch. No local paths, credentials, unpublished files, or unrelated projects are included here.

| Branch | Observed head | Ahead / behind | Integration assessment |
| --- | --- | ---: | --- |
| [`codex/continuity-demo`](https://github.com/Aequera/axiform/tree/codex/continuity-demo) | 0234b24f12e3 | 2 / 5 | Cumulative continuity prototype; review as a family. |
| [`codex/continuity-durable-state`](https://github.com/Aequera/axiform/tree/codex/continuity-durable-state) | be6ae930189e | 3 / 5 | Cumulative continuity prototype; review as a family. |
| [`codex/continuity-operator-ui`](https://github.com/Aequera/axiform/tree/codex/continuity-operator-ui) | cd749e661e0e | 5 / 5 | Cumulative continuity prototype; review as a family. |
| [`codex/continuity-stripe-groundwork`](https://github.com/Aequera/axiform/tree/codex/continuity-stripe-groundwork) | 65b1658e7cdc | 6 / 5 | Historical billing groundwork; keep isolated; no billing changes. |
| [`codex/continuity-workflow-review`](https://github.com/Aequera/axiform/tree/codex/continuity-workflow-review) | d3e75247b68b | 4 / 5 | Cumulative continuity prototype; review as a family. |
| [`continuity-prototype`](https://github.com/Aequera/axiform/tree/continuity-prototype) | 34314e9e1038 | 3 / 8 | Earlier standalone demo; six local source blobs match. |
| [`research/authority-handoff`](https://github.com/Aequera/axiform/tree/research/authority-handoff) | 7d42fa963003 | 26 / 5 | Related research family; compare ancestry and evidence before integrating. |
| [`research/continuity-action-interface`](https://github.com/Aequera/axiform/tree/research/continuity-action-interface) | 2ea754ebd75f | 12 / 5 | Experimental recovery family; review source and tests. |
| [`research/provider-fence-trial-20261222`](https://github.com/Aequera/axiform/tree/research/provider-fence-trial-20261222) | 2aee78f5845a | 41 / 5 | Related research family; compare ancestry and evidence before integrating. |
| [`research/receipt-consistency`](https://github.com/Aequera/axiform/tree/research/receipt-consistency) | 6eecf101d6a4 | 11 / 5 | Experimental recovery family; review source and tests. |
| [`research/recovery-decision-evidence`](https://github.com/Aequera/axiform/tree/research/recovery-decision-evidence) | d514391ac8b6 | 14 / 5 | Experimental recovery family; review source and tests. |
| [`research/recovery-durable-stop`](https://github.com/Aequera/axiform/tree/research/recovery-durable-stop) | 375bcd910ed1 | 31 / 5 | Related research family; compare ancestry and evidence before integrating. |
| [`research/recovery-epoch-trial-20261222`](https://github.com/Aequera/axiform/tree/research/recovery-epoch-trial-20261222) | d622ccbe7b69 | 29 / 5 | Related research family; compare ancestry and evidence before integrating. |
| [`research/systemic-ai-risk-trial01`](https://github.com/Aequera/axiform/tree/research/systemic-ai-risk-trial01) | a77bbb34c5c1 | 0 / 4 | Already contained in main; preserve history. |
| [`gh-pages`](https://github.com/Aequera/axiform/tree/gh-pages) | 4e2a6fbc5b04 | Separate website history | Do not merge into research main or deploy automatically. |

## Review order

1. **Evidence first:** preserve the committed research log and reproduce the relevant artifact using the documented baseline.
2. **Family-based review:** review the cumulative continuity branches and authority-handoff branches as related histories, not fourteen independent features. Determine the minimal tested change; a more recent branch is not necessarily a better one.
3. **Isolate integration:** create a dedicated branch from current main; port only reviewed files, independent tests and documentation. Check license/secret exposure and distinguish mock providers from actual effects.
4. **Pull request gate:** record the precise base/head, affected boundary, tests, risks, and unresolved blockers. Do not merge broad experimental history or deploy production code just because a PR can merge.
5. **Protect baseline:** no force pushes, branch deletion, unreviewed billing, licensing or deployment changes. When automated research updates are underway, refresh the base before merging and preserve all new research entries.

The review record is [STATUS.md](../STATUS.md); the PR template defines the required evidence. This list intentionally does not open ceremonial PRs for stale branches.
