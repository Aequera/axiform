# Trial 026 — Current state versus action attribution

December 28, 2026. Documentary audit of native provider semantics and a ten-history finite model. No actual cloud writes, provider requests, deployment or product evaluation.

[RFC 9110 §13.1.1](https://www.rfc-editor.org/rfc/rfc9110.html#section-13.1.1) permits a success response on an otherwise failed conditional mutation when the requested state transition appears already applied, including an equivalent operation by a different agent. This protects state-related intent in suitable workflows, not proof of who committed a change.

| Provider | Existing evidence | Limits of inferring absence |
|---|---|---|
| AWS S3 | [Metadata journal](https://docs.aws.amazon.com/AmazonS3/latest/userguide/metadata-tables-schema.html) can correlate request, requester and object version; conditional mutation controls protect expected state. | Journal is eventually consistent; some overwritten-object fields may be absent; [server access logs](https://docs.aws.amazon.com/AmazonS3/latest/userguide/ServerLogs.html) are best effort. |
| Google Cloud Storage | [Generation preconditions](https://docs.cloud.google.com/storage/docs/request-preconditions) protect expected version; [audit logging](https://docs.cloud.google.com/storage/docs/audit-logging) provides configurable event evidence. | Coverage and logging configuration must be verified; missing event is not an authenticated negative receipt. |
| Azure Blob Storage | [Change feed](https://learn.microsoft.com/en-us/azure/storage/blobs/storage-blob-change-feed) describes transaction records, sequencing and finalized-consumption watermarks; [event schema](https://learn.microsoft.com/en-us/azure/event-grid/event-schema-blob-storage) includes request correlations. | Retention, API scope, version-deletion exclusions, failover behavior and documented conditions limit claims. |

All cloud sources observed December 28, 2026; dynamic docs are not immutable test inputs. RFC 9110 June 2022 is the normative source pin. No cloud service was contacted beyond reading its public documentation.

## Finite model

Initial state X; agent A attempts a single conditional write of Y, and if successful it occurs first. Agent B can write Y or Z, with at most two committed mutations overall. No A retry. Ten enumerated histories. Ground truth is occurrence of A:Y. A current-value equality claim is not A's occurrence.

Run `python3 trial026.py` to reproduce. Observations are grouped and held when they contain both labels. Chronological version history has values only, no request/actor identity; complete log includes identity; fixed omission sensitivity removes A entries. The omission shows a narrow ambiguity, not an assumed provider failure rate.

| Observation | Groups | Mixed groups | Held histories | Resolved |
|---|---:|---:|---:|---:|
| Current value | 3 | 2 | 9 | 1 |
| Value version history | 7 | 3 | 6 | 4 |
| Complete correlated log | 10 | 0 | 0 | 10 |
| A entries omitted | 7 | 3 | 6 | 4 |

The strongest baseline is already existing correctly correlated terminal proof and independently known coverage. Complete correlated evidence resolves these cases. The next question is how dependable coverage/finality can be verified for endpoints whose evidence is incomplete without falsely approving a retry. This model provides no novel algorithm, production incident, distribution or performance claim.
