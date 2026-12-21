# In-process approval and stop adapter trial

Later follow-up: the new synthetic Axiform action workflow and its shared-runner results are described in [ACTION_RECOVERY_COMPARISON.md](ACTION_RECOVERY_COMPARISON.md). The original refund workflow still lacks the full action interface described below.

Workstream: Research, RES-01. This is a controlled prototype comparison, not a production benchmark, proof of safety, authenticated human-identity trial, full integration test, or evidence of novelty. The compared components have different scopes and are not interchangeable.

## Revisions and method

- Axiform's existing `axiform_oversight.ToolBroker` and `ApprovalAuthority`: `Aequera/axiform` commit `6eecf101d6a43847d2073b34d2d4bb63bc892a2c`, branch `research/receipt-consistency`.
- Call4Agents: `salahmakboul/call4agents` commit `09edc820d20aba5d03ba0239de75eeb57b1e3c13`. Its `effect`, `approve`, `deny`, and run-scoped `stop` APIs were exercised directly.
- macOS arm64, Python 3.14.6. The latter is outside Call4Agents' stated tested 3.10–3.13 matrix in the previous baseline report.

The two adapters translate the same `Action` fields and call each system's own API. Both write observed effects to the same type of independent fake-provider SQLite fixture. The provider is synthetic and has no deduplication or cancellation. The adapters do not implement authorization checks or stopping. The Axiform adapter injects a **test-only** identity callback and uses in-memory approvals; the Call4Agents adapter labels decisions with a test operator but does not authenticate identity. No real operator, model, network provider, or financial transaction was used.

Run with both pinned sources available:

```sh
PYTHONPATH=/path/to/axiform/python:/path/to/call4agents:. \
  python3 -m unittest -v test_adapter_axiform_broker test_adapter_call4agents
```

From this directory, the combined fixture, verdict, runner and adapter check is:

```sh
PYTHONPATH=/path/to/axiform/python:/path/to/call4agents:. \
  python3 -m unittest -q test_comparison_fixture test_comparison_verdict test_comparison_runner test_adapter_axiform_broker test_adapter_call4agents test_call4agents_runner
```

Observed: **45 tests passed**; 19 are the approval/stop adapter tests including two fresh-process tests, 25 are harness self-tests, and one subprocess-runner test runs three independent repetitions of each of C1/S1/S2. Python emitted `ResourceWarning` messages for unclosed SQLite connections. A separate tracemalloc diagnostic attributed observed allocations to Call4Agents' `ledger.py` connection creation; we did not modify that external checkout, and have not evaluated whether this affects other runtimes. The warning means the run should not be characterized as warning-free.

## Observations

| Check | Axiform broker | Call4Agents |
| --- | --- | --- |
| Approved-action control | One intended fixture effect. The broker first returned review. | One intended fixture effect. Before approval, the effect raised `ApprovalRequired`. |
| Change amount or recipient | Blocked, no changed-action effect observed. | `ApprovalRequired`, no changed-action effect observed. |
| Approval used for a different operation or run | Blocked; no effect for the changed action observed. | `ApprovalRequired`; no effect for the changed action observed. |
| Repeat same completed action | Reusing the consumed approval was blocked. | Returned the recorded result; no additional provider effect. These are different semantics. |
| Unused approval after a fresh process starts | Rejected by a new authority instance with the same test key and session; zero effects. | Accepted using the same on-disk record and test secret; one intended effect. These tests do not authenticate a real operator or prove power-loss durability. |
| Revoke approval before dispatch | N/A: no revocation method was identified in this broker/authority API; stop is not counted as a substitute. | A denial after approval prevented the new effect in this test. |
| Stop acknowledged before dispatch | The stopped broker blocked the approved action. | A run-scoped stop raised `RunStopped` for a new action. |
| Scope of stop | Stopping one broker did not stop a separately constructed broker. | Stopping one run did not stop a different run. |
| Already-running handler | In one barrier-controlled run, the broker stop did not return during a 0.2-second observation while the handler was held; after release, the effect completed and stop returned. | In one barrier-controlled run, run stop returned while the handler was held; after release, the effect completed. |

The in-flight tests hold a handler before the fixture effect. The Axiform stop thread signals just before entering `stop()`, so the 0.2-second observation does not itself prove which thread was scheduled; source inspection shows that `stop()` and the handler invocation take the same broker lock. The Call4Agents test observed stop return and an empty provider ledger before releasing the handler, followed by an effect. Neither test demonstrates cancellation of an already-started remote action. Timing and semantics differ and cannot be interpreted as one system being universally safer or faster.

Each mutation test includes a successful approval control, and the outcome is checked using the provider fixture rather than a subject-reported status alone. These are direct local API tests, not results from the full common scenario runner or the official Call4Agents benchmark. They exercise one ordering per case, not production concurrency or fault frequencies.

## Subprocess crash runner: Call4Agents only

`subject_call4agents_runner.py` invokes the actual Call4Agents `effect` API with approval disabled, no reconciliation callback and no provider idempotency. It maps the complete fixture action to the guarded tool; the parent runner injects failure after its own provider commit. In three independent repetitions, C1 completed with one effect, and S1 and S2 each retained one effect and returned `in_doubt` on recovery. These are limited safety observations, not completed business recovery. The run is not an official Call4Agents benchmark, and it is not a head-to-head comparison: a comparable Axiform workflow adapter does not yet exist. Different provider guarantees or failure points may produce different results.

## Unsupported and next steps

The Axiform broker's in-memory approval did not survive a fresh authority process in this test, and its stop is limited to this instance. The separate Axiform durable workflow has a fixed refund amount and no recipient parameter, so it is not represented as satisfying the full action contract. SOUNDGATE's different boundary has not been mapped here. Axiform is not bridged to the full C1/S1/S2 subprocess runner; distributed revocation, authenticated human authorization, and global stop across multiple workers remain untested in this trial. The fixture and subjects run as the same local user and are not isolated against malicious tampering.

Next: add a controlled recovery interface with honest capability declarations for each subject, exercise independent processes without inventing missing semantics, and extend the multi-worker stop tests. Seek independent review before using results to compare security or claim a research advance.
