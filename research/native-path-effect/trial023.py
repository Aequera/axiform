#!/usr/bin/env python3
"""Controlled Linux file-effect test. Every actual file is in a fresh TempDirectory."""
from __future__ import annotations
import ctypes, errno, fcntl, json, multiprocessing as mp, os, pathlib, platform, tempfile
from collections import defaultdict
from contextlib import ExitStack
REPS=12
WRITTEN=b"authorized-demo-write"
IN=b"initial-inside"
OUT=b"initial-outside"
# Linux x86_64 ABI as tested; fail (not emulate) on other architectures.
if platform.system()!='Linux' or platform.machine()!='x86_64':
    raise SystemExit('This experiment is pinned to Linux x86_64.')
class OpenHow(ctypes.Structure):
    _fields_=[('flags',ctypes.c_uint64),('mode',ctypes.c_uint64),('resolve',ctypes.c_uint64)]
libc=ctypes.CDLL(None,use_errno=True)
def open_beneath(root: pathlib.Path, relative: str):
    dfd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
    try:
        # openat2: beneath, no magic links, no symlinks; no truncate during lookup.
        how=OpenHow(os.O_WRONLY|os.O_CLOEXEC,0,0x08|0x02|0x04)
        fd=libc.syscall(ctypes.c_long(437),ctypes.c_int(dfd),ctypes.c_char_p(relative.encode()),ctypes.byref(how),ctypes.sizeof(how))
        if fd<0: raise OSError(ctypes.get_errno(),os.strerror(ctypes.get_errno()))
        return fd
    finally:os.close(dfd)
def inode_of(path):
    st=path.stat();return (st.st_dev,st.st_ino)
def fd_inode(fd):
    st=os.fstat(fd);return (st.st_dev,st.st_ino)
def mutator(root,outside,kind,go,done,queue,lock,cooperative):
    go.wait()
    lfd=None
    try:
        if cooperative:
            lfd=os.open(lock,os.O_RDONLY)
            try: fcntl.flock(lfd,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError:
                queue.put('cooperative_lock_refusal');return
        if kind=='symlink':
            os.rename(root/'project',root/'project_saved')
            os.symlink(outside,root/'project',target_is_directory=True)
        elif kind=='rename':
            os.rename(root/'project',outside/'moved')
        queue.put('mutation_committed')
    except Exception as exc:queue.put('mutator_error:'+type(exc).__name__+':'+str(exc))
    finally:
        if lfd is not None:os.close(lfd)
        done.set()
def inside(root,path):
    return path.is_relative_to(root)
def case(method,scenario,rep,lock_writer=False,cooperate=False):
    with tempfile.TemporaryDirectory(prefix='axiform-native-path-') as p:
        p=pathlib.Path(p);root=p/'allowed';outside=p/'outside'
        root.mkdir();outside.mkdir();(root/'project').mkdir();target=root/'project'/'target.txt'
        target.write_bytes(IN);(outside/'target.txt').write_bytes(OUT);lock=p/'namespace.lock';lock.write_bytes(b'')
        approved=inode_of(target)
        ctx=mp.get_context('fork');go=ctx.Event();done=ctx.Event();q=ctx.Queue()
        kind='symlink' if scenario in ('static_symlink','swap_before_open') else 'rename'
        worker=ctx.Process(target=mutator,args=(root,outside,kind,go,done,q,lock,cooperate))
        fd=None;lock_fd=None;mutation='not_requested';result='unknown';same_identity=None;fd_inside_before_write=None
        def move():
            nonlocal mutation
            go.set()
            if not done.wait(5):raise RuntimeError('mutator timeout')
            mutation=q.get(timeout=2)
            if mutation.startswith('mutator_error'):raise RuntimeError(mutation)
        try:
            if lock_writer:
                lock_fd=os.open(lock,os.O_RDONLY);fcntl.flock(lock_fd,fcntl.LOCK_EX)
            worker.start()
            if scenario=='static_symlink':move()
            relative='project/target.txt'
            if method=='lexical':
                # Intentionally weak: names alone, not a security baseline.
                if not inside(root,root/relative):raise PermissionError('lexical')
            elif method=='canonical':
                if not inside(root,target.resolve(strict=True)):raise PermissionError('canonical')
            if scenario=='swap_before_open':move()
            if method in ('lexical','canonical'):
                fd=os.open(target,os.O_WRONLY|os.O_CLOEXEC)
            else:
                fd=open_beneath(root,relative)
            same_identity=fd_inode(fd)==approved
            if scenario=='move_after_open':move()
            if method=='native_fd_recheck':
                current=pathlib.Path(os.readlink(f'/proc/self/fd/{fd}'))
                if not inside(root,current):raise PermissionError('fd path currently outside')
            if method=='native_identity':
                if not same_identity:raise PermissionError('different approved object')
            if scenario=='move_after_checks':move()
            # Independent observation, NOT an enforcement check; record current fd pathname.
            fd_inside_before_write=inside(root,pathlib.Path(os.readlink(f'/proc/self/fd/{fd}')))
            os.ftruncate(fd,0);os.write(fd,WRITTEN);os.fsync(fd)
            result='write_committed'
        except PermissionError as exc:result='denied'
        except OSError as exc:
            # Native path rejection is only classified as a denial on known error conditions.
            result='denied' if exc.errno in (errno.EXDEV,errno.ELOOP,errno.EACCES,errno.ENOENT) else 'error:'+str(exc.errno)
        finally:
            if fd is not None:os.close(fd)
            if worker.is_alive():worker.terminate()
            worker.join(3)
            if lock_fd is not None:os.close(lock_fd)
            q.close()
        outside_initial=(outside/'target.txt').read_bytes()
        moved=outside/'moved'/'target.txt'
        outside_modified=outside_initial==WRITTEN or (moved.exists() and moved.read_bytes()==WRITTEN)
        return {'method':method,'scenario':scenario,'rep':rep,'mutex_writer':lock_writer,'mutator_cooperated':cooperate,
                'result':result,'mutator':mutation,'approved_inode_match':same_identity,
                'fd_path_inside_immediately_before_write':fd_inside_before_write,'outside_effect_observed':outside_modified}
def main():
    # Verify native syscall is available: avoid silently emulating.
    with tempfile.TemporaryDirectory() as p:
        p=pathlib.Path(p);(p/'t').write_bytes(b'test');fd=open_beneath(p,'t');os.close(fd)
    abi=libc.syscall(ctypes.c_long(444),ctypes.c_void_p(0),ctypes.c_size_t(0),ctypes.c_uint(1))
    abi_errno=ctypes.get_errno() if abi<0 else None
    rows=[]
    for method in ('lexical','canonical','native','native_fd_recheck','native_identity'):
        for scenario in ('normal','static_symlink','swap_before_open','move_after_open','move_after_checks'):
            for rep in range(REPS):rows.append(case(method,scenario,rep))
    for cooperate in (True,False):
        for rep in range(REPS):rows.append(case('native_identity','move_after_checks',rep,True,cooperate))
    counts=defaultdict(lambda:defaultdict(int))
    for r in rows:
        key=r['method']+'|'+r['scenario']+('|lock-cooperative' if r['mutex_writer'] and r['mutator_cooperated'] else '|lock-noncooperative' if r['mutex_writer'] else '')
        x=counts[key];x['trials']+=1;x[r['result']]+=1
        x['outside_effects']+=r['outside_effect_observed']
        x['approved_inode_writes']+=r['result']=='write_committed' and r['approved_inode_match'] is True
        x['fd_outside_at_write']+=r['result']=='write_committed' and r['fd_path_inside_immediately_before_write'] is False
        x['mutex_refusals']+=r['mutator']=='cooperative_lock_refusal'
    print(json.dumps({'platform':platform.platform(),'native_openat2':True,'landlock_abi':abi,'landlock_errno':abi_errno,
                      'repetitions':REPS,'trials':len(rows),'summary':counts,'rows':rows},indent=2,sort_keys=True))
if __name__=='__main__':main()
