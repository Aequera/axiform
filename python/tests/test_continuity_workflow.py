"""Integration checks for persisted state and synthetic service boundaries."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from axiform_continuity.services import Helpdesk, Payments
from axiform_continuity_store.store import Store
from axiform_continuity_store.workflow import SyntheticWorkflow


class WorkflowIntegrationTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / 'state.sqlite'
        self.helpdesk, self.payments = Helpdesk(), Payments()

    def test_sequence_and_duplicate_dispatch_are_safe(self):
        with Store(self.path) as store:
            workflow = SyntheticWorkflow(store, self.helpdesk, self.payments)
            workflow.create('T1')
            self.assertEqual([workflow.run_next('T1') for _ in range(3)], ['confirmed'] * 3)
            self.assertEqual(workflow.run_next('T1'), 'already done')
            self.assertEqual(store.snapshot()['tasks'][0]['status'], 'done')
            self.assertEqual(len(self.payments.refunds), 1)
            self.assertEqual(self.helpdesk.read('T1')['status'], 'closed')

    def test_lost_refund_response_remains_unknown_after_restart(self):
        with Store(self.path) as store:
            workflow = SyntheticWorkflow(store, self.helpdesk, self.payments)
            workflow.create('T1')
            self.assertEqual(workflow.run_next('T1'), 'confirmed')
            self.payments.lose_next_response = True
            self.assertEqual(workflow.run_next('T1'), 'manual review')
            self.assertEqual(len(self.payments.refunds), 1)
        # Independently retained service fixture models a remote receipt; it is
        # intentionally not restored from the journal or claimed as durable.
        with Store(self.path) as store:
            workflow = SyntheticWorkflow(store, self.helpdesk, self.payments)
            with patch.object(self.payments, 'issue', side_effect=AssertionError('unsafe retry')):
                self.assertEqual(workflow.run_next('T1'), 'manual review')
            self.assertEqual(store.snapshot()['tasks'][0]['status'], 'unknown')
            self.assertEqual(len(self.payments.refunds), 1)
            self.assertEqual(self.helpdesk.read('T1')['status'], 'open')

    def test_changed_ticket_does_not_close_and_is_held(self):
        with Store(self.path) as store:
            workflow = SyntheticWorkflow(store, self.helpdesk, self.payments)
            workflow.create('T1')
            workflow.run_next('T1')
            workflow.run_next('T1')
            self.helpdesk.edit('T1', 'changed out of band')
            self.assertEqual(workflow.run_next('T1'), 'manual review')
            self.assertEqual(store.snapshot()['tasks'][0]['status'], 'unknown')
            self.assertEqual(self.helpdesk.read('T1')['status'], 'open')

    def test_incident_handoff_survives_reopen(self):
        with Store(self.path) as store:
            workflow = SyntheticWorkflow(store, self.helpdesk, self.payments)
            workflow.create('T1')
            workflow.incident('T1', 'I1')
        with Store(self.path) as store:
            snapshot = store.snapshot()
            self.assertEqual(snapshot['incidents'][0]['state'], 'active')
            self.assertEqual(snapshot['handoffs'][0]['task_id'], 'T1')
            self.assertEqual(snapshot['handoffs'][0]['state'], 'queued')

    def test_interruption_before_service_response_blocks_reexecution(self):
        with Store(self.path) as store:
            workflow = SyntheticWorkflow(store, self.helpdesk, self.payments)
            workflow.create('T1')
            workflow.run_next('T1')
            with patch.object(self.payments, 'issue', side_effect=SystemExit(1)):
                with self.assertRaises(SystemExit):
                    workflow.run_next('T1')
        with Store(self.path) as store:
            workflow = SyntheticWorkflow(store, self.helpdesk, self.payments)
            self.assertEqual(workflow.run_next('T1'), 'manual review')
            self.assertEqual(self.payments.refunds, {})

    def test_queued_handoff_does_not_dispatch(self):
        with Store(self.path) as store:
            workflow = SyntheticWorkflow(store, self.helpdesk, self.payments)
            workflow.create('T1')
            workflow.incident('T1', 'I1')
            with patch.object(self.helpdesk, 'read', side_effect=AssertionError('unsafe dispatch')):
                self.assertEqual(workflow.run_next('T1'), 'manual review')
            self.assertEqual(store.snapshot()['tasks'][0]['status'], 'not started')


if __name__ == '__main__':
    unittest.main()
