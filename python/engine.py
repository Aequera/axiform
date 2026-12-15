"""Local demonstration of deny-by-default agent mediation; not a sandbox."""
import hashlib, json, time, secrets
from pathlib import Path

class Engine:
    def __init__(self):
        self.stopped = False
        self.pending = {}
        self.audit = []
        self.tools = {'calculate_sum': lambda a: sum(a['numbers']), 'write_note': lambda a: a['text']}

    def log(self, action, decision):
        record = {'time': time.time(), 'action': action, 'decision': decision,
                  'previous': self.audit[-1]['hash'] if self.audit else 'genesis'}
        record['hash'] = hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()
        self.audit.append(record)

    def stop(self):
        self.stopped = True
        self.pending.clear()
        self.log('shutdown', 'blocked')

    def request(self, tool, args):
        if self.stopped or tool not in self.tools or not isinstance(args, dict):
            self.log(tool, 'blocked'); return {'status': 'blocked'}
        if tool == 'calculate_sum':
            nums = args.get('numbers')
            if set(args) != {'numbers'} or not isinstance(nums, list) or len(nums)>100 or any(type(n) is not int or abs(n)>10**9 for n in nums):
                self.log(tool, 'blocked'); return {'status': 'blocked'}
            self.log(tool, 'allowed'); return {'status': 'allowed', 'result': self.tools[tool](args)}
        if set(args) != {'text'} or not isinstance(args['text'], str) or len(args['text'])>1000:
            self.log(tool, 'blocked'); return {'status': 'blocked'}
        token = secrets.token_urlsafe(24)
        self.pending[token] = (tool, json.loads(json.dumps(args)), time.monotonic()+60)
        self.log(tool, 'review'); return {'status': 'review', 'token': token}

    def approve(self, token):
        # Trusted operator only. Never expose this method as an agent tool.
        item = self.pending.pop(token, None)
        if self.stopped or item is None or time.monotonic()>item[2]:
            self.log('approval', 'blocked'); return {'status': 'blocked'}
        tool, args, _ = item
        self.log(tool, 'approved'); return {'status': 'allowed', 'result': self.tools[tool](args)}

if __name__ == '__main__':
    e = Engine()
    print(e.request('calculate_sum', {'numbers':[2,3]}))
    print(e.request('shell', {'command':'anything'}))
    r = e.request('write_note', {'text':'Example note (simulated only)'})
    print('Pending note:', e.pending[r['token']][1])
    if input('Approve note? [y/N] ').lower() == 'y': print(e.approve(r['token']))
    e.stop()
    print(e.request('calculate_sum', {'numbers':[1]}))
    print(json.dumps(e.audit, indent=2))
