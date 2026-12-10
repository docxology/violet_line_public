"""Enumerations for consent-ledger outcomes and rule families."""

from __future__ import annotations

from enum import Enum


class ConsentState(str, Enum):
    """The recorded consent state of one affected party.

    Only states someone actually recorded appear here. Absence of any record
    is itself a recorded state (``UNRECORDED``); it is never collapsed into
    consent or refusal.
    """

    CONSENTED = "CONSENTED"
    DECLINED = "DECLINED"
    WITHDRAWN = "WITHDRAWN"
    UNRECORDED = "UNRECORDED"


class RuleStatus(str, Enum):
    """Outcome for a single consent rule that applies to a project."""

    ACCOUNTED = "ACCOUNTED"
    UNACCOUNTED = "UNACCOUNTED"
    OUT_OF_SCOPE = "OUT_OF_SCOPE"


class LedgerStatus(str, Enum):
    """Overall outcome for one consent-ledger review."""

    ACCOUNTED = "ACCOUNTED"
    UNACCOUNTED = "UNACCOUNTED"
    OUT_OF_SCOPE = "OUT_OF_SCOPE"


class RuleKind(str, Enum):
    """The family of consent question a rule belongs to.

    Families exist so the registry can be reviewed for balance: a registry
    that only rewards naming parties but never honors a recorded decline
    has drifted from the Violet Line's purpose.
    """

    NAMING = "NAMING"
    RECORDING = "RECORDING"
    HONORING = "HONORING"
    BOUNDING = "BOUNDING"


class IntakeCode(str, Enum):
    """Staged-intake disposition for one submitted consent record."""

    KEPT = "KEPT"
    SET_ASIDE_MALFORMED = "SET_ASIDE_MALFORMED"
    SET_ASIDE_UNREADABLE_DATE = "SET_ASIDE_UNREADABLE_DATE"
    SET_ASIDE_FUTURE_DATE = "SET_ASIDE_FUTURE_DATE"
    SET_ASIDE_UNKNOWN_STATE = "SET_ASIDE_UNKNOWN_STATE"
