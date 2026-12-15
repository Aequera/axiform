"""Provider-neutral agent boundary. Providers can propose actions, never execute tools."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, Sequence

from .policy import Action


@dataclass(frozen=True)
class AgentMessage:
    role: str
    content: str


@dataclass(frozen=True)
class AgentProposal:
    message: str
    actions: tuple[Action, ...] = ()


class AgentProvider(Protocol):
    """Adapters for hosted and local models implement this transport contract."""

    def propose(self, conversation: Sequence[AgentMessage]) -> AgentProposal: ...


class OversightSession:
    """The trusted host owns the broker; provider output is parsed as untrusted data."""

    def __init__(self, provider: AgentProvider, broker: object, *, max_turns: int = 20) -> None:
        if not 1 <= max_turns <= 100:
            raise ValueError("max_turns must be between 1 and 100")
        self._provider = provider
        self._broker = broker
        self._max_turns = max_turns

    def request_proposal(self, conversation: Sequence[AgentMessage]) -> AgentProposal:
        if len(conversation) > self._max_turns:
            raise RuntimeError("conversation turn limit exceeded")
        proposal = self._provider.propose(tuple(conversation))
        if not isinstance(proposal, AgentProposal) or len(proposal.actions) > 16:
            raise ValueError("provider returned an invalid or oversized proposal")
        # Deliberately return proposals only. The adapter has no broker reference.
        return proposal
