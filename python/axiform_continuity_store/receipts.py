"""Offline receipt matching groundwork; no provider authentication or execution."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping


@dataclass(frozen=True)
class ExpectedOperation:
    provider: str
    account: str
    operation_key: str
    action: str
    resource: str
    amount_minor: int
    currency: str

    def __post_init__(self):
        for value in (self.provider, self.account, self.operation_key, self.action, self.resource):
            if not isinstance(value, str) or not value or len(value) > 128:
                raise ValueError('operation fields must be bounded non-empty strings')
        if type(self.amount_minor) is not int or self.amount_minor <= 0:
            raise ValueError('amount must be positive minor currency units')
        if not isinstance(self.currency, str) or len(self.currency) != 3 or not self.currency.isascii() or not self.currency.isupper() or not self.currency.isalpha():
            raise ValueError('currency must be a three-letter uppercase code')


class ReceiptCheck(str, Enum):
    UNKNOWN = 'unknown'
    CONFLICT = 'conflict'
    MATCH_REQUIRES_VERIFICATION = 'match_requires_verification'


def compare_receipt(expected: ExpectedOperation, receipt: Mapping[str, Any] | None) -> ReceiptCheck:
    """Match a candidate receipt only; a match is not proof of provider origin.

    A missing or incomplete receipt cannot prove an action did not occur.
    Callers must separately authenticate the provider and check consistency,
    account scope and idempotency retention before any real recovery action.
    """
    if not isinstance(receipt, Mapping):
        return ReceiptCheck.UNKNOWN
    fields = ('provider', 'account', 'operation_key', 'action', 'resource', 'amount_minor', 'currency', 'status')
    if any(name not in receipt or receipt[name] is None for name in fields):
        return ReceiptCheck.UNKNOWN
    if type(receipt['amount_minor']) is not int:
        return ReceiptCheck.UNKNOWN
    if receipt['status'] not in ('completed', 'pending', 'rejected'):
        return ReceiptCheck.UNKNOWN
    if any(receipt[field] != getattr(expected, field) for field in fields[:-1]):
        return ReceiptCheck.CONFLICT
    if receipt['status'] != 'completed':
        return ReceiptCheck.UNKNOWN
    return ReceiptCheck.MATCH_REQUIRES_VERIFICATION
