#!/usr/bin/env python3
"""Exercise cancellation across actual asyncio and ThreadPoolExecutor futures."""
import asyncio
import concurrent.futures as cf
import hashlib
import itertools
import json
import pathlib
import platform
import threading

REPEATS = 5
TIMEOUT = 10

async def trial(started, outcome, group):
    pool = cf.ThreadPoolExecutor(max_workers=1)
    occupy = threading.Event()
    blocker_entered = threading.Event()
    gate = threading.Event()
    entered = threading.Event()
    effects = []
    def blocker():
        blocker_entered.set()
        assert occupy.wait(TIMEOUT)
    def worker():
        entered.set()
        assert gate.wait(TIMEOUT)
        if outcome == "fail":
            raise ValueError("synthetic failure")
        effects.append("effect")
        return "ok"
    try:
        if not started:
            pool.submit(blocker)
            assert blocker_entered.wait(TIMEOUT)
        native = pool.submit(worker)
        wrapped = asyncio.wrap_future(native)
        async def waiter():
            return await wrapped
        if started:
            assert entered.wait(TIMEOUT) and native.running()
        else:
            assert not entered.is_set() and not native.running()
        if group:
            async with asyncio.TaskGroup() as tg:
                task = tg.create_task(waiter())
                await asyncio.sleep(0)
                task.cancel()
        else:
            task = asyncio.create_task(waiter())
            await asyncio.sleep(0)
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
        await asyncio.sleep(0)
        await asyncio.sleep(0)
        ack = dict(task_cancelled=task.cancelled(),
                   wrapper_cancelled=wrapped.cancelled(),
                   native_cancelled_at_ack=native.cancelled(),
                   native_done_at_ack=native.done(),
                   native_running_at_ack=native.running(),
                   effects_at_ack=len(effects))
        native_cancel = native.cancel()
        gate.set()
        occupy.set()
        pool.shutdown(wait=True, cancel_futures=True)
        if native.cancelled():
            observed = "cancelled"
        else:
            try:
                assert native.result() == "ok"
                observed = "ok"
            except ValueError as exc:
                assert str(exc) == "synthetic failure"
                observed = "fail"
        result = dict(started=started, outcome=outcome, group=group, **ack,
                      native_cancel_result=native_cancel, effect_after_ack=len(effects),
                      native_outcome=observed, late_exception=observed == "fail")
        assert result["task_cancelled"] and result["wrapper_cancelled"]
        assert result["effects_at_ack"] == 0
        assert result["native_done_at_ack"] == (not started)
        assert result["native_cancelled_at_ack"] == (not started)
        assert result["native_running_at_ack"] == started
        assert result["native_cancel_result"] == (not started)
        assert result["effect_after_ack"] == int(started and outcome == "effect")
        assert result["native_outcome"] == ("cancelled" if not started else "ok" if outcome == "effect" else "fail")
        assert result["late_exception"] == (started and outcome == "fail")
        return result
    finally:
        gate.set()
        occupy.set()
        pool.shutdown(wait=True, cancel_futures=True)

async def main():
    args = list(itertools.product((False, True), ("effect", "fail"), (False, True)))
    rows = []
    cells = []
    for x in args:
        samples = [await trial(*x) for _ in range(REPEATS)]
        assert all(s == samples[0] for s in samples)
        rows.extend(samples)
        cells.append(dict(repeats=REPEATS, **samples[0]))
    summary = {
        "trials": len(rows),
        "wrapper_cancelled_at_ack": sum(r["wrapper_cancelled"] for r in rows),
        "native_done_at_ack": sum(r["native_done_at_ack"] for r in rows),
        "native_running_at_ack": sum(r["native_running_at_ack"] for r in rows),
        "false_finality_wrapper_only": sum(r["wrapper_cancelled"] and not r["native_done_at_ack"] for r in rows),
        "true_finality_native_done": sum(r["native_done_at_ack"] for r in rows),
        "holds_native_done": sum(not r["native_done_at_ack"] for r in rows),
        "effects_after_ack": sum(r["effect_after_ack"] for r in rows),
        "late_exceptions_after_ack": sum(r["late_exception"] for r in rows),
        "drained_cancelled": sum(r["native_outcome"] == "cancelled" for r in rows),
        "drained_ok": sum(r["native_outcome"] == "ok" for r in rows),
        "drained_fail": sum(r["native_outcome"] == "fail" for r in rows),
    }
    assert tuple(summary.values()) == (40,40,20,20,20,20,20,10,10,20,10,10)
    import asyncio.futures
    import concurrent.futures._base
    import concurrent.futures.thread
    sources = {}
    for mod in (asyncio.futures, concurrent.futures._base, concurrent.futures.thread):
        sources[mod.__name__] = hashlib.sha256(pathlib.Path(mod.__file__).read_bytes()).hexdigest()
    print(json.dumps({"python":platform.python_version(),"source_sha256":sources,
                      "summary":summary,"cells":cells}, indent=2, sort_keys=True))

if __name__ == "__main__":
    asyncio.run(main())
