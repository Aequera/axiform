"""Small local CLI for the synthetic continuity-state prototype."""
import argparse
import json
import sqlite3
import sys
from pathlib import Path
from .store import Store
from .review import render


def main():
    parser = argparse.ArgumentParser(description='Local continuity journal (synthetic data only; no real integrations)')
    parser.add_argument('--db', required=True, help='path to local SQLite database')
    commands = parser.add_subparsers(dest='command', required=True)
    create = commands.add_parser('create-task')
    create.add_argument('task'); create.add_argument('workflow'); create.add_argument('steps', nargs='+')
    begin = commands.add_parser('begin-step')
    begin.add_argument('task'); begin.add_argument('step'); begin.add_argument('key')
    outcome = commands.add_parser('record-outcome', help='record a simulated observation; this does not verify an external service')
    outcome.add_argument('task'); outcome.add_argument('step'); outcome.add_argument('outcome', choices=['confirmed', 'unknown'])
    incident = commands.add_parser('declare-incident')
    incident.add_argument('incident'); incident.add_argument('dependency')
    queue = commands.add_parser('handoff')
    queue.add_argument('task'); queue.add_argument('incident')
    end = commands.add_parser('end-incident'); end.add_argument('incident')
    resolve = commands.add_parser('resolve-handoff'); resolve.add_argument('task')
    commands.add_parser('status')
    commands.add_parser('review', help='show a read-only operator view')
    simulate = commands.add_parser('simulate-refund', help='run a synthetic interrupted refund')
    simulate.add_argument('task'); simulate.add_argument('incident')
    args = parser.parse_args()
    try:
        if args.command == 'review' and not Path(args.db).exists():
            raise ValueError('database does not exist; review cannot create it')
        with Store(args.db) as store:
            if args.command == 'create-task':
                store.create_task(args.task, args.workflow, args.steps)
            elif args.command == 'begin-step':
                store.begin_step(args.task, args.step, args.key)
            elif args.command == 'record-outcome':
                store.record_outcome(args.task, args.step, args.outcome)
            elif args.command == 'declare-incident':
                store.declare_incident(args.incident, args.dependency)
            elif args.command == 'handoff':
                store.handoff(args.task, args.incident)
            elif args.command == 'end-incident':
                store.end_incident(args.incident)
            elif args.command == 'resolve-handoff':
                store.resolve_handoff(args.task)
            elif args.command == 'simulate-refund':
                from .workflow import SyntheticWorkflow
                from axiform_continuity.services import Helpdesk, Payments
                helpdesk, payments = Helpdesk(), Payments()
                workflow = SyntheticWorkflow(store, helpdesk, payments)
                workflow.create(args.task)
                if workflow.run_next(args.task) != 'confirmed':
                    raise RuntimeError('synthetic ticket read failed')
                payments.lose_next_response = True
                if workflow.run_next(args.task) != 'manual review':
                    raise RuntimeError('simulated lost refund response was not held')
                workflow.incident(args.task, args.incident)
            snapshot = store.snapshot()
            print(render(snapshot) if args.command in ('review', 'simulate-refund') else json.dumps(snapshot, indent=2))
    except (ValueError, RuntimeError, OSError, sqlite3.Error) as exc:
        print(f'Continuity journal error: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
