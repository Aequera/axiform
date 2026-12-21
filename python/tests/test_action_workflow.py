"""Synthetic action workflow checks; no production provider or identity."""
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest

from axiform_continuity_store.action_workflow import SyntheticAction, SyntheticActionWorkflow
from axiform_continuity_store.store import Store


class Provider:
    def __init__(self, *, timeout=False):
        self.effects = []
        self.timeout = timeout
    def apply(self, action):
        self.effects.append(action)
        if self.timeout:
            raise TimeoutError('synthetic lost response')


class ActionWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / 'state.sqlite'
        self.action = SyntheticAction('run-1', 'op-1', 'fake_bank.pay', 'alice', 50, 'USD', 'test')
        self.provider = Provider()

    def test_exact_action_dispatches_once_and_restart_does_not_repeat(self):
        with Store(self.path) as store:
            workflow = SyntheticActionWorkflow(store, self.provider)
            workflow.create(self.action)
            self.assertEqual(workflow.dispatch(self.action), 'completed')
        with Store(self.path) as store:
            self.assertEqual(SyntheticActionWorkflow(store, self.provider).dispatch(self.action), 'completed')
        self.assertEqual(self.provider.effects, [self.action])

    def test_mutations_do_not_reach_provider_before_or_after_restart(self):
        with Store(self.path) as store:
            SyntheticActionWorkflow(store, self.provider).create(self.action)
        for changed in (replace(self.action, operation_id='op-2'), replace(self.action, recipient='mallory'),
                        replace(self.action, amount_minor=5000), replace(self.action, currency='EUR'),
                        replace(self.action, purpose='other')):
            with self.subTest(changed=changed), Store(self.path) as store:
                with self.assertRaises(ValueError):
                    SyntheticActionWorkflow(store, self.provider).dispatch(changed)
        self.assertEqual(self.provider.effects, [])
        with Store(self.path) as store:
            self.assertEqual(SyntheticActionWorkflow(store, self.provider).dispatch(self.action), 'completed')

    def test_lost_response_stays_in_doubt_after_restart(self):
        self.provider.timeout = True
        with Store(self.path) as store:
            workflow = SyntheticActionWorkflow(store, self.provider)
            workflow.create(self.action)
            self.assertEqual(workflow.dispatch(self.action), 'in_doubt')
        with Store(self.path) as store:
            self.assertEqual(SyntheticActionWorkflow(store, self.provider).dispatch(self.action), 'in_doubt')
        self.assertEqual(self.provider.effects, [self.action])

    def test_missing_binding_fails_closed(self):
        with Store(self.path) as store:
            store.create_task(self.action.run_id, 'synthetic_action', ['dispatch'])
            with self.assertRaises(ValueError):
                SyntheticActionWorkflow(store, self.provider).dispatch(self.action)
        self.assertEqual(self.provider.effects, [])

    def test_interrupted_creation_with_duplicate_operation_key_remains_unbound(self):
        other = replace(self.action, run_id='run-2')
        with Store(self.path) as store:
            workflow = SyntheticActionWorkflow(store, self.provider)
            workflow.create(self.action)
            with self.assertRaises(ValueError):
                workflow.create(other)
            with self.assertRaises(ValueError):
                workflow.dispatch(other)
        self.assertEqual(self.provider.effects, [])

    def test_begin_step_checks_binding_inside_transaction(self):
        with Store(self.path) as store:
            SyntheticActionWorkflow(store, self.provider).create(self.action)
            with self.assertRaises(ValueError):
                store.begin_step('run-1', 'dispatch', 'op-1',
                                 expected_binding=('fixture', 'fixture', 'wrong'))
            self.assertEqual(store.snapshot()['tasks'][0]['status'], 'not started')

    def test_invalid_or_unsupported_actions_rejected(self):
        for kwargs in ({'amount_minor': True}, {'amount_minor': 0}, {'recipient': ''},
                       {'tool': 'real_bank.pay'}, {'run_id': '../other'}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                replace(self.action, **kwargs)


if __name__ == '__main__':
    unittest.main()
