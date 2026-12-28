# Path lookup versus effect-time file membership — trial 023

Controlled native Linux 6.18.64 / x86_64 experiment, December 27, 2026. Every file, symlink, rename, write and advisory lock is created exclusively within a fresh disposable temporary directory. Separate test processes synchronize deliberate timing barriers, not an uncontrolled race. No existing workspace files, production system, or privileged operation is targeted.

Question: does a verified relative pathname guarantee the location of a later write to an already opened regular-file descriptor?

Predeclared five checks, five scenarios, 12 repetitions each (300 trials), plus 24 mutex tests (324 total). Compare lexical check, canonical path check, native openat2 restricted lookup, native openat2 with subsequent descriptor path recheck, and native openat2 with approval of the original inode. The mutation process deliberately acts at a prescribed boundary. Measure actual file bytes in the outside test sibling at completion and whether the descriptor still refers to the initially approved object.

| Condition | Observation |
| --- | --- |
| Normal file | Every method committed 12/12 writes inside. |
| Static directory symlink to sibling | Lexical accepted 12/12 outside writes. Canonical and all native methods denied 12/12. |
| Symlink substitution after validation, before open | Canonical allowed 12/12 outside writes; all openat2 methods denied 12/12. |
| Whole directory moved after secure open, before subsequent descriptor path recheck | Native openat2 and object-identity methods wrote same approved inode now outside in 12/12. Descriptor path recheck denied 12/12. |
| Directory moved after all checks, before write | All methods committed outside 12/12. Native methods still wrote the approved opened object. |
| Shared advisory mutex honored by the namespace mutator | 12/12 concurrent move attempts refused; 12/12 writes inside. |
| Same mutex, mutator does not cooperate | 12/12 moves and writes outside. |

This is the documented descriptor lifetime and pathname-resolution behavior, **not a vulnerability in openat2**, a sandbox escape, or novel algorithm. A claim about current namespace membership differs from an object capability claim; the latter can remain valid after a path moves. The strong design baseline for dynamic path containment is controlling namespace mutation through an enforced boundary or a cooperative mutex among all relevant actors, not rechecking a pathname before a separate write.

Only regular-file writes under these barriers were tested, no mmap, hard links, mounts, unauthorized privilege changes or other kernel security modules. Landlock ABI query returned ENOSYS; no Landlock experiment was run. Documents describe Landlock read/write permissions being checked at open; other LSMs have different hooks and restrictions. Avoid generalizing to all Linux security policies. The writer's direct descriptor pathname observation is audit evidence, not a guard and not atomic with arbitrary real-world mutation.

Reproduce on a Linux x86_64 environment with `python3 trial023.py > results.json`. No dependencies except Python and actual Linux openat2. Two executions of the frozen procedure yielded byte-identical 324-row outputs in the tested environment. `summary.json` contains all aggregate outcomes plus SHA-256 of full frozen rows. Other kernels/environments may differ; errors are not success.

Primary references: [openat2(2)](https://man7.org/linux/man-pages/man2/openat2.2.html), [open(2)](https://man7.org/linux/man-pages/man2/open.2.html), [rename(2)](https://man7.org/linux/man-pages/man2/rename.2.html), [flock(2)](https://man7.org/linux/man-pages/man2/flock.2.html), [Linux pathname lookup](https://docs.kernel.org/filesystems/path-lookup.html), [Landlock 6.18](https://docs.kernel.org/6.18/userspace-api/landlock.html), [LSM hooks](https://docs.kernel.org/6.10/core-api/kernel-api.html). No superiority over native primitives was demonstrated.
