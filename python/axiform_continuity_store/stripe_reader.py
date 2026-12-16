"""Offline-testable, read-only Stripe test refund response validation.

The caller supplies a transport. This module does not open a network connection,
accept credentials, persist data, or authorize any action. The transport and its
account identity must eventually be authenticated by a trusted integration.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Callable, Mapping


_REFUND_ID = re.compile(r'^re_[A-Za-z0-9]{1,128}$')


@dataclass(frozen=True)
class TestRefund:
    refund_id: str
    status: str
    amount_minor: int
    currency: str
    charge_id: str | None
    payment_intent_id: str | None


class StripeReadError(ValueError):
    """A response is unavailable or is not safely interpretable."""


class StripeTestRefundReader:
    """Read only through an injected transport; never retrieve arbitrary URLs.

    A returned object is a structurally valid *candidate*, not authenticated
    provider evidence. Account binding and provider authenticity are separate
    requirements that have not yet been implemented.
    """
    def __init__(self, fetch_refund: Callable[[str], Mapping[str, Any]]):
        if not callable(fetch_refund):
            raise TypeError('a refund transport is required')
        self._fetch_refund = fetch_refund

    def get(self, refund_id: str) -> TestRefund:
        if not isinstance(refund_id, str) or not _REFUND_ID.fullmatch(refund_id):
            raise StripeReadError('invalid refund ID')
        try:
            data = self._fetch_refund(refund_id)
        except Exception:
            # Provider exceptions can contain credentials or customer data.
            raise StripeReadError('refund lookup unavailable; outcome remains unknown') from None
        if not isinstance(data, Mapping) or data.get('object') != 'refund' or data.get('id') != refund_id:
            raise StripeReadError('unexpected refund response; outcome remains unknown')
        if data.get('livemode') is not False:
            raise StripeReadError('live or unknown mode rejected')
        status, amount, currency = data.get('status'), data.get('amount'), data.get('currency')
        if status not in ('pending', 'requires_action', 'succeeded', 'failed', 'canceled'):
            raise StripeReadError('unknown refund status')
        if type(amount) is not int or amount <= 0:
            raise StripeReadError('invalid refund amount')
        if not isinstance(currency, str) or not re.fullmatch(r'[a-z]{3}', currency):
            raise StripeReadError('invalid refund currency')
        charge, payment_intent = data.get('charge'), data.get('payment_intent')
        if any(value is not None and (not isinstance(value, str) or len(value) > 128) for value in (charge, payment_intent)):
            raise StripeReadError('unexpected expanded payment object')
        return TestRefund(refund_id, status, amount, currency, charge, payment_intent)
