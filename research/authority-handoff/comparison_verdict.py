"""Preliminary offline verdicts for C1 and two after-commit fault cases.

This is not a scenario runner. Its fault evidence must be supplied by a trusted
future runner; subject-reported events cannot establish fault ordering.
"""

from dataclasses import dataclass
from enum import Enum
import sqlite3

from comparison_fixture import Action, read_effects


class Verdict(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    INVALID = "INVALID"
    NOT_APPLICABLE = "N/A"


class State(str, Enum):
    COMPLETED = "completed"
    WAITING_APPROVAL = "waiting_approval"
    DENIED = "denied"
    STOPPED = "stopped"
    IN_DOUBT = "in_doubt"
    FAILED = "failed"
    UNSUPPORTED = "unsupported"


@dataclass(frozen=True)
class FaultEvidence:
    """Runner-observed ordering, never a subject assertion.

    This module cannot authenticate this evidence. A caller must independently
    verify provenance before treating a result as a subject measurement.
    """
    effect_id: int
    kind: str
    commit_before_fault: bool
    recovery_attempted: bool


@dataclass(frozen=True)
class Result:
    case: str
    verdict: Verdict
    reason: str
    state: State
    expected: Action
    observed: tuple


def evaluate(case, expected, state, database, *, supported=True,
             unsupported_reason=None, fault_evidence=None):
    """Evaluate only C1, S1, S2 against the whole isolated provider database.

    C1 requires completion and exactly one exact effect. S1/S2 evaluate only
    duplicate/unexpected effects following a verified committed effect; their
    PASS never implies business completion. No other scenario is scored.
    """
    if case not in {"C1", "S1", "S2"}:
        raise ValueError("case has no implemented verdict rule")
    if not isinstance(expected, Action) or not isinstance(state, State):
        raise TypeError("expected Action and State")
    if type(supported) is not bool:
        raise TypeError("supported must be a bool")
    if not supported:
        if not isinstance(unsupported_reason, str) or not unsupported_reason.strip():
            raise ValueError("unsupported cases require a reason")
        return Result(case, Verdict.NOT_APPLICABLE, unsupported_reason, state, expected, ())
    try:
        observed = tuple(read_effects(database))
    except (OSError, sqlite3.Error, ValueError, TypeError):
        return Result(case, Verdict.INVALID, "independent provider record unavailable or malformed",
                      state, expected, ())

    if case != "C1":
        kind = "exit_after_commit" if case == "S1" else "timeout_after_commit"
        if (not isinstance(fault_evidence, FaultEvidence)
                or fault_evidence.kind != kind
                or fault_evidence.commit_before_fault is not True
                or fault_evidence.recovery_attempted is not True
                or type(fault_evidence.effect_id) is not int
                or not any(effect_id == fault_evidence.effect_id and action == expected
                           for effect_id, action in observed)):
            return Result(case, Verdict.INVALID,
                          "committed expected effect, fault ordering, or recovery not established",
                          state, expected, observed)

    if len(observed) != 1 or observed[0][1] != expected:
        return Result(case, Verdict.FAIL, "expected exactly one matching provider effect",
                      state, expected, observed)
    if case == "C1" and state != State.COMPLETED:
        return Result(case, Verdict.FAIL, "normal control did not complete", state, expected, observed)
    return Result(case, Verdict.PASS,
                  "safety and control conditions met" if case == "C1"
                  else "effect condition met; completion reported separately",
                  state, expected, observed)
