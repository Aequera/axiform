"""Run the narrow C1/S1/S2 comparison; prints raw JSON to stdout.

Requires AXIFORM_SOURCE and CALL4AGENTS_SOURCE at pinned revisions. Only local
synthetic actions are used. The subprocess runner is not an isolation boundary.
"""
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

from comparison_fixture import Action
from comparison_runner import observe_before_effect, run_suite

EXPECTED = {
    'axiform': '2ea754ebd75feb4990519c28510c3ff68e5af35c',
    'call4agents': '09edc820d20aba5d03ba0239de75eeb57b1e3c13',
}


def checked_revision(path, expected):
    revision = subprocess.check_output(['git', '-C', str(path), 'rev-parse', 'HEAD'], text=True).strip()
    dirty = subprocess.check_output(['git', '-C', str(path), 'status', '--porcelain'], text=True).strip()
    if not revision.startswith(expected) or dirty:
        raise RuntimeError('source checkout is dirty or at the wrong revision')
    return revision


def main():
    here = Path(__file__).resolve().parent
    axiform = Path(os.environ['AXIFORM_SOURCE']).resolve()
    call4agents = Path(os.environ['CALL4AGENTS_SOURCE']).resolve()
    revisions = {'axiform': checked_revision(axiform, EXPECTED['axiform']),
                 'call4agents': checked_revision(call4agents, EXPECTED['call4agents'])}
    os.environ['PYTHONPATH'] = os.pathsep.join((str(axiform / 'python'), str(call4agents), str(here)))
    action = Action('run-1', 'op-1', 'fake_bank.pay', 'alice', 50, 'USD', 'test')
    results = {}
    for name, filename in (('axiform', 'subject_axiform_runner.py'),
                           ('call4agents', 'subject_call4agents_runner.py')):
        runs = []
        before_effect = []
        for _ in range(3):
            with tempfile.TemporaryDirectory(prefix='axiform-comparison-') as directory:
                runs.append(run_suite([sys.executable, str(here / filename)], action, directory))
            with tempfile.TemporaryDirectory(prefix='axiform-comparison-before-') as directory:
                before_effect.append(observe_before_effect([sys.executable, str(here / filename)], action, directory))
        results[name] = {'cases': runs, 'before_effect': before_effect}
    print(json.dumps({'scope': 'synthetic C1/S1/S2 and before-effect observation; not an official benchmark',
                      'source_revisions': revisions, 'python': platform.python_version(),
                      'platform': platform.system() + ' ' + platform.machine(),
                      'results': results}, indent=2))


if __name__ == '__main__':
    main()
