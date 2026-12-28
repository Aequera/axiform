# Trial 027 — Absence, coverage and finality

**Date:** 28 December 2026. Controlled local SQLite experiment; no external actions.

## Question

If a correlated audit record is missing after a lost acknowledgement, does a sequence high-water mark plus a closed writer fence establish that the original action did not commit and cannot still commit? Compare global and resource-scoped deletion accounting against a native SQL query with exactly the same evidence. Require zero incorrect approvals and at least 20% fewer holds than the strongest native comparison to merit further study.

## Method

Run `python3 trial027.py`. Python standard library, SQLite 3.55.0 for recorded results. Each of 24 factorial states is run twice and asserted identical: original action commits or is absent; write fence open or closed; audit deletion none, unrelated resource U only, or all; legitimate AUTOINCREMENT sequence gap absent or present. Writes and audit insertion share a transaction. A writes resource T, B later overwrites T with Z; B also writes U. A trigger records deletion high-water marks at global and resource scope atomically. The audit event tag denotes a particular original action, not a durable idempotency key: rows can be pruned. When A was absent at observation it actually attempts a later UPDATE; its rowcount determines whether the fence prevents it. Truth is no original commit and no later commit. Reads use a single SQLite transaction; this is a sequential, controlled fixture rather than a concurrent or remote service test.

| Rule | Correct safe absence | False safe absence | Unnecessary holds |
| --- | ---: | ---: | ---: |
| Missing record only | 6 | 10 | 0 |
| High-water + closed fence | 6 | 2 | 0 |
| Contiguous sequence + closed fence | 1 | 0 | 5 |
| Global deletion boundary + closed fence | 2 | 0 | 4 |
| Resource-scoped deletion boundary + closed fence | 6 | 0 | 0 |
| Native SQL, same scoped evidence | 6 | 0 | 0 |

Six of 24 cases truly have safe absence. Scoped accounting removes four holds compared with global accounting, but is exactly matched by the ordinary native query. **No novel method or improvement over the strongest baseline.** The value is isolating two independent prerequisites for an absence decision: scope-complete evidence and exclusion of late commits.

## Prior art and limits

- [SQLite AUTOINCREMENT](https://www.sqlite.org/autoinc.html): sequences need not be gap-free.
- [SQLite Isolation](https://sqlite.org/isolation.html): local transactional isolation.
- [Apache Kafka design](https://kafka.apache.org/design/): log compaction preserves offsets while removing records.
- [Azure Blob change feed](https://learn.microsoft.com/en-us/azure/storage/blobs/storage-blob-change-feed): provider-specific retention and change recording limitations.

This test assumes a trusted database, trustworthy transactionally maintained deletion accounting, correct request-to-scope mapping and a writer fence enforced at the state. It does not establish that any external API meets these assumptions, nor is the native query an independent implementation of a new method. No concurrency, malicious log omissions, production safety, or real-world incident rates were tested. Next: find an actual supported provider whose documented evidence permits a different, falsifiable comparison, not a weaker synthetic baseline.
