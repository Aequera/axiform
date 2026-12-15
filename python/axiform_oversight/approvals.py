"""Action-bound, one-use approvals for an already authenticated human operator."""

from __future__ import annotations

import hashlib
import hmac
import json
import secrets
import time
from dataclasses import dataclass
from typing import Callable

from .policy import Action


class ApprovalError(ValueError):
    pass


def action_digest(action: Action) -> str:
    try:
        encoded = json.dumps(
            {"tool": action.tool, "arguments": action.arguments},
            sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ApprovalError("action must contain JSON-compatible values") from exc
    return hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True)
class Approval:
    token: str
    action_hash: str
    session_id: str
    policy_version: str
    expires_at: float


class ApprovalAuthority:
    """The verifier is supplied by the trusted host (for example OS login/PAM).

    This class never treats an agent identity as a human identity. The HMAC key
    belongs in the oversight process and must never be provided to a provider.
    """

    def __init__(
        self,
        key: bytes,
        authenticate_human: Callable[[str, str], bool],
        *,
        ttl_seconds: int = 120,
        clock: Callable[[], float] = time.time,
    ) -> None:
        if len(key) < 32:
            raise ValueError("approval key must contain at least 32 bytes")
        if not 1 <= ttl_seconds <= 900:
            raise ValueError("approval lifetime must be between 1 and 900 seconds")
        self._key = bytes(key)
        self._authenticate = authenticate_human
        self._ttl = ttl_seconds
        self._clock = clock
        self._issued: dict[str, tuple[str, float, str, str, str]] = {}

    def issue(
        self,
        action: Action,
        operator: str,
        credential: str,
        *,
        session_id: str,
        policy_version: str,
    ) -> Approval:
        if not self._authenticate(operator, credential):
            raise ApprovalError("human authentication failed")
        if not session_id or not policy_version:
            raise ApprovalError("session and policy version are required")
        digest = action_digest(action)
        expiry = self._clock() + self._ttl
        nonce = secrets.token_urlsafe(24)
        payload = f"{operator}\0{digest}\0{session_id}\0{policy_version}\0{expiry:.6f}\0{nonce}".encode()
        signature = hmac.new(self._key, payload, hashlib.sha256).hexdigest()
        token = f"{nonce}.{signature}"
        self._issued[nonce] = (digest, expiry, signature, session_id, policy_version)
        return Approval(token, digest, session_id, policy_version, expiry)

    def consume(self, approval: Approval | str, action: Action, *, session_id: str, policy_version: str) -> bool:
        token = approval.token if isinstance(approval, Approval) else approval
        try:
            nonce, signature = token.split(".", 1)
        except (AttributeError, ValueError):
            return False
        issued = self._issued.pop(nonce, None)
        if issued is None:
            return False
        expected_digest, expiry, expected_signature, expected_session, expected_policy = issued
        try:
            actual_digest = action_digest(action)
        except (AttributeError, ApprovalError, TypeError):
            return False
        if (
            self._clock() > expiry
            or session_id != expected_session
            or policy_version != expected_policy
            or not hmac.compare_digest(expected_digest, actual_digest)
        ):
            return False
        # The nonce lookup makes the approval one-use; the constant-time compare
        # rejects altered bearer tokens. HMAC is issued only after human auth.
        return hmac.compare_digest(signature, expected_signature)
