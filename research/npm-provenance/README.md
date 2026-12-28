# Attempt-bound npm build provenance — trial 021

Read-only metadata study, observed December 27, 2026. Eight fixed package names, latest registry versions at collection. Four exposed build and publication attestations. This is a purposive sample, not an ecosystem prevalence estimate.

| Package and version | Run / attempt |
| --- | --- |
| sigstore 5.0.3 | sigstore/sigstore-js 48388460077 / 2 |
| @sigstore/bundle 5.0.1 | sigstore/sigstore-js 41940125974 / 1 |
| vite 8.4.6 | vitejs/vite 51514867098 / 1 |
| rollup 5.2.1 | rollup/rollup 51136023068 / 1 |

The other four latest versions did not expose an attestation URL in their retrieved metadata: @npmcli/arborist 10.0.5, eslint 10.17.0, prettier 3.10.3, typescript 7.1.2. No safety or quality inference.

For four build statements, independent parsing verified the DSSE signature with the supplied leaf public key; the signature alone is not a trust validation. The installed **sigstore 4.1.1 native library**, configured with its standard TUF trust material, then verified all four original build bundles and rejected all four copies with a modified attempt number in the signed predicate. The certificate's Run Invocation URI, source repository, source digest and predicate dependencies matched the exact public GitHub run attempt. The statement's subject SHA-512 matched the registry metadata, not independently downloaded package bytes. The four publication-only predicates lacked invocation identity. One actual rerun, sigstore 5.0.3, had a failed prior attempt with the identical commit and a successful attested attempt 2. A run ID/commit alone cannot distinguish them.

We did **not** download distribution archives, execute packages, independently reproduce a build or verify that today's installed bytes match a claim. We did not validate publication-only signatures. Native envelope verification authenticates the signer and signed claim under its default trust policy; exact intended repository, attempt, subject and artifact-byte validation are distinct requirements. No newly proposed algorithm beats existing attestation plus an exact attempt join.

## Reproduce

- `collect.py` performs the original discovery against *latest* package version metadata; the current versions/timestamps may change.
- `collected.json` is the normalized discovery result from the frozen cohort, including version-specific URLs and response hashes.
- Run `python3 fetch-bundles.py ./verification-material` to retrieve hash-matched **public provenance JSON only**.
- With an existing trusted version of the Sigstore JavaScript library (tested 4.1.1), run `node verify-native.js ./verification-material`. If your existing library is not on Node's module path, pass its local module path using `SIGSTORE_MODULE`. It performs TUF trusted-root retrieval and the original/tampered bundle check. No changes made to original bundles. The optional network retrieval may fail or source metadata may have changed; report unknown rather than treating failure as danger.
- `native-results.json` records the actual run. `github-attempts.json` freezes normalized GitHub run data from read-only REST calls, including the earlier failure. `python3 compare.py ./verification-material` recomputes cross-checks against these frozen observations, using Python cryptography. `comparison.json` records the actual output.

No raw certificate bundles or package bytes are committed. Existing standards and implementations: [npm provenance](https://docs.npmjs.com/generating-provenance-statements/), [npm provenance technical notes](https://github.com/npm/provenance), [npm RFC 0049](https://github.com/npm/rfcs/blob/main/implemented/0049-link-packages-to-source-and-build.md), [Fulcio OID mappings](https://github.com/sigstore/fulcio/blob/main/docs/oid-info.md), [GitHub run/attempt variables](https://docs.github.com/en/actions/reference/workflows-and-actions/variables), [Sigstore verification architecture](https://docs.sigstore.dev/about/security/).

This research is descriptive, not a product recommendation, security assessment or new theorem.
