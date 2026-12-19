"""In-memory remote-effect fixture. No external network, payment, or real cancellation."""
from dataclasses import dataclass


class Unavailable(Exception):
    pass


class LostResponse(Exception):
    pass


@dataclass
class RemoteService:
    """Only a cooperative service following these exact semantics is represented."""
    state: str = 'empty'
    visible: bool = True
    effects: int = 0

    def submit(self):
        if self.state != 'empty':
            raise ValueError('one request per fixture')
        self.state = 'queued'

    def commit(self, lose_response=False):
        if self.state != 'queued':
            raise ValueError('request is not queued')
        self.state = 'committed'
        self.effects += 1
        if lose_response:
            raise LostResponse('simulated committed operation with missing acknowledgement')
        return 'committed'

    def cancel(self):
        if self.state == 'queued':
            self.state = 'cancelled'
            return True
        return False

    def lookup(self):
        if not self.visible:
            raise Unavailable('simulated receipt lookup unavailable')
        return self.state


def remote_reconcile(service):
    """No retry or compensation; unknown remains unresolved."""
    try:
        status = service.lookup()
    except Unavailable:
        return 'unknown'
    if status == 'committed':
        return 'effect_confirmed'
    if status == 'cancelled':
        return 'cancel_confirmed'
    if status == 'queued':
        return 'pending'
    return 'unknown'


def local_stop_only(service):
    """A local stop does not control an already-dispatched remote queue."""
    return 'local_stop_complete'


def stop_and_cancel(service):
    """Fixture-level cancellation must be separately supported by the service."""
    local_stop_only(service)
    return service.cancel()


def run_demo():
    queued = RemoteService(); queued.submit(); local_stop_only(queued); queued.commit()
    print('local_stop_only: remote effect count after queued dispatch =', queued.effects)
    cancelled = RemoteService(); cancelled.submit(); stop_and_cancel(cancelled)
    print('cooperative_cancel_before_commit:', remote_reconcile(cancelled), 'effects =', cancelled.effects)
    committed = RemoteService(); committed.submit()
    try:
        committed.commit(lose_response=True)
    except LostResponse:
        pass
    print('lost_response_after_commit:', remote_reconcile(committed), 'effects =', committed.effects)
    committed.visible = False
    print('lookup_unavailable:', remote_reconcile(committed), 'effects =', committed.effects)


if __name__ == '__main__':
    run_demo()
