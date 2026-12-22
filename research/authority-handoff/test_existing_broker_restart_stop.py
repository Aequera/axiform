"""Functional stop-scope observation on the existing local Axiform broker."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


def worker(root, mode):
    from axiform_oversight import ApprovalAuthority, AuditLog, Decision, Policy, PolicyRule, ToolBroker
    root = Path(root)
    audit = AuditLog(root / 'audit.jsonl', b'a' * 32)
    approvals = ApprovalAuthority(b'b' * 32, lambda _operator, _credential: False)
    broker = ToolBroker(Policy((PolicyRule('synthetic', Decision.ALLOW),)), audit, approvals,
                        session_id='fixture-session')
    def effect(_args):
        with (root / 'effects.jsonl').open('a', encoding='utf-8') as stream:
            stream.write('{"effect":"synthetic"}\n')
        return {'done': True}
    broker.register_tool('synthetic', effect)
    if mode == 'stop':
        broker.stop()
    result = broker.request('synthetic', {})
    print(json.dumps({'stopped': broker.stopped, 'status': result.status}))


class BrokerRestartScopeTests(unittest.TestCase):
    def test_new_instance_does_not_inherit_prior_instance_stop(self):
        with tempfile.TemporaryDirectory() as directory:
            def run(mode):
                result = subprocess.run([sys.executable, __file__, 'worker', directory, mode],
                                        text=True, capture_output=True, timeout=15)
                self.assertEqual(result.returncode, 0, result.stderr)
                return json.loads(result.stdout)
            stopped = run('stop')
            self.assertEqual(stopped, {'stopped': True, 'status': 'blocked'})
            self.assertFalse((Path(directory) / 'effects.jsonl').exists())
            restarted = run('restart')
            self.assertEqual(restarted, {'stopped': False, 'status': 'allowed'})
            self.assertEqual((Path(directory) / 'effects.jsonl').read_text().splitlines(),
                             ['{"effect":"synthetic"}'])


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == 'worker':
        worker(sys.argv[2], sys.argv[3])
    else:
        unittest.main()
