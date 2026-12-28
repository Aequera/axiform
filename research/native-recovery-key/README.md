# Trial 025 — Recovery identity versus resource identity

2026-12-27. Predeclared comparisons: no receipt, receipt keyed by the native ephemeral resource ID, receipt keyed by a stable logical operation ID with unchanged payload, and the same stable ID with changed payload. Expect duplicates for the first two and no duplicate for the last two; require the changed payload to be rejected. All test writes are to disposable SQLite databases and OpenTofu local state. No external service or live customer system is involved.

## Reproduce

Use verified OpenTofu 1.13.13 Linux amd64. The binary SHA-256 is recorded in summary.json; the release archive's checksum was independently checked against the vendor's signed checksum in Trial 024. Python with SQLite is the only other dependency.

```sh
python3 trial025.py --tofu /path/to/tofu --output reproduced.json
cmp summary.json reproduced.json
```

Version fields may differ on other platforms. Each scenario is repeated five times using a new temporary directory each time. There are no third-party providers. The native creation provisioner calls the synthetic SQLite effect receiver. The first call records an effect and (where applicable) a receipt atomically, then exits 17 to represent an acknowledgement failure. Inspect actual native state and the effect database separately; create a fresh saved plan and apply it again. Receipt replay and payload conflict are decided inside an SQLite transaction.

## Observations

| Scenario | First apply | Retry | Effects after retry |
|---|---|---|---|
| Append only | Failed, tainted | Replacement succeeds | 2 in 5/5 |
| Native resource ID receipt | Failed, tainted | New ID, replacement succeeds | 2 in 5/5 |
| Stable logical ID, same payload | Failed, tainted | Replay, succeeds | 1 in 5/5 |
| Stable logical ID, changed payload | Failed, tainted | Conflict, fails | 1 in 5/5 |

All 20 first applies failed after an actual committed effect, and all 20 retry plans replaced the tainted native resource with a new native ID. Two complete executions (40 scenario instances, 80 apply invocations) produced byte-identical normalized summaries. The second run is a repeat, not an independent external sample.

The baseline is already established: durable logical request IDs, atomic effect-side receipts, and mismatch detection. See [OpenTofu provisioners](https://opentofu.org/docs/language/resources/provisioners/syntax/) and [AWS Builders' Library on safe retries](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/). This is a local integration counterexample to treating a failed or tainted orchestration state as evidence that an external effect did not occur. It does not establish a new idempotency algorithm, a production incident, a general distributed exactly-once guarantee, or superiority over a correctly implemented baseline. Where the endpoint lacks authoritative receipts or an independently queryable effect, this trial supplies no recovery guarantee.
