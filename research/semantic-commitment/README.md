# Trial 018 — Semantic commitment for partially known arguments

December 27, 2026. Frozen source review, not native apply. Five OpenTofu equivalence-test plan outputs at [immutable source revision](https://github.com/opentofu/opentofu/tree/4a6a490e3ab964a68823cbfe683bc022bf2fbaeb/testing/equivalence-tests/outputs), MPL-2.0. Fetch the exact files below, compare Git blob SHA-1, then parse JSON. No third-party fixture contents are redistributed.

| File relative to OpenTofu root | Git blob SHA-1 |
|---|---|
| testing/equivalence-tests/outputs/data_read/plan.json | 1f83ee36bfce15bf5982cc18ff9f058498ad5707 |
| testing/equivalence-tests/outputs/moved_with_drift/plan.json | 8648debfbd8895df62bd580d1c164738522e49d9 |
| testing/equivalence-tests/outputs/local_provider_basic/plan.json | 9bfdfce91717dc6e30221aba2dcda904326b79e5 |
| testing/equivalence-tests/outputs/local_provider_update/plan.json | 25e9d2b338bacdcf44f3cbd7ebbc4de3a110dd8d |
| testing/equivalence-tests/outputs/drift_relevant_attributes/plan.json | b07148b493a9040f5914f3089f1df2cfd2cd3395 |
| testing/equivalence-tests/tests/data_read/main.tf | 67c3f11a658a84e0b7988daf8caf8883e279c529 |
| testing/equivalence-tests/tests/data_read/create/main.tf | 5cb4ba343e5ce730731836a80d48d1dcedec372c |
| internal/command/jsonconfig/expression.go | 70c29e18d8d9fc504e7bda41015d9d625a9377df |

Additional sources: [random integer provider v3.4.3 contract](https://github.com/hashicorp/terraform-provider-random/blob/v3.4.3/docs/resources/integer.md), blob 80ff15d988accb6ceb9e78a36d41892e6bb0c4cb; [local-file provider v2.2.3 source](https://github.com/hashicorp/terraform-provider-local/blob/v2.2.3/internal/provider/resource_local_file.go), blob 4f69a71a0a2f368ad2949ee6eb58c0066ced67c7. See [JSON expression projection](https://opentofu.org/docs/internals/json-format/#expression-representation).

Reproduce: recursively map configuration.root_module resources by address, prefix child module addresses, count exactly true top-level after_unknown masks (not nested leaves) and compare reference-bearing expressions for exact matching config entries. Nine source-shape checks verify root contents binding, root read ID, child output ID, integer bounds, local path, JSON ID field, JSON constant field, JSON encoding, content binding. These guards on pinned source are not a general HCL parser. Results: 5 fixtures, 10 resource changes, 9 top-level unknown masks, 3 reference-bound unresolved inputs in data_read. Known source+provider semantics proves three specific argument properties: the seven-digit ID, the relative file-name pattern containing that ID, and encoded content with the same ID and a fixed literal. Reference-only projection cannot establish the entire three properties. The equally informed elementary symbolic baseline proves all three, too. Filesystem containment and actual write not established; no runtime provider calls or security guarantees.
