"""Observe an existing Call4Agents run stop over a fresh process."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


def worker(root, mode):
    import call4agents as c4a
    root = Path(root)
    c4a.init(str(root / 'c4a.sqlite'), secret=b'fixture-only-c4a-secret-1234567890')
    def effect(action):
        with (root / 'effects.jsonl').open('a', encoding='utf-8') as stream:
            stream.write(json.dumps({'action': action}) + '\n')
        return 'done'
    guarded = c4a.effect(effect, name='fixture.send', wait=0)
    with c4a.run('fixture-run'):
        if mode == 'control':
            guarded(action='control')
            result = 'completed'
        elif mode == 'stop':
            c4a.stop(by='test-operator', reason='synthetic stop')
            result = 'stopped'
        elif mode == 'restart':
            try:
                guarded(action='after-stop')
                result = 'completed'
            except c4a.RunStopped:
                result = 'stopped'
        else:
            raise ValueError('unknown worker mode')
    print(json.dumps({'result': result}))


class Call4AgentsRestartTests(unittest.TestCase):
    def test_stopped_run_remains_stopped_in_new_process(self):
        with tempfile.TemporaryDirectory() as directory:
            def run(mode):
                result = subprocess.run([sys.executable, __file__, 'worker', directory, mode],
                                        text=True, capture_output=True, timeout=15)
                self.assertEqual(result.returncode, 0, result.stderr)
                return json.loads(result.stdout)
            self.assertEqual(run('control')['result'], 'completed')
            self.assertEqual(run('stop')['result'], 'stopped')
            self.assertEqual(run('restart')['result'], 'stopped')
            effects = (Path(directory) / 'effects.jsonl').read_text().splitlines()
            self.assertEqual([json.loads(line)['action'] for line in effects], ['control'])


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == 'worker':
        worker(sys.argv[2], sys.argv[3])
    else:
        unittest.main()
