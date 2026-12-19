"""Acceptance checks for the synthetic support recovery drill."""

import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from axiform_continuity.demo import run_demo
from axiform_continuity.ledger import Ledger
from axiform_continuity.reconcile import classify
from axiform_continuity.registry import step_key
from axiform_continuity.runtime import ContinuityDemo
from axiform_continuity.services import (
    Conflict,
    Helpdesk,
    Payments,
    Unavailable,
    UnknownOutcome,
)
from axiform_oversight import AuditIntegrityError
from axiform_oversight.policy import Decision, Policy, PolicyRule


class LedgerTests(unittest.TestCase):
    def test_unconfirmed_intent_survives_reopen_and_rejects_edits(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "continuity.jsonl"
            key = b"t" * 32
            ledger = Ledger(path, key)
            ledger.record("intent", "T-6", step="issue_refund", key=step_key("T-6", 1))
            reopened = Ledger(path, key)
            events = reopened.events("T-6")
            self.assertEqual([event["kind"] for event in events], ["intent"])
            self.assertEqual(events[0]["step"], "issue_refund")

            path.write_bytes(path.read_bytes().replace(b"intent", b"confirmed"))
            with self.assertRaises(AuditIntegrityError):
                reopened.verify()
            with self.assertRaises(AuditIntegrityError):
                reopened.record("confirmed", "T-6", step="issue_refund")


class ServiceTests(unittest.TestCase):
    def test_lost_payment_response_is_not_evidence_of_failure(self):
        payments = Payments()
        key = step_key("T-6", 1)
        payments.lose_next_response = True
        with self.assertRaises(UnknownOutcome):
            payments.issue("T-6", 2500, key)
        payments.state = "down"
        with self.assertRaises(Unavailable):
            payments.lookup(key)
        payments.state = "up"
        receipt = payments.lookup(key)
        self.assertEqual(receipt["amount"], 2500)
        self.assertEqual(receipt["status"], "issued")
        self.assertEqual(payments.issue("T-6", 2500, key), receipt)
        self.assertEqual(len(payments.refunds), 1)

    def test_payment_rejects_reuse_of_a_key_for_different_work(self):
        payments = Payments()
        key = step_key("T-6", 1)
        payments.issue("T-6", 2500, key)
        for ticket, amount in (("T-6", 2501), ("T-7", 2500)):
            with self.subTest(ticket=ticket, amount=amount):
                with self.assertRaises(Conflict):
                    payments.issue(ticket, amount, key)
        self.assertEqual(len(payments.refunds), 1)
        self.assertEqual(payments.lookup(key)["amount"], 2500)

    def test_compensation_once_does_not_reissue_the_refund(self):
        payments = Payments()
        key = step_key("T-9", 1)
        reversal = step_key("T-9", 3)
        payments.issue("T-9", 500, key)
        payments.reverse(key, reversal)
        payments.reverse(key, reversal)
        self.assertEqual(payments.issue("T-9", 500, key)["status"], "reversed")
        self.assertEqual(len(payments.refunds), 1)

    def test_ticket_replay_does_not_repeat_notes_or_bump_version(self):
        helpdesk = Helpdesk()
        helpdesk.add("T-7")
        version = helpdesk.read("T-7")["version"]
        key = step_key("T-7", 1)
        helpdesk.close("T-7", version, "Reply sent", key)
        helpdesk.close("T-7", version, "Reply sent", key)
        ticket = helpdesk.read("T-7")
        self.assertEqual(ticket["notes"], ["Reply sent"])
        self.assertEqual(ticket["version"], version + 1)
        self.assertEqual(ticket["status"], "closed")

    def test_edit_during_outage_invalidates_staged_ticket_write(self):
        helpdesk = Helpdesk()
        helpdesk.add("T-8")
        version = helpdesk.read("T-8")["version"]
        helpdesk.state = "down"
        helpdesk.edit("T-8", "New evidence")
        helpdesk.state = "up"
        with self.assertRaises(Conflict):
            helpdesk.close("T-8", version, "Stale reply", step_key("T-8", 1))
        ticket = helpdesk.read("T-8")
        self.assertEqual(ticket["notes"], ["New evidence"])
        self.assertEqual(ticket["status"], "open")


class ReconciliationTests(unittest.TestCase):
    def test_classifications_distinguish_progress_from_a_conflict(self):
        helpdesk = Helpdesk()
        ticket = helpdesk.add("T-6")
        task = {"ticket_id": "T-6", "workflow": "refund", "refund_amount": 2500,
                "expected_version": ticket["version"]}
        self.assertEqual(classify(task, ticket), "not started")
        receipt = Payments().issue("T-6", 2500, step_key("T-6", 1))
        self.assertEqual(classify(task, ticket, receipt), "half-done")
        self.assertEqual(classify(task, ticket, {**receipt, "amount": 100}), "conflict")
        self.assertEqual(classify(task, ticket, {**receipt, "status": "reversed"}), "conflict")
        helpdesk.edit("T-6", "Another operator picked this up")
        self.assertEqual(classify(task, helpdesk.read("T-6"), receipt), "conflict")

    def test_review_takes_precedence_over_an_apparent_success(self):
        helpdesk = Helpdesk()
        ticket = helpdesk.add("T-6")
        task = {"ticket_id": "T-6", "workflow": "refund", "refund_amount": 2500,
                "expected_version": ticket["version"]}
        receipt = Payments().issue("T-6", 2500, step_key("T-6", 1))
        closed = helpdesk.close("T-6", ticket["version"], "Refunded", step_key("T-6", 2))
        self.assertEqual(classify(task, closed, receipt), "conflict")
        task["closure_confirmed"] = True
        self.assertEqual(classify(task, closed, receipt), "done")
        for flag in ("suspicious", "unknown"):
            with self.subTest(flag=flag):
                self.assertEqual(classify({**task, flag: True}, closed, receipt), flag)


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.demo = ContinuityDemo(Path(directory.name) / "demo.jsonl")

    def test_crash_during_a_write_leaves_an_unresolved_intent(self):
        demo = self.demo
        demo.add_task("T-6", "refund")
        demo.read("T-6")
        demo.refund("T-6")

        def interrupt(*args):
            events = demo.ledger.events("T-6")
            self.assertEqual(events[-1]["kind"], "intent")
            self.assertEqual(events[-1]["tool"], "close_ticket")
            raise SystemExit("synthetic interruption")

        with patch.object(demo.helpdesk, "close", side_effect=interrupt):
            with self.assertRaises(SystemExit):
                demo.close("T-6")
        self.assertEqual(demo.classifications()["T-6"], "unknown")
        self.assertEqual(demo.recover("T-6", approve=True), "manual review")
        self.assertEqual(demo.helpdesk.read("T-6")["status"], "open")

    def test_recovery_never_executes_a_policy_allow_without_review(self):
        demo = self.demo
        demo.add_task('T-7')
        demo._brokers['recovery']._policy = Policy((PolicyRule('close_ticket', Decision.ALLOW),))
        status, _ = demo.close('T-7', recovery=True, approve=True)
        self.assertEqual(status, 'blocked')
        self.assertEqual(demo.helpdesk.read('T-7')['status'], 'open')
        self.assertEqual(demo.ledger.events('T-7')[-1]['kind'], 'blocked')

    def test_compensation_requires_simulated_approval_and_is_audited(self):
        demo = self.demo
        demo.add_task('T-9', 'refund')
        demo.refund('T-9', 500)
        args = {'key': step_key('T-9', 1), 'reversal_key': step_key('T-9', 3)}
        self.assertEqual(demo.action('T-9', 'reverse_refund', args, recovery=True)[0], 'review')
        self.assertEqual(demo.payments.lookup(args['key'])['status'], 'issued')
        self.assertEqual(demo.action('T-9', 'reverse_refund', args, recovery=True, approve=True)[0], 'allowed')
        self.assertEqual(demo.payments.lookup(args['key'])['status'], 'reversed')
        events = demo.ledger.events('T-9')
        self.assertTrue(any(e['kind'] == 'reconcile_decision' and e['tool'] == 'reverse_refund' for e in events))

    def test_interruption_between_steps_recovers_only_the_missing_closure(self):
        demo = self.demo
        demo.add_task("T-6", "refund")
        demo.read("T-6")
        demo.refund("T-6")
        self.assertEqual(demo.classifications()["T-6"], "half-done")
        self.assertEqual(demo.recover("T-6"), "approval required")
        self.assertEqual(demo.close("T-6", recovery=True)[0], "review")
        self.assertEqual(demo.helpdesk.read("T-6")["status"], "open")
        self.assertEqual(demo.recover("T-6", approve=True), "applied")
        closed = demo.helpdesk.read("T-6")
        self.assertEqual(demo.recover("T-6", approve=True), "already done")
        self.assertEqual(demo.helpdesk.read("T-6"), closed)
        self.assertEqual(len(demo.payments.refunds), 1)

    def test_restrict_allows_reads_but_blocks_ticket_and_payment_writes(self):
        demo = self.demo
        demo.add_task("T-6", "refund")
        restricted = demo._brokers["restrict"]
        ticket = restricted.request("read_ticket", {"ticket_id": "T-6"})
        self.assertEqual(ticket.status, "allowed")
        close = {"ticket_id": "T-6", "expected_version": 1, "note": "Close", "key": "T-6:2"}
        issue = {"ticket_id": "T-6", "amount": 2500, "key": "T-6:1"}
        self.assertEqual(restricted.request("close_ticket", close).status, "blocked")
        self.assertEqual(restricted.request("issue_refund", issue).status, "blocked")
        self.assertEqual(demo.helpdesk.read("T-6"), ticket.result)
        self.assertFalse(demo.payments.refunds)

    def test_unknown_refund_blocks_even_approved_writes_until_checked(self):
        demo = self.demo
        demo.add_task("T-6", "refund")
        demo.payments.lose_next_response = True
        demo.refund("T-6")
        self.assertEqual(demo.classifications()["T-6"], "unknown")
        self.assertEqual(demo.recover("T-6", approve=True), "manual review")
        self.assertEqual(demo.helpdesk.read("T-6")["status"], "open")
        demo.inspect_refund("T-6")
        self.assertEqual(demo.classifications()["T-6"], "half-done")
        self.assertEqual(demo.recover("T-6", approve=True), "applied")
        self.assertEqual(len(demo.payments.refunds), 1)

    def test_unknown_refund_requires_matching_receipt_before_confirmation(self):
        demo = self.demo
        demo.add_task('T-mismatch', 'refund')
        demo.payments.lose_next_response = True
        self.assertEqual(demo.refund('T-mismatch', 250)[0], 'error')
        key = step_key('T-mismatch', 1)
        original = demo.payments.lookup(key)
        for changes in ({'amount': 999}, {'ticket_id': 'other'}, {'status': 'reversed'},
                        {'id': ''}, {'amount': True}):
            with self.subTest(changes=changes):
                altered = {**original, **changes}
                demo.payments.lookup = lambda _key, value=altered: value
                status, receipt = demo.inspect_refund('T-mismatch')
                self.assertEqual(status, 'allowed')
                self.assertEqual(receipt, altered)
                self.assertTrue(demo.tasks['T-mismatch']['unknown'])
                self.assertEqual(demo.tasks['T-mismatch']['unknown_tool'], 'issue_refund')
                self.assertEqual(demo.recover('T-mismatch', approve=True), 'manual review')
        demo.payments.lookup = lambda _key: original
        self.assertEqual(demo.inspect_refund('T-mismatch')[1], original)
        self.assertFalse(demo.tasks['T-mismatch']['unknown'])
        self.assertTrue(any(event['kind'] == 'receipt_mismatch' for event in demo.ledger.events('T-mismatch')))

    def test_stopped_refund_inspection_is_read_only_and_keeps_unknown(self):
        demo = self.demo
        demo.add_task('T-stop', 'refund')
        demo.payments.lose_next_response = True
        self.assertEqual(demo.refund('T-stop', 250)[0], 'error')
        self.assertEqual(demo.inspect_stopped_refund('T-stop'), ('blocked', None))
        demo._brokers['normal'].stop()
        self.assertEqual(demo.inspect_stopped_refund('T-stop'), ('blocked', None))
        demo.stop_work()
        status, receipt = demo.inspect_stopped_refund('T-stop')
        self.assertEqual(status, 'observed')
        self.assertEqual((receipt['ticket_id'], receipt['amount']), ('T-stop', 250))
        self.assertTrue(demo.tasks['T-stop']['unknown'])
        self.assertEqual(demo.tasks['T-stop']['unknown_tool'], 'issue_refund')
        self.assertEqual(demo.refund('T-stop', 250)[0], 'blocked')
        restricted = demo._brokers['restrict']
        self.assertEqual(restricted.request('issue_refund', {'ticket_id': 'other', 'amount': 5, 'key': 'x'}).status, 'blocked')
        self.assertEqual(len(demo.payments.refunds), 1)

    def test_stopped_refund_inspection_preserves_unknown_on_unavailable_or_mismatch(self):
        demo = self.demo
        demo.add_task('T-stop-unknown', 'refund')
        demo.payments.lose_next_response = True
        demo.refund('T-stop-unknown', 250)
        demo.stop_work()
        demo.payments.state = 'down'
        self.assertEqual(demo.inspect_stopped_refund('T-stop-unknown'), ('unknown', None))
        demo.payments.state = 'up'
        demo.payments.edit(step_key('T-stop-unknown', 1), 999)
        status, receipt = demo.inspect_stopped_refund('T-stop-unknown')
        self.assertEqual((status, receipt['amount']), ('mismatch', 999))
        self.assertTrue(demo.tasks['T-stop-unknown']['unknown'])
        self.assertEqual(demo.tasks['T-stop-unknown']['unknown_tool'], 'issue_refund')
        self.assertEqual(len(demo.payments.refunds), 1)
        demo.payments.lookup = lambda _key: None
        self.assertEqual(demo.inspect_stopped_refund('T-stop-unknown'), ('unknown', None))
        demo._brokers['restrict'].stop()
        self.assertEqual(demo.inspect_stopped_refund('T-stop-unknown'), ('unknown', None))
        self.assertTrue(demo.tasks['T-stop-unknown']['unknown'])

    def test_stopped_inspection_blocks_without_pending_refund(self):
        demo = self.demo
        demo.add_task('T-no-pending', 'refund')
        demo.stop_work()
        self.assertEqual(demo.inspect_stopped_refund('T-no-pending'), ('blocked', None))
        self.assertFalse(demo.payments.refunds)

    def test_unknown_refund_rejects_new_amount_without_changing_original_request(self):
        demo = self.demo
        demo.add_task('T-unresolved', 'refund')
        demo.payments.lose_next_response = True
        self.assertEqual(demo.refund('T-unresolved', 250)[0], 'error')
        self.assertEqual(demo.refund('T-unresolved', 999), ('blocked', None))
        self.assertEqual(demo.tasks['T-unresolved']['refund_amount'], 250)
        self.assertTrue(demo.tasks['T-unresolved']['unknown'])
        self.assertEqual(demo.payments.lookup(step_key('T-unresolved', 1))['amount'], 250)
        self.assertEqual(len(demo.payments.refunds), 1)
        self.assertEqual(demo.inspect_refund('T-unresolved')[0], 'allowed')
        self.assertFalse(demo.tasks['T-unresolved']['unknown'])

    def test_stopped_broker_does_not_record_new_refund_amount(self):
        demo = self.demo
        demo.add_task('T-stopped', 'refund')
        demo._brokers['normal'].stop()
        self.assertEqual(demo.refund('T-stopped', 999), ('blocked', None))
        self.assertIsNone(demo.tasks['T-stopped']['refund_amount'])
        self.assertFalse(demo.payments.refunds)

    def test_confirmed_refund_rejects_different_amount_without_overwriting(self):
        demo = self.demo
        demo.add_task('T-confirmed', 'refund')
        self.assertEqual(demo.refund('T-confirmed', 250)[0], 'allowed')
        self.assertEqual(demo.refund('T-confirmed', 999), ('blocked', None))
        self.assertEqual(demo.tasks['T-confirmed']['refund_amount'], 250)
        self.assertFalse(demo.tasks['T-confirmed']['unknown'])
        self.assertEqual(len(demo.payments.refunds), 1)

    def test_generic_refund_dispatch_is_blocked_before_and_during_uncertainty(self):
        demo = self.demo
        demo.add_task('T-generic', 'refund')
        forged = {'ticket_id': 'T-generic', 'amount': 999, 'key': 'alternate'}
        self.assertEqual(demo.action('T-generic', 'issue_refund', forged), ('blocked', None))
        self.assertFalse(demo.payments.refunds)
        demo.payments.lose_next_response = True
        self.assertEqual(demo.refund('T-generic', 250)[0], 'error')
        self.assertEqual(demo.action('T-generic', 'issue_refund', forged), ('blocked', None))
        self.assertEqual(demo.tasks['T-generic']['refund_amount'], 250)
        self.assertTrue(demo.tasks['T-generic']['unknown'])
        self.assertEqual(len(demo.payments.refunds), 1)

    def test_refunds_require_refund_workflow_and_positive_integer_amount(self):
        demo = self.demo
        demo.add_task('T-reply', 'reply')
        demo.add_task('T-invalid-amount', 'refund')
        self.assertEqual(demo.refund('T-reply', 250), ('blocked', None))
        for amount in (0, -1, True, 1.5):
            with self.subTest(amount=amount):
                self.assertEqual(demo.refund('T-invalid-amount', amount), ('blocked', None))
        self.assertFalse(demo.tasks['T-invalid-amount']['unknown'])
        self.assertIsNone(demo.tasks['T-invalid-amount']['refund_amount'])
        self.assertFalse(demo.payments.refunds)

    def test_generic_writes_are_blocked_while_outcome_is_unknown(self):
        demo = self.demo
        demo.add_task('T-unknown-write', 'refund')
        demo.payments.lose_next_response = True
        self.assertEqual(demo.refund('T-unknown-write', 250)[0], 'error')
        self.assertEqual(demo.close('T-unknown-write')[0], 'blocked')
        self.assertEqual(demo.close('T-unknown-write', recovery=True, approve=True)[0], 'blocked')
        reverse = {'key': step_key('T-unknown-write', 1), 'reversal_key': 'reverse'}
        self.assertEqual(demo.action('T-unknown-write', 'reverse_refund', reverse,
                                     recovery=True, approve=True)[0], 'blocked')
        self.assertTrue(demo.tasks['T-unknown-write']['unknown'])
        self.assertEqual(demo.helpdesk.read('T-unknown-write')['status'], 'open')
        self.assertEqual(demo.payments.lookup(step_key('T-unknown-write', 1))['status'], 'issued')

    def test_generic_writes_cannot_be_attributed_to_a_different_task(self):
        demo = self.demo
        demo.add_task('T-clean', 'refund')
        demo.add_task('T-target', 'refund')
        demo.payments.lose_next_response = True
        self.assertEqual(demo.refund('T-target', 250)[0], 'error')
        close_args = {'ticket_id': 'T-target', 'expected_version': 1, 'note': 'close', 'key': 'x'}
        self.assertEqual(demo.action('T-clean', 'close_ticket', close_args), ('blocked', None))
        reverse_args = {'key': step_key('T-target', 1), 'reversal_key': 'reverse'}
        self.assertEqual(demo.action('T-clean', 'reverse_refund', reverse_args,
                                     recovery=True, approve=True), ('blocked', None))
        self.assertEqual(demo.helpdesk.read('T-target')['status'], 'open')
        self.assertEqual(demo.payments.lookup(step_key('T-target', 1))['status'], 'issued')
        self.assertTrue(demo.tasks['T-target']['unknown'])

    def test_global_stop_denies_all_managed_writes_and_allows_observation(self):
        demo = self.demo
        demo.add_task('T-global', 'refund')
        demo.payments.lose_next_response = True
        self.assertEqual(demo.refund('T-global', 250)[0], 'error')
        self.assertEqual(demo.observe_stopped_task('T-global'), {'status': 'blocked'})
        demo.stop_work()
        demo.stop_work()
        self.assertTrue(demo._brokers['normal'].stopped)
        self.assertTrue(demo._brokers['recovery'].stopped)
        self.assertEqual(demo._brokers['recovery'].request('issue_refund',
                         {'ticket_id': 'other', 'amount': 5, 'key': 'x'}).status, 'blocked')
        self.assertEqual(demo._brokers['restrict'].request('issue_refund',
                         {'ticket_id': 'other', 'amount': 5, 'key': 'x'}).status, 'blocked')
        self.assertEqual(demo.refund('T-global', 250), ('blocked', None))
        self.assertEqual(demo.close('T-global', recovery=True, approve=True), ('blocked', None))
        self.assertEqual(demo.recover('T-global', approve=True), 'manual review')
        view = demo.observe_stopped_task('T-global')
        self.assertEqual(view['status'], 'observed')
        self.assertEqual(view['refund_observation'], 'observed')
        self.assertTrue(view['outcome_unknown'])
        self.assertTrue(demo.tasks['T-global']['unknown'])
        self.assertEqual(demo.helpdesk.read('T-global')['status'], 'open')
        self.assertEqual(len(demo.payments.refunds), 1)

    def test_global_stop_observation_fails_closed_for_unavailable_data(self):
        demo = self.demo
        demo.add_task('T-global-down', 'refund')
        demo.payments.lose_next_response = True
        demo.refund('T-global-down', 250)
        demo.stop_work()
        demo.payments.state = 'down'
        view = demo.observe_stopped_task('T-global-down')
        self.assertEqual(view['refund_observation'], 'unknown')
        self.assertTrue(view['outcome_unknown'])
        demo.payments.state = 'up'
        demo.payments.edit(step_key('T-global-down', 1), 999)
        self.assertEqual(demo.observe_stopped_task('T-global-down')['refund_observation'], 'mismatch')
        self.assertTrue(demo.tasks['T-global-down']['unknown'])
        demo._brokers['restrict'].stop()
        self.assertEqual(demo.observe_stopped_task('T-global-down'),
                         {'status': 'unknown', 'reason': 'ticket_unavailable'})
        self.assertTrue(demo.tasks['T-global-down']['unknown'])
        # A separate fresh demo tests an unavailable helpdesk independently.
        other = ContinuityDemo(demo.ledger.audit.path.parent / 'global-other.jsonl')
        other.add_task('T-other', 'refund')
        other.stop_work()
        other.helpdesk.state = 'down'
        self.assertEqual(other.observe_stopped_task('T-other'),
                         {'status': 'unknown', 'reason': 'ticket_unavailable'})

    def test_global_stop_waits_for_inflight_and_preserves_unknown(self):
        demo = self.demo
        demo.add_task('T-global-late', 'refund')
        entered, release, stop_done = (threading.Event() for _ in range(3))
        original = demo.payments.issue
        results = []

        def slow_issue(ticket_id, amount, key):
            entered.set()
            if not release.wait(5):
                raise TimeoutError('test timed out')
            return original(ticket_id, amount, key)

        demo.payments.issue = slow_issue
        demo.payments.lose_next_response = True
        worker = threading.Thread(target=lambda: results.append(demo.refund('T-global-late', 250)))
        stopper = threading.Thread(target=lambda: (demo.stop_work(), stop_done.set()))
        queued_results = []
        queued = threading.Thread(target=lambda: queued_results.append(
            demo.action('T-global-late', 'issue_refund', {'ticket_id': 'other', 'amount': 50, 'key': 'other'})))
        worker.start()
        try:
            self.assertTrue(entered.wait(5))
            stopper.start()
            self.assertTrue(demo._stop_requested.wait(5))
            queued.start()
            self.assertFalse(stop_done.wait(0.2))
        finally:
            release.set()
            worker.join(5)
            if stopper.ident is not None:
                stopper.join(5)
            if queued.ident is not None:
                queued.join(5)
        self.assertFalse(worker.is_alive())
        self.assertFalse(stopper.is_alive())
        self.assertFalse(queued.is_alive())
        self.assertTrue(stop_done.is_set())
        self.assertEqual(results, [('error', None)])
        self.assertEqual(queued_results, [('blocked', None)])
        self.assertEqual(demo.observe_stopped_task('T-global-late')['refund_observation'], 'observed')
        self.assertTrue(demo.tasks['T-global-late']['unknown'])
        self.assertEqual(demo.recover('T-global-late', approve=True), 'manual review')
        self.assertEqual(len(demo.payments.refunds), 1)

    def test_staged_reply_needs_explicit_conflict_choice_and_approval(self):
        demo = self.demo
        demo.add_task("T-7")
        demo.helpdesk.state = "down"
        demo.handoff("T-7", human_resolved=True)
        item = demo.queue.items["T-7"]
        self.assertEqual((item.ticket_id, item.workflow, item.expected_version), ("T-7", "reply", 1))
        self.assertTrue(item.resolved)
        demo.helpdesk.edit("T-7", "Independent note")
        demo.helpdesk.state = "up"
        self.assertEqual(demo.recover("T-7", approve=True), "manual review")
        self.assertEqual(demo.recover("T-7", conflict_choice=True), "approval required")
        self.assertEqual(demo.helpdesk.read("T-7")["notes"], ["Independent note"])
        reviewed = demo.read('T-7')
        demo.helpdesk.edit('T-7', 'Later independent edit')
        self.assertEqual(demo.recover('T-7', approve=True, conflict_choice=True, reviewed_ticket=reviewed), 'manual review')
        self.assertEqual(demo.helpdesk.read('T-7')['status'], 'open')
        reviewed = demo.read('T-7')
        self.assertEqual(demo.recover("T-7", approve=True, conflict_choice=True, reviewed_ticket=reviewed), "applied")
        ticket = demo.helpdesk.read("T-7")
        self.assertEqual(ticket["status"], "closed")
        self.assertIn("Independent note", ticket["notes"])
        events = demo.ledger.events("T-7")
        self.assertIn("human_action", [event["kind"] for event in events])
        decisions = [event for event in events if event["kind"] == "reconcile_decision"]
        self.assertTrue(any(event["decision"] == "approved" and event["operator"] for event in decisions))


class DemoTests(unittest.TestCase):
    def test_support_shift_recovers_every_ticket_once(self):
        result = run_demo()
        before, after = result["counts_before"], result["counts_after"]
        self.assertEqual(sum(before.values()), 12)
        self.assertEqual(before["done"], 5)
        self.assertEqual(before["conflict"], 1)
        self.assertEqual(before["half-done"], 3)
        self.assertEqual(before["not started"], 3)
        self.assertEqual(sum(after.values()), 12)
        self.assertEqual(after["done"], 12)
        self.assertEqual([refund["ticket_id"] for refund in result["refunds"]], ["T06"])
        events = result["audit_events"]
        handed_off = [event["task_id"] for event in events if event["kind"] == "handed_off"]
        self.assertCountEqual(handed_off, [f"T{index:02}" for index in range(6, 13)])
        prepared = [event["task_id"] for event in events if event["kind"] == "human_action"]
        self.assertCountEqual(prepared, ["T07", "T08", "T09"])
        self.assertTrue(result["ledger_verified"])
        self.assertTrue(result["idempotent"])
        self.assertTrue(result["conflict_approved"])
        self.assertTrue(result["restricted_write_blocked"])
        self.assertTrue(result["unknown_checked"])
        self.assertTrue(result["suspicious_found"])
