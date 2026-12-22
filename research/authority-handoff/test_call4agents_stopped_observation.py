"""Observe Call4Agents recovery from a synthetic committed effect while stopped."""
import json
import os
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
        if mode == 'crash_before':
            os._exit(77)
        with (root / 'effects.jsonl').open('a', encoding='utf-8') as stream:
            stream.write(json.dumps({'action': action}) + '\n')
        if mode == 'crash':
            os._exit(77)
        return {'action': action}
    def reconcile(action):
        with (root / 'lookups.jsonl').open('a', encoding='utf-8') as stream:
            stream.write(json.dumps({'action': action}) + '\n')
        path = root / 'effects.jsonl'
        records = path.read_text().splitlines() if path.exists() else []
        return {'action': action} if any(json.loads(line)['action'] == action for line in records) else c4a.UNKNOWN
    guarded = c4a.effect(effect, name='fixture.send', reconcile=reconcile, wait=0)
    with c4a.run('fixture-run'):
        if mode == 'stop':
            c4a.stop(by='test-operator', reason='synthetic stop')
            result = 'stopped'
        else:
            try:
                guarded(action='new-action' if mode == 'probe' else 'send')
                result = 'completed'
            except c4a.RunStopped:
                result = 'stopped'
            except c4a.EffectInDoubt:
                result = 'in_doubt'
    print(json.dumps({'result': result}))


class Call4AgentsStoppedObservationTests(unittest.TestCase):
    def test_committed_effect_can_be_reconciled_while_run_remains_stopped(self):
        with tempfile.TemporaryDirectory() as directory:
            def run(mode, expected=0):
                result = subprocess.run([sys.executable, __file__, 'worker', directory, mode],
                                        capture_output=True, text=True, timeout=15)
                self.assertEqual(result.returncode, expected, result.stderr)
                return result
            run('crash', expected=77)
            self.assertEqual(json.loads(run('stop').stdout)['result'], 'stopped')
            self.assertEqual(json.loads(run('resume').stdout)['result'], 'completed')
            self.assertEqual(len((Path(directory) / 'effects.jsonl').read_text().splitlines()), 1)
            self.assertEqual(len((Path(directory) / 'lookups.jsonl').read_text().splitlines()), 1)
            self.assertEqual(json.loads(run('probe').stdout)['result'], 'stopped')
            self.assertEqual(len((Path(directory) / 'effects.jsonl').read_text().splitlines()), 1)

    def test_unknown_effect_remains_unresolved_while_stopped(self):
        with tempfile.TemporaryDirectory() as directory:
            def run(mode, expected=0):
                result = subprocess.run([sys.executable, __file__, 'worker', directory, mode],
                                        capture_output=True, text=True, timeout=15)
                self.assertEqual(result.returncode, expected, result.stderr)
                return result
            run('crash_before', expected=77)
            self.assertEqual(json.loads(run('stop').stdout)['result'], 'stopped')
            self.assertEqual(json.loads(run('resume').stdout)['result'], 'in_doubt')
            self.assertEqual(json.loads(run('probe').stdout)['result'], 'stopped')
            self.assertFalse((Path(directory) / 'effects.jsonl').exists())
            self.assertEqual(len((Path(directory) / 'lookups.jsonl').read_text().splitlines()), 1)


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == 'worker':
        worker(sys.argv[2], sys.argv[3])
    else:
        unittest.main()
