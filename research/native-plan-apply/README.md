# Apply-time versus early native validation — trial 024

December 27, 2026. Official OpenTofu 1.13.13, verified Linux x86_64 release. The test uses only disposable directories and local state, no accounts, remote services, user files, or production effects.

## Verified tool availability and first attempt

- Official release: https://github.com/opentofu/opentofu/releases/tag/v1.13.13
- Linux AMD64 tar archive SHA-256: a3abfbe70027d0fe860b3c47d8fb4cdc7c306a74cc7ffaf1761cd7a99234088f.
- Official installer specifies GPG public-key fingerprint E3E6E43D84CB852EADB0051D0C0AF313E5FD9F80; key obtained from the official distribution repository, blob a1349f891673b0e1013c30d794ce9618dd4c817a. GPG verified signed SHA256SUMS under that exact fingerprint and the archive matched both the release metadata and signed checksum. The local GPG web-of-trust was undefined; trust comes from the pinned vendor key. The extracted executable SHA-256 is 478f3b7e50593e192f800dfea45c2564de494a5cd1e6b70884a48c7b2799b703, and its version output reported 1.13.13.
- Native registry init succeeded for pinned hashicorp/random 3.4.3 and hashicorp/local 2.2.3 with strict GPG validation and expiration flags set; both reported signed key ID 0C0AF313E5FD9F80; lock file preserved as dependency-lock.hcl.

The proposed actual random/local-file experiment (main.tf and trial024.py) was **blocked before any plan or apply** in twelve attempts. Provider processes could not initialize their required Unix socket (operation not permitted). The debug diagnosis is from the tool's provider startup, not an assertion that the provider is defective. No bypass or weaker signing setting was used. provider-blocked-results.json documents the 12 blocked attempts. No local_file resource was applied or symlink effect observed.

## Built-in local-state experiment actually executed

The fallback uses only OpenTofu's built-in terraform_data resource, no external plugin. A known source input becomes an unknown source output in the native plan. A second resource contains a relative filename string and JSON text; **these are state values, not actual file creation**. Three scenarios, four repetitions each: safe input; wrong directory; invalid ID.

| Strategy | Valid (4) | Wrong directory + invalid ID (8) |
| --- | --- | --- |
| Downstream precondition, dependent on unknown source output | All plans accepted; all four applies succeeded | All eight plans accepted, check declared unknown; all eight applies rejected the downstream resource, but source state remained |
| Equivalent early source precondition using already-known variables, downstream check retained | All four plans and applies succeeded | All eight plans rejected, with no state file after failed plan |

This establishes actual native deferred checking and non-atomic partial local-state creation for the selected workload; not a provider rollback bug. With a known deterministic upstream input, correctly placing the ordinary native precondition prevented every invalid partial effect without losing any of the valid cases. Existing native early validation is the stronger baseline, matching the obvious source-level proof. No new Axiform method, security guarantee, actual remote effect, or production claim.

## Reproduce

Use a trusted locally verified OpenTofu 1.13.13 binary. `python3 builtin_trial.py /path/to/tofu builtin.tf` and `python3 builtin_trial.py /path/to/tofu builtin_early.tf` rerun the 12 cases per strategy. Two executions per strategy gave byte-identical normalized results in the tested environment. No plugin or package download is required by the built-in tests. The separate trial024.py requires an initialized, signed local/random provider template and was blocked in this runner; do not claim actual local-file effects from the built-in variant. Source inputs, outputs, plan check status and state presence are retained; no raw state files, executables, certificates, credentials, or provider packages are committed.

Primary documents: [OpenTofu standalone verification](https://opentofu.org/docs/intro/install/standalone/), [provider signing](https://opentofu.org/docs/v1.13/cli/plugins/signing/), [native checks and validations](https://opentofu.org/docs/language/checks/), [terraform_data](https://opentofu.org/docs/language/resources/tf-data/). No measured superiority over the strongest native baseline.
