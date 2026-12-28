# Trial 028 — Local termination is not downstream cancellation

**Date:** December 28, 2026. Actual Linux 6.18.64 process and anonymous-pipe experiments. No real service, filesystem effect, network request or production system was touched.

## Question and comparison

Does waiting for a local worker to exit, or guaranteeing that the relevant local process is terminated, establish that no previously authorized downstream effect can still occur? Compare parent wait and process-group termination against the **strongest applicable native baseline**: direct PID-file-descriptor termination of each known process, and receiver-side cancellation of already accepted work. Criterion: zero late accepted effects and an actual improvement over that native baseline; the fixture is intentionally not a claim about real-world incidence.

## Study A — Owned descendant

The parent enters its own session, creates one descendant and exits. A private ready pipe supplies the descendant PID to the controlling subreaper. The descendant either stays in the original group or creates a separate session. It waits on a private release pipe before emitting one byte to an anonymous effect pipe. The controller waits for the parent, then applies one of four policies. Group termination is attempted only if the verified owned descendant remains in the group. Known-child pidfd is oracle-assisted, not a method for discovering unknown descendants. Receiver fencing here is a Boolean **acceptance decision**, not a prevention of pipe emission. Each cell has five runs.

| Descendant | Policy | Emitted | Accepted |
| --- | --- | ---: | ---: |
| Same group | Parent wait only | 5/5 | 5/5 |
| Same group | Group signal | 0/5 | 0/5 |
| Same group | Known pidfd | 0/5 | 0/5 |
| Same group | Receiver acceptance fence | 5/5 | 0/5 |
| Detached session | Parent wait only | 5/5 | 5/5 |
| Detached session | Group signal | 5/5 | 5/5 |
| Detached session | Known pidfd | 0/5 | 0/5 |
| Detached session | Receiver acceptance fence | 5/5 | 0/5 |

## Study B — Independently accepted request

An independent receiver reads a one-byte request from a sender and acknowledges that it has accepted the request. Controller then confirms sender termination using its own pidfd and waitpid. The receiver deliberately awaits a control message before emitting a synthetic effect. All five sender-terminal-only cases emit after confirmed sender termination. An explicit receiver denial command or closing the cooperative receiver's control channel without sending the release command prevents all five effects under each respective policy.

| Policy | Downstream effects after confirmed sender terminal |
| --- | ---: |
| Sender terminal only, receiver releases work | 5/5 |
| Explicit receiver-side fence | 0/5 |
| Ordinary cooperative receiver queue cancellation (EOF) | 0/5 |

## Reproduction and limits

Run `python3 trial028.py` on Linux with Python pidfd support and permission to fork and signal its own processes. The process becomes a child subreaper, bounded alarms limit child waits, and every owned descendant is reaped. The script runs all 55 cases twice and asserts identical structured results. `results.json` records exact output. No process IDs or private data are recorded. Controller/receiver coordination is constructed; no distributed RPC, remote receiver, unknown descendant, race with live effect commit, or integration with the Axiform prototype is tested. These cases do not demonstrate a general containment or revocation mechanism.

### Native prior art

- [Linux PID descriptor signals](https://www.man7.org/linux/man-pages/man2/pidfd_send_signal.2.html) target a known process identity rather than relying on PID reuse.
- [Linux cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) describes cgroup.kill addressing the process tree, concurrent forks and migration. Our environment had no writable delegated cgroup; this stronger tree-level baseline was reviewed, **not empirically tested**.
- [systemd.kill](https://www.freedesktop.org/software/systemd/man/latest/systemd.kill.html) explains control-group termination versus main-process-only lifecycle.
- [Celery 5.6 worker revocation](https://docs.celeryq.dev/en/v5.6.3/userguide/workers.html) distinguishes task revocation from terminating a worker process; this documentation is context, not a Celery experiment.

**Decision:** The key boundary is effect location and authority, not merely local process state. Direct owned-process termination suffices before local emissions in this fixture; it cannot retract work already accepted by an independent recipient. Native cooperative queue cancellation matches the explicit fence in Study B. Neither is a new method or a validated advantage. Next focus: a real provider with an independently observable terminal effect/cancel contract and comparable authoritative evidence, without assuming receiver cooperation.
