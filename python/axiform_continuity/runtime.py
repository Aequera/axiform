"""Brokered, single-process continuity workflow for synthetic services."""
from __future__ import annotations

import secrets
import threading
from axiform_oversight.approvals import ApprovalAuthority
from axiform_oversight.broker import ToolBroker
from axiform_oversight.policy import Action, Decision, Policy, PolicyRule
from .handoff import Handoff, HandoffQueue
from .ledger import Ledger
from .registry import step_key
from .reconcile import classify, counts
from .services import Helpdesk, Payments


class ContinuityDemo:
    def __init__(self, path):
        self.ledger = Ledger(path, secrets.token_bytes(32))
        self.helpdesk, self.payments = Helpdesk(), Payments()
        self.queue = HandoffQueue()
        self.tasks = {}
        self._coordination_lock = threading.RLock()
        self._stop_requested = threading.Event()
        self._stop_complete = False
        self.approvals = ApprovalAuthority(secrets.token_bytes(32), lambda name, credential: name == 'demo-operator' and credential == 'simulated')
        self._brokers = {mode: self._broker(mode) for mode in ('normal', 'restrict', 'recovery')}

    def _broker(self, mode):
        read = ('read_ticket', 'lookup_refund')
        write = ('issue_refund', 'close_ticket', 'reverse_refund')
        rules = [PolicyRule(tool, Decision.ALLOW) for tool in read]
        if mode != 'restrict':
            rules.extend(PolicyRule(tool, Decision.REVIEW if mode == 'recovery' else Decision.ALLOW) for tool in write)
        broker = ToolBroker(Policy(tuple(rules)), self.ledger.audit, self.approvals)
        broker.register_tool('read_ticket', lambda a: self.helpdesk.read(a['ticket_id']))
        broker.register_tool('lookup_refund', lambda a: self.payments.lookup(a['key']))
        broker.register_tool('issue_refund', lambda a: self.payments.issue(a['ticket_id'], a['amount'], a['key']))
        broker.register_tool('close_ticket', lambda a: self.helpdesk.close(a['ticket_id'], a['expected_version'], a['note'], a['key']))
        broker.register_tool('reverse_refund', lambda a: self.payments.reverse(a['key'], a['reversal_key']))
        return broker

    def add_task(self, task_id, workflow='reply'):
        if task_id in self.tasks:
            raise ValueError('duplicate task')
        ticket = self.helpdesk.add(task_id)  # fixture setup, not an agent action
        self.tasks[task_id] = {'task_id': task_id, 'ticket_id': task_id, 'workflow': workflow,
                               'expected_version': ticket['version'], 'human_resolved': False, 'unknown': False,
                               'suspicious': False, 'closure_confirmed': False, 'refund_amount': None,
                               'unknown_tool': None}
        self.ledger.record('registered', task_id, workflow=workflow, version=ticket['version'])
        return self.tasks[task_id]

    def action(self, task_id, tool, args, *, recovery=False, approve=False):
        """Write intent first. Broker errors are unknown, never a safe-to-retry claim."""
        with self._coordination_lock:
            if self._stop_requested.is_set():
                return 'blocked', None
            # Refunds must use the task-bound wrapper so that their outcome and
            # requested amount are recorded together. Generic writes must not
            # proceed while the task has an unresolved outcome.
            if tool == 'issue_refund':
                self.ledger.record('blocked', task_id, tool=tool, reason='use_refund_wrapper')
                return 'blocked', None
            if tool == 'reverse_refund' and self.tasks[task_id]['workflow'] != 'refund':
                self.ledger.record('blocked', task_id, tool=tool, reason='wrong_workflow')
                return 'blocked', None
            if tool in ('close_ticket', 'reverse_refund') and (
                not isinstance(args, dict)
                or (tool == 'close_ticket' and args.get('ticket_id') != task_id)
                or (tool == 'reverse_refund' and args.get('key') != step_key(task_id, 1))
            ):
                self.ledger.record('blocked', task_id, tool=tool, reason='task_binding_mismatch')
                return 'blocked', None
            if tool in ('close_ticket', 'reverse_refund') and self.tasks[task_id]['unknown']:
                self.ledger.record('blocked', task_id, tool=tool, reason='unresolved_outcome')
                return 'blocked', None
            return self._action(task_id, tool, args, recovery=recovery, approve=approve)

    def _action(self, task_id, tool, args, *, recovery=False, approve=False):
        broker = self._brokers['recovery' if recovery else 'normal']
        if recovery:
            if not approve:
                self.ledger.record('approval_required', task_id, tool=tool)
                return 'review', None
        self.ledger.record('intent', task_id, tool=tool, arguments=args)
        if recovery:
            action = Action(tool, args)
            # request() executes ALLOW rules immediately, so inspect the policy
            # before calling it. Recovery writes must always require review.
            if broker._policy.evaluate(action) is not Decision.REVIEW:
                self.ledger.record('blocked', task_id, tool=tool, reason='recovery_requires_review')
                return 'blocked', None
            if broker.request(tool, args).status != 'review':
                self.ledger.record('blocked', task_id, tool=tool, reason='recovery_requires_review')
                return 'blocked', None
            token = self.approvals.issue(action, 'demo-operator', 'simulated', session_id=broker.session_id, policy_version=broker.policy_version)
            self.ledger.record('reconcile_decision', task_id, tool=tool, decision='approved', operator='demo-operator')
            result = broker.approve_and_execute(token, action)
        else:
            result = broker.request(tool, args)
        kind = 'confirmed' if result.status == 'allowed' else ('unknown' if result.status == 'error' else 'blocked')
        self.ledger.record(kind, task_id, tool=tool, key=args.get('key', ''))
        if tool == 'close_ticket':
            if result.status == 'allowed':
                self.tasks[task_id]['closure_confirmed'] = True
            elif result.status == 'error':
                self.tasks[task_id]['unknown'] = True
                self.tasks[task_id]['unknown_tool'] = tool
        return result.status, result.result

    def read(self, task_id):
        status, ticket = self.action(task_id, 'read_ticket', {'ticket_id': task_id})
        if status != 'allowed':
            raise RuntimeError('cannot read simulated ticket')
        return ticket

    def refund(self, task_id, amount=2500):
        with self._coordination_lock:
            return self._refund(task_id, amount)

    def _refund(self, task_id, amount):
        task = self.tasks[task_id]
        if task['workflow'] != 'refund' or type(amount) is not int or amount <= 0:
            self.ledger.record('blocked', task_id, tool='issue_refund', reason='invalid_refund_request')
            return 'blocked', None
        if task['unknown']:
            self.ledger.record('blocked', task_id, tool='issue_refund', reason='unresolved_outcome')
            return 'blocked', None
        if task['refund_amount'] is not None and amount != task['refund_amount']:
            self.ledger.record('blocked', task_id, tool='issue_refund', reason='request_amount_changed')
            return 'blocked', None
        args = {'ticket_id': task_id, 'amount': amount, 'key': step_key(task_id, 1)}
        if self._stop_requested.is_set():
            return 'blocked', None
        status, result = self._action(task_id, 'issue_refund', args)
        if status in ('allowed', 'error'):
            task['refund_amount'] = amount
        if status == 'error':
            task['unknown'] = True
            task['unknown_tool'] = 'issue_refund'
        return status, result

    @staticmethod
    def _receipt_matches(task, receipt):
        return (isinstance(receipt, dict)
                and isinstance(receipt.get('id'), str) and bool(receipt['id'])
                and receipt.get('ticket_id') == task['ticket_id']
                and type(receipt.get('amount')) is int and receipt['amount'] == task['refund_amount']
                and receipt.get('status') == 'issued')

    def inspect_refund(self, task_id):
        with self._coordination_lock:
            return self._inspect_refund(task_id)

    def _inspect_refund(self, task_id):
        status, receipt = self.action(task_id, 'lookup_refund', {'key': step_key(task_id, 1)})
        if status == 'allowed' and receipt is not None and self.tasks[task_id]['unknown_tool'] == 'issue_refund':
            task = self.tasks[task_id]
            if self._receipt_matches(task, receipt):
                task['unknown'] = False
                task['unknown_tool'] = None
                self.ledger.record('confirmed', task_id, tool='issue_refund', key=step_key(task_id, 1), source='receipt lookup')
            else:
                self.ledger.record('receipt_mismatch', task_id, tool='issue_refund', key=step_key(task_id, 1))
        return status, receipt

    def inspect_stopped_refund(self, task_id):
        """Observe a pending synthetic refund after coordinated stop; never clear unknown.

        A matching local fixture receipt is evidence only, not a verified remote
        outcome. This method does not resume the workflow or approve writes.
        """
        with self._coordination_lock:
            task = self.tasks[task_id]
            if (not self._stop_complete or not task['unknown']
                    or task['unknown_tool'] != 'issue_refund'):
                return 'blocked', None
            result = self._brokers['restrict'].request('lookup_refund', {'key': step_key(task_id, 1)})
            if result.status != 'allowed' or result.result is None:
                self.ledger.record('stopped_refund_observation', task_id, outcome='unknown')
                return 'unknown', None
            if not self._receipt_matches(task, result.result):
                self.ledger.record('stopped_refund_observation', task_id, outcome='mismatch')
                return 'mismatch', result.result
            self.ledger.record('stopped_refund_observation', task_id, outcome='observed')
            return 'observed', result.result

    def stop_work(self):
        """Stop demo-managed effectful brokers; wait for already-running actions.

        The restricted read broker remains available for observation. This is
        single-process coordination, not cancellation of remote side effects.
        """
        self._stop_requested.set()
        with self._coordination_lock:
            if self._stop_complete:
                return
            self._brokers['normal'].stop()
            self._brokers['recovery'].stop()
            self._stop_complete = True

    def observe_stopped_task(self, task_id):
        """Read a task after stop without authorizing or resuming any action."""
        with self._coordination_lock:
            if not self._stop_complete:
                return {'status': 'blocked'}
            task = self.tasks[task_id]
            ticket_result = self._brokers['restrict'].request('read_ticket', {'ticket_id': task_id})
            if ticket_result.status != 'allowed':
                return {'status': 'unknown', 'reason': 'ticket_unavailable'}
            result = {'status': 'observed', 'ticket': ticket_result.result,
                      'outcome_unknown': task['unknown'], 'unknown_tool': task['unknown_tool']}
            if task['workflow'] == 'refund' and task['unknown'] and task['unknown_tool'] == 'issue_refund':
                refund_status, receipt = self.inspect_stopped_refund(task_id)
                result.update(refund_observation=refund_status, refund=receipt)
            return result

    def close(self, task_id, *, recovery=False, approve=False, version=None):
        task = self.tasks[task_id]
        args = {'ticket_id': task_id, 'expected_version': task['expected_version'] if version is None else version,
                'note': 'Synthetic support response', 'key': step_key(task_id, 2 if task['workflow'] == 'refund' else 1)}
        return self.action(task_id, 'close_ticket', args, recovery=recovery, approve=approve)

    def handoff(self, task_id, *, human_resolved=False):
        task = self.tasks[task_id]
        self.queue.add(Handoff(task_id, task['workflow'], task_id, task['expected_version'], human_resolved))
        task['human_resolved'] = human_resolved
        self.ledger.record('handed_off', task_id, workflow=task['workflow'])
        if human_resolved:
            self.ledger.record('human_action', task_id, action='prepared synthetic response')

    def classifications(self):
        results = {}
        for task_id, task in self.tasks.items():
            ticket = self.read(task_id)
            pending = {}
            for event in self.ledger.events(task_id):
                tool = event.get('tool')
                if tool not in ('issue_refund', 'close_ticket', 'reverse_refund'):
                    continue
                if event['kind'] == 'intent':
                    pending[tool] = True
                elif event['kind'] in ('confirmed', 'unknown', 'blocked'):
                    pending.pop(tool, None)
            if pending:
                task['unknown'] = True
                task['unknown_tool'] = next(iter(pending))
            refund = None
            if task['workflow'] == 'refund':
                status, refund = self.action(task_id, 'lookup_refund', {'key': step_key(task_id, 1)})
                if status != 'allowed':
                    task['unknown'] = True
            results[task_id] = classify(task, ticket, refund)
        return results

    def recover(self, task_id, *, approve=False, conflict_choice=False, reviewed_ticket=None):
        with self._coordination_lock:
            if self._stop_requested.is_set():
                return 'manual review'
            return self._recover(task_id, approve=approve, conflict_choice=conflict_choice, reviewed_ticket=reviewed_ticket)

    def _recover(self, task_id, *, approve=False, conflict_choice=False, reviewed_ticket=None):
        task = self.tasks[task_id]
        state = self.classifications()[task_id]
        if state == 'done':
            return 'already done'
        if state in ('unknown', 'suspicious') or (state == 'conflict' and not conflict_choice):
            return 'manual review'
        if not approve:
            return 'approval required'
        if task['workflow'] == 'refund':
            status, receipt = self.action(task_id, 'lookup_refund', {'key': step_key(task_id, 1)})
            if (status != 'allowed' or receipt is None or receipt.get('status') != 'issued'
                    or receipt.get('ticket_id') != task_id or receipt.get('amount') != task['refund_amount']):
                return 'manual review'
        if state == 'conflict':
            # The simulated operator must approve the specific ticket snapshot.
            # The adapter checks its version again atomically at close time.
            current = self.read(task_id)
            if reviewed_ticket is None or reviewed_ticket != current:
                self.ledger.record('review_required', task_id, reason='ticket_snapshot_changed_or_missing')
                return 'manual review'
            version = reviewed_ticket['version']
        else:
            version = task['expected_version']
        status, _ = self.close(task_id, recovery=True, approve=True, version=version)
        return 'applied' if status == 'allowed' else 'manual review'
