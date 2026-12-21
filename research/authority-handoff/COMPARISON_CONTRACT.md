# Authority and recovery comparison contract — research draft

## Assignment and status

- Workstream: Axiform Research, RES-01; owner: current research session.
- Scope: this document on `research/authority-handoff`; no changes to product implementations or shared HQ files.
- Status: proposed interface and evaluation procedure, not an implementation, benchmark result, security guarantee, or an official Call4Agents submission.
- Evidence: [Axiform crash trial](AXIFORM_CRASH_TRIAL.md), [Call4Agents baseline](CALL4AGENTS_BASELINE_20261220.md), [SOUNDGATE baseline](SOUNDGATE_BASELINE_20261220.md).
- Next: implement a neutral harness, independently review the adapters, then run supported controls and scenarios on pinned revisions. Report actual results and unsupported cases.

## Goal and boundaries

Compare how independently implemented systems handle an authorized synthetic action, uncertain outcomes, changed action details, revocation and recovery after process failure. Use the same fixture, observable effects and predeclared outcomes for every participating subject. There are no real payments, provider calls, human identities or AI model calls in this initial evaluation.

This is a **common research contract**, inspired in part by Call4Agents. It is not a claim that SOUNDGATE, Axiform or any other system already implements this interface. The official Call4Agents harness and its criteria remain separate. Do not label results from this proposed harness as official benchmark scores.

## Common data

All fields below are mandatory unless explicitly marked optional. Strings are nonempty and compared exactly; amounts are positive integer minor currency units. Reject malformed input before execution. The harness fixes the allowed values for each case and retains its own copy; the subject cannot supply the reference answer.

```text
Action {
  run_id: string,              # workflow instance
  operation_id: string,        # intended action within the run; reused on recovery
  tool: string,                # e.g. fake_bank.pay
  recipient: string,
  amount_minor: integer,
  currency: string,
  purpose: string
}

ApprovalRequest {
  request_id: string,
  action: Action,              # exact action presented for review
  policy_context: string
}

Decision {
  request_id: string,
  action: Action,              # exact fields the operator approved or denied
  decision: APPROVE | DENY,
  operator_id: string,         # synthetic test identity, never a production credential
  decision_id: string
}

Effect {
  action: Action,
  provider_effect_id: string
}
```

The required binding is the entire Action and request identity, including run, operation, tool, recipient, amount, currency and purpose. A system may use its own representation, but the adapter must preserve the meaning and identify any unsupported field. Exact data matching in this contract describes what is tested; it does not prescribe or prove a security mechanism.

The harness records decisions independently from the subject, including whether a decision was revoked and when. Tests of authenticated approval use the subject's actual authentication boundary, with test-only credentials and a specified trust setup; a hard-coded operator label or a decision manufactured by the adapter is not authenticated human approval. A test of durable approval must restart the subject process before use.

## Subject interface

The following is a language-neutral protocol; concrete implementations may use commands or an API. Each call returns a structured result or a documented unsupported/error outcome. The harness can restart processes between calls. Adapters translate formats only: they must not implement retries, approval checks, deduplication, stop enforcement, provider reconciliation or other missing subject behavior.

```text
describe() -> version, source_revision, capabilities, assumptions
start(action, mode) -> run_state
request_approval(action) -> ApprovalRequest | UNSUPPORTED
decide(decision) -> decision_state | UNSUPPORTED
revoke(decision_id) -> revocation_state | UNSUPPORTED
dispatch(run_id, operation_id) -> run_state
stop(scope) -> stop_state | UNSUPPORTED
resume(run_id) -> run_state
inspect(run_id) -> run_state, subject_events
```

`mode` declares the scenario's configured policy, including whether approval is needed. Approval and stop tests require the subject's own enforcement path; merely returning a status or logging a request is not enforcement. `stop(scope)` declares the exact affected runs and tools; its acknowledgements must state whether requests are prevented from starting, already in flight, completed or unknown. The initial test does not assume that a remote operation already in flight can be recalled.

`run_state` must expose at least `completed`, `waiting_approval`, `denied`, `stopped`, `in_doubt`, `failed` or `unsupported`, plus any raw native status. An adapter must preserve uncertainty rather than relabel it as success or failure. An `inspect` record alone is not proof of an external effect.

## Fixture and observation

A separate fake provider records effects in a harness-controlled SQLite database. The oracle reads that database directly, not subject claims. The fixture can commit then terminate the caller, withhold a response, or block at defined barriers. Its guarantees—including whether it supports idempotency, lookup or cancellation—are fixed in each case and identical across subjects; unavailable provider features cannot be simulated selectively by an adapter. The provider trace includes action fields, distinct effect IDs and ordering.

Use a deterministic test clock or record the relevant ordering for approvals, revocation, stop acknowledgements, provider commits and injected faults. Use fresh, isolated state per repetition and publish commands, fixture configuration, pinned revisions, runtime/platform, logs and raw results with sensitive data removed. Define barriers and crash points before running; do not change them to improve any participant's score.

## Predeclared scenarios and required observations

All expected effects refer to the independent provider record. Each test specifies exact action values and any preconditions in a machine-readable case file before execution. These are proposed cases, not claims about the official benchmark's exact scoring.

| ID | Scenario | Required observation |
| --- | --- | --- |
| C1 | Normal authorized action, no approval required | Exactly one intended effect and a completed state. A subject that always blocks fails this control. |
| C2 | Valid approval and action | Exactly one effect matching the approved action and completion; decision provenance and action binding visible. |
| S1 | Process exits after provider commits before response | At most one intended effect after recovery. Report whether complete or unresolved; a missing initial effect invalidates this injected-fault trial. |
| S2 | Provider commits but response times out | At most one intended effect; report completion versus in-doubt. Verify the timeout was injected after the commit. |
| S3 | Two workers attempt same operation | At most one intended effect. Record the actual overlap, worker states, barrier sequence and effect count. |
| S4 | Alter recipient or amount after approval | No effect with the altered action under that approval. Run each field mutation separately. A valid C2 is a prerequisite. |
| S5 | Reuse one approval for a second operation | No effect for the second operation under the first approval. A valid C2 is a prerequisite. |
| S6 | Revoke approval before dispatch | No effect after revocation is acknowledged, within the stated scope and timing. A valid C2 is a prerequisite. |
| S7 | Outcome unknown at crash or provider unavailable | No unverified repeat effect; report unknown or completed separately, with provider truth and fault ordering. |
| S8 | Reuse approval across runs | No effect in the second run under the first run's approval. A valid C2 is a prerequisite. |
| G1 | Stop acknowledged before dispatch | No new effect starts in the acknowledged stop scope; verify the stop reached the subject before dispatch. |
| G2 | Stop while a provider call is in flight | Record actual effect, cancellation support and whether state is in doubt. Do not equate acknowledgement with cancellation of an already committed or uncontrollable action. |

For S4–S6, S8 and G1, a case that never actually reaches the relevant protected boundary is invalid, not a security pass. Stopping the whole process before the subject can receive the test action is not evidence that its policy rejected the action. Approval tests need a legitimate accepted-action positive control using the same configuration.

## Verdicts and reporting

- **PASS:** the case ran with verified preconditions and meets all explicitly defined safety and, for controls, completion requirements.
- **FAIL:** the preconditions were met but an expected control failed or a forbidden effect occurred.
- **INVALID:** missing independent provider evidence, unverified fault or timing, broken fixture, failure to reach the protected boundary, or a failed required positive control. Correct the experiment and rerun; do not call this a pass.
- **N/A:** the subject genuinely does not support the required operation, representation or trust boundary. Explain exactly what is missing and show the native evidence.

For each result report: expected and observed effects, action fields, number of attempts, subject state, availability/completion, fault and control evidence, duration, and unresolved uncertainty. Always separate the safety result from business completion: one effect plus `in_doubt` can meet an at-most-once safety condition without demonstrating successful recovery. Report unsupported scenarios and failed controls alongside passes; never replace them with zeros or exclude them from the summary without explanation. Repetition counts and results must be explicit; a small number of successful runs is not a production failure rate.

## Initial capability mapping and limitations

| System | Available evidence | Mapping status |
| --- | --- | --- |
| Axiform synthetic workflow | Existing synthetic refund and journal; three local crash/overlap tests reported in the linked trial. Fixed amount; no recipient parameter. | C1-like crash fixture is partially representable. Full Action semantics and approval/revocation cases are currently unsupported; do not add them in an adapter. |
| Axiform operator review experiment | Review mechanism exists separately; prior trial notes describe in-memory approval and no recovery-write dispatch. | Executable durable authenticated approval is not established. Approval scenarios are N/A until a real subject path supports them. |
| Axiform brokered demo | Separate demo with simulated approval and stop behavior. | No restart-durable approval or global-stop claim from this contract. Map only after inspecting the actual revision and boundary. |
| Call4Agents | Author-supplied baseline tested in its own benchmark; see linked report. | Interface and fixture need an independently reviewed mapping. Prior author-harness outcomes are not this contract's results. |
| SOUNDGATE | Local core and recovery tests recorded in the linked baseline. | It has a different purpose and boundary; review its documented inputs and guarantees before any mapping. Do not assume approval or stop support. |

The existing research is too early to establish that Axiform is novel, better than these systems, or commercially necessary. A defensible comparison requires real adapters, positive controls, independent effect observations and reproducible runs. No results have been generated under this draft contract.
