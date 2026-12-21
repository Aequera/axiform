"""Synthetic controlled in-flight request trial. Not a real provider implementation."""
import threading

from comparison_fixture import Action, FakeProvider, read_effects


class DeduplicatingFixture:
    """Toy provider guarantee: one key reserves one exact action indefinitely.

    Real providers have different scopes and retention periods. This fixture
    intentionally does not model expiry, process failure or network partitions.
    """
    def __init__(self, provider):
        self.provider = provider
        self.lock = threading.Lock()
        self.entries = {}

    def apply(self, action, key, *, entered=None, release=None, joined=None):
        with self.lock:
            existing = self.entries.get(key)
            if existing is None:
                event = threading.Event()
                existing = {'action': action, 'event': event, 'result': None, 'error': None}
                self.entries[key] = existing
                owner = True
            else:
                if existing['action'] != action:
                    raise ValueError('key already belongs to a different action')
                owner = False
                if joined:
                    joined.set()
        if not owner:
            if not existing['event'].wait(5):
                raise TimeoutError('pending fixture did not finish')
            if existing['error']:
                raise RuntimeError('owner failed') from existing['error']
            return existing['result']
        try:
            if entered:
                entered.set()
            if release and not release.wait(5):
                raise TimeoutError('fixture release timeout')
            existing['result'] = self.provider.apply(action)
            return existing['result']
        except Exception as exc:
            existing['error'] = exc
            raise
        finally:
            existing['event'].set()


def run_trial(database, action, policy):
    """Return ordered observations for blind retry, hold, or fake idempotency."""
    if not isinstance(action, Action) or policy not in ('blind', 'hold', 'idempotent'):
        raise ValueError('invalid synthetic trial')
    provider = FakeProvider(database)
    dedup = DeduplicatingFixture(provider)
    entered, release, retry_started = (threading.Event() for _ in range(3))
    failures, results, events = [], [], []

    def original():
        try:
            if policy == 'idempotent':
                result = dedup.apply(action, 'operation-key', entered=entered, release=release)
            else:
                entered.set()
                if not release.wait(5):
                    raise TimeoutError('original fixture timeout')
                result = provider.apply(action)
            results.append(result)
        except Exception as exc:
            failures.append(repr(exc))

    def retry():
        try:
            if policy == 'idempotent':
                result = dedup.apply(action, 'operation-key', joined=retry_started)
            else:
                retry_started.set()
                result = provider.apply(action)
            results.append(result)
        except Exception as exc:
            failures.append(repr(exc))

    first = threading.Thread(target=original)
    second = None
    first.start()
    try:
        if not entered.wait(5):
            raise TimeoutError('original was not accepted')
        events.append('original_accepted_not_committed')
        found = read_effects(database)
        events.append('lookup_empty' if not found else 'lookup_present')
        if policy != 'hold':
            second = threading.Thread(target=retry)
            second.start()
            if not retry_started.wait(5):
                raise TimeoutError('retry did not reach fixture')
            if policy == 'blind':
                second.join(5)
                if second.is_alive():
                    raise TimeoutError('blind retry did not finish')
                events.append('retry_committed_before_original')
            else:
                events.append('retry_joined_original')
    finally:
        release.set()
        first.join(5)
        if second is not None:
            second.join(5)
    if first.is_alive() or (second is not None and second.is_alive()) or failures:
        raise RuntimeError(f'fixture failure: {failures}')
    effects = read_effects(database)
    events.append('original_finished')
    return {'policy': policy, 'events': events, 'result_ids': sorted(results),
            'effect_count': len(effects), 'effects': effects}
