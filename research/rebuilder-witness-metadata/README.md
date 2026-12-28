# Trial 038 — Public reproducible-build witness metadata

**December 28, 2026 · Read-only feasibility audit · Existing threshold baseline; no new method.**

## Research question

Can a publicly observable workflow jointly establish distinct independently trusted witnesses, the exact shared input and outcome, completion before a deadline, and a downstream irreversible effect? A reproducible build provides a concrete non-AI analogue: reconstructing an artifact is distinct from proving that an installer actually installed it, or that two listed rebuilders have independent operational control.

Predeclare five ordinary Debian trixie amd64 utilities (hello, bc, tree, sl, units), three listed rebuilder operators, exact package/release/architecture and unique version lookup. If a query is ambiguous, exclude it rather than guessing. Require matching version and declared input/output digest maps. Query only package, build, attestation and public-key metadata. No binary data, build logs, installation or other writes.

## Sources

- [Community roster](https://github.com/kpcyrd/rebuilderd-community), [rebuilderd API documentation](https://github.com/kpcyrd/rebuilderd/blob/main/contrib/docs/rebuilderd-v1.yml), [Debian rebuild service](https://reproduce.debian.net/).
- [Debian repro-threshold package](https://packages.debian.org/testing/admin/repro-threshold) already implements trusted-rebuilder threshold gating for apt. [Original in-toto paper (2019)](https://www.usenix.org/system/files/sec19-torres-arias.pdf) describes a quorum-based reproducible-build use case.
- Two responding metadata services: [Debian amd64](https://reproduce.debian.net/amd64/api/v1/) and [Visar](https://reproduce.algiz.nu/api/v1/). The initial probe to a third listed service returned HTTP 404; it was not pursued. This is not evidence of its overall availability or behavior.

## Observed metadata

| Measure | Count |
| --- | ---: |
| Exact package queries to two responding services | 10 |
| Returned records | 11 |
| Unambiguous package/build/attestation records retained | 9 |
| Matched exact-version cross-service pairs | 4 |
| Pairs with both reported statuses GOOD | 4 |
| Pairs with identical declared input and output digest maps | 4 |
| Pairs with disjoint recorded signer identifiers | 4 |
| Pairs with distinct reported build completion timestamps | 4 |
| Retained records with completion timestamp | 9 |
| Retained records with start timestamp | 4 |

The query for units on one service returned two rows and was excluded from matched comparisons. The four paired records agree on declared .buildinfo and .deb SHA-256 and SHA-512 maps. Every retained attestation has an empty or null environment field and lacks an explicit signed completion timestamp. All build completion timestamps are reported API metadata, not a signed proof of execution timing.

**Independent integrity check:** a separate observer re-fetched all 30 distinct metadata URLs; all 30 SHA-256 hashes and byte lengths matched exactly, after a single bounded continuation for one transient HTTP 503. The independent process was interrupted by that HTTP error before pair computation, so the digest-map comparisons were not independently recomputed. They are primary observed comparisons, backed by matching raw-response hashes. No claim of independent cryptographic signature verification, operator key anchoring, separate operational control or complete dependency execution.

## Decision

Existing threshold verification already covers artifact confirmation with configured trust anchors. The inspected endpoints do not establish authenticated reviewer delivery, independent evidence acquisition, installation receipt, or a pre-existing approval deadline. Distinct recorded signers and reported times are evidence about reporting metadata, not proof of physical independent execution or an actual sink-side effect. Four matched packages are a feasibility cohort, not a population estimate. No novel method, AI safety efficacy, secure deployment, or claim about all provider endpoints is established.

## Reproduce

The frozen response-hash manifest records URL, length and SHA-256 only. No third-party raw metadata or binaries are redistributed; API data licensing was not established. Live responses may change; the script fails on a different hash. If appropriate, run once, with Python 3:

```sh
python3 -B replay.py --live
```

The replay checks the 30 already observed metadata URLs, then compares aggregate fields. Root syntax and synthetic control tests (including deliberately different digest and overlapping recorded signer) passed offline; a live end-to-end run of this consolidated replay was not performed to avoid repeated requests after the independent integrity check. The primary observed and independent integrity results are distinguished in results.json.
