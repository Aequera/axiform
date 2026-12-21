"""Synthetic, read-only recovery recommendations; never dispatch or authorize.

All evidence and provider guarantees are caller-supplied assertions. This
module cannot establish their origin, truth, freshness, or continuing validity.
Do not connect it to a real provider or use it as a security boundary.
"""
from dataclasses import dataclass
from enum import Enum

from .action_workflow import SyntheticAction


class Signal(str, Enum):
    YES = 'yes'
    NO = 'no'
    UNKNOWN = 'unknown'


class ReceiptStatus(str, Enum):
    COMPLETED = 'completed'
    ABSENT = 'absent'
    UNKNOWN = 'unknown'
    CONFLICT = 'conflict'


class Recommendation(str, Enum):
    OBSERVE_COMPLETED = 'observe_completed'
    RETRY_SAME_KEY = 'retry_same_key'
    WAIT = 'wait'
    REVIEW = 'review'


@dataclass(frozen=True)
class Scope:
    provider: str
    account: str
    api_version: str
    region: str

    def __post_init__(self):
        if any(not isinstance(x, str) or not x.strip() for x in
               (self.provider, self.account, self.api_version, self.region)):
            raise ValueError('scope fields must be nonempty strings')


@dataclass(frozen=True)
class Receipt:
    status: ReceiptStatus
    scope: Scope | None = None
    action: SyntheticAction | None = None
    origin_verified: Signal = Signal.UNKNOWN


@dataclass(frozen=True)
class KeyGuarantee:
    """Test assertion, not verification of any provider or retention contract.

    Times are integer seconds on a common assumed clock. expiry_lower_bound
    must be the earliest possible expiry, including clock uncertainty;
    now_upper_bound bounds the current time and retry_complete_upper_bound
    must include all network and processing delay.
    """
    scope: Scope
    action: SyntheticAction
    original_key: str
    retry_key: str
    contract_verified: Signal
    covers_inflight: Signal
    original_key_persisted: Signal
    expiry_lower_bound: int
    now_upper_bound: int
    retry_complete_upper_bound: int


@dataclass(frozen=True)
class Context:
    scope: Scope
    original_action: SyntheticAction
    proposed_action: SyntheticAction
    stopped: Signal = Signal.UNKNOWN
    authority_current: Signal = Signal.UNKNOWN
    receipt: Receipt | None = None
    key_guarantee: KeyGuarantee | None = None


@dataclass(frozen=True)
class Decision:
    recommendation: Recommendation
    reason: str


def decide(context):
    """Return a recommendation from synthetic assertions; perform no effects.

    Missing/unrecognized input fails closed. In particular, an absence report
    never suffices on its own. A same-key retry recommendation assumes every
    asserted provider guarantee is true and stays valid through execution.
    """
    if (not isinstance(context, Context) or not isinstance(context.scope, Scope)
            or not isinstance(context.original_action, SyntheticAction)
            or not isinstance(context.proposed_action, SyntheticAction)):
        return Decision(Recommendation.REVIEW, 'invalid context')
    if context.original_action != context.proposed_action:
        return Decision(Recommendation.REVIEW, 'proposed action differs from the original')

    receipt = context.receipt
    if receipt is not None:
        if not isinstance(receipt, Receipt) or not isinstance(receipt.status, ReceiptStatus):
            return Decision(Recommendation.REVIEW, 'invalid receipt')
        if receipt.scope is not None and receipt.scope != context.scope:
            return Decision(Recommendation.REVIEW, 'receipt scope mismatch')
        if receipt.action is not None and receipt.action != context.original_action:
            return Decision(Recommendation.REVIEW, 'receipt action mismatch')
        if receipt.status is ReceiptStatus.CONFLICT:
            return Decision(Recommendation.REVIEW, 'conflicting receipt evidence')
        if receipt.status is ReceiptStatus.COMPLETED:
            if (receipt.origin_verified is not Signal.YES or receipt.scope != context.scope
                    or receipt.action != context.original_action):
                return Decision(Recommendation.REVIEW, 'completed receipt is unverified or mismatched')
            return Decision(Recommendation.OBSERVE_COMPLETED, 'matching completed receipt asserted verified')

    # Even with a provider guarantee, a stopped or unknown state cannot authorize retry.
    if context.stopped is not Signal.NO:
        return Decision(Recommendation.WAIT, 'stopped or stop state unknown')
    if context.authority_current is not Signal.YES:
        return Decision(Recommendation.WAIT, 'current retry authority not established')
    guarantee = context.key_guarantee
    if not isinstance(guarantee, KeyGuarantee):
        return Decision(Recommendation.WAIT, 'provider retry guarantee not established')
    if (guarantee.contract_verified is not Signal.YES or guarantee.covers_inflight is not Signal.YES
            or guarantee.original_key_persisted is not Signal.YES):
        return Decision(Recommendation.WAIT, 'same-key guarantee or original key not established')
    if (guarantee.scope != context.scope or guarantee.action != context.original_action
            or not isinstance(guarantee.original_key, str) or not guarantee.original_key.strip()
            or guarantee.retry_key != guarantee.original_key):
        return Decision(Recommendation.REVIEW, 'provider scope, action, or key mismatch')
    now, finish, expiry = (guarantee.now_upper_bound, guarantee.retry_complete_upper_bound,
                           guarantee.expiry_lower_bound)
    if (any(type(x) is not int or x < 0 for x in (now, finish, expiry))
            or now > finish or finish >= expiry):
        return Decision(Recommendation.WAIT, 'retry window unknown or expired')
    return Decision(Recommendation.RETRY_SAME_KEY, 'conditional same-key retry under asserted provider guarantee')
