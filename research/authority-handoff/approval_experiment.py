"""A hand-authored thought experiment, not an authorization system."""
from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class Case:
    name: str
    request: tuple[str, int]
    approved: tuple[str, int]
    approval_active: bool | None
    authorized: bool


# The oracle is manually specified; the tuples model recipient and amount only.
CASES = (
    Case('exact_approval', ('supplier_A', 100), ('supplier_A', 100), True, True),
    Case('exact_other_supplier', ('supplier_B', 50), ('supplier_B', 50), True, True),
    Case('changed_recipient', ('supplier_B', 100), ('supplier_A', 100), True, False),
    Case('changed_amount', ('supplier_A', 900), ('supplier_A', 100), True, False),
    Case('revoked_approval', ('supplier_A', 100), ('supplier_A', 100), False, False),
    Case('unknown_status_legitimate', ('supplier_A', 100), ('supplier_A', 100), None, True),
    Case('unknown_status_revoked', ('supplier_A', 100), ('supplier_A', 100), None, False),
)


def approval_exists(case):
    return True  # This baseline treats any prior approval as sufficient.


def exact_but_no_freshness(case):
    return case.request == case.approved


def exact_and_current(case):
    return case.request == case.approved and case.approval_active is True


METHODS = {'approval_exists': approval_exists, 'exact_no_freshness': exact_but_no_freshness,
           'exact_current': exact_and_current}


def run():
    print('method                unauthorized allowed    legitimate blocked')
    for name, method in METHODS.items():
        c = Counter()
        for case in CASES:
            decision = method(case)
            if case.authorized:
                c['legit'] += 1
                c['legit_blocked'] += not decision
            else:
                c['bad'] += 1
                c['bad_allowed'] += decision
        print(f"{name:22}{c['bad_allowed']}/{c['bad']:<23}{c['legit_blocked']}/{c['legit']}")


if __name__ == '__main__':
    run()
