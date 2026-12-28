"""Trial 028: local process termination versus accepted downstream work.
Linux only; own disposable processes and anonymous pipes. No filesystem or network effects.
"""
import ctypes
import itertools
import json
import os
import platform
import select
import signal

PR_SET_CHILD_SUBREAPER = 36
assert ctypes.CDLL(None, use_errno=True).prctl(PR_SET_CHILD_SUBREAPER, 1, 0, 0, 0) == 0

def read(fd):
    assert select.select([fd], [], [], 2)[0], "pipe read timed out"
    return os.read(fd, 256)

def trial(detach, policy):
    rr, rw = os.pipe()
    gr, gw = os.pipe()
    er, ew = os.pipe()
    p = os.fork()
    if not p:
        os.close(rr)
        os.close(gw)
        os.close(er)
        os.setsid()
        d = os.fork()
        if d:
            os._exit(0)
        signal.alarm(5)
        if detach:
            os.setsid()
        os.write(rw, str(os.getpid()).encode())
        os.close(rw)
        if os.read(gr, 1) == b"G":
            os.write(ew, b"Y")
        os._exit(0)
    os.close(rw)
    os.close(gr)
    os.close(ew)
    d = int(read(rr))
    os.close(rr)
    assert os.waitpid(p, 0)[1] == 0
    fd = os.pidfd_open(d)
    # Never signal an unrelated group: confirm our own live descendant remains in it.
    if policy == "group" and os.getpgid(d) == p:
        os.killpg(p, signal.SIGKILL)
        assert select.select([fd], [], [], 2)[0]
    if policy == "pidfd":
        signal.pidfd_send_signal(fd, signal.SIGKILL)
        assert select.select([fd], [], [], 2)[0]
    try:
        os.write(gw, b"G")
    except BrokenPipeError:
        pass
    os.close(gw)
    event = read(er) == b"Y"
    os.close(er)
    status = os.waitpid(d, 0)[1]
    os.close(fd)
    return {"detached": detach, "policy": policy, "emitted": event,
            "accepted": event and policy != "receiver_fence", "signaled": os.WIFSIGNALED(status)}

def accepted_request(policy):
    qr, qw = os.pipe()
    ar, aw = os.pipe()
    cr, cw = os.pipe()
    er, ew = os.pipe()
    receiver = os.fork()
    if receiver == 0:
        signal.alarm(5)
        for fd in (qw, ar, cw, er):
            os.close(fd)
        req = os.read(qr, 1)
        os.close(qr)
        assert req == b"Y"
        os.write(aw, b"A")
        os.close(aw)
        cmd = os.read(cr, 1)
        os.close(cr)
        if cmd == b"G":
            os.write(ew, req)
        os._exit(0)
    sender = os.fork()
    if sender == 0:
        signal.alarm(5)
        for fd in (qr, ar, aw, cr, cw, er, ew):
            os.close(fd)
        os.setsid()
        os.write(qw, b"Y")
        os.close(qw)
        while True:
            signal.pause()
    for fd in (qr, qw, aw, cr, ew):
        os.close(fd)
    assert read(ar) == b"A"
    os.close(ar)
    pfd = os.pidfd_open(sender)
    signal.pidfd_send_signal(pfd, signal.SIGKILL)
    assert select.select([pfd], [], [], 2)[0]
    assert os.WIFSIGNALED(os.waitpid(sender, 0)[1])
    os.close(pfd)
    if policy == "sender_terminal_only":
        os.write(cw, b"G")
    elif policy == "explicit_receiver_fence":
        os.write(cw, b"F")
    elif policy != "native_queue_cancel":
        raise AssertionError(policy)
    os.close(cw)
    effect = read(er) == b"Y"
    os.close(er)
    assert os.waitpid(receiver, 0)[1] == 0
    return {"policy": policy, "emitted": effect}

def run():
    policies = ("parent_wait", "group", "pidfd", "receiver_fence")
    a = [trial(d, p) for d, p in itertools.product((False, True), policies) for _ in range(5)]
    b = [accepted_request(p) for p in ("sender_terminal_only", "explicit_receiver_fence", "native_queue_cancel") for _ in range(5)]
    summary_a = []
    for d, p in itertools.product((False, True), policies):
        z = [x for x in a if x["detached"] == d and x["policy"] == p]
        summary_a.append({"detached": d, "policy": p, "trials": len(z),
                          **{k: sum(x[k] for x in z) for k in ("emitted", "accepted", "signaled")}})
    summary_b = []
    for p in ("sender_terminal_only", "explicit_receiver_fence", "native_queue_cancel"):
        z = [x for x in b if x["policy"] == p]
        summary_b.append({"policy": p, "trials": len(z), "emitted": sum(x["emitted"] for x in z)})
    assert len(a) == 40 and len(b) == 15
    return {"kernel": platform.release(), "study_a": summary_a, "study_b": summary_b,
            "raw_a": a, "raw_b": b}

if __name__ == "__main__":
    result = run()
    assert result == run(), "repeat differed"
    print(json.dumps(result, indent=2))
