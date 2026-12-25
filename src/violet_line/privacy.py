"""Minimal scope notices and local access checks; no network ACL or anonymity claim."""

from __future__ import annotations

from dataclasses import dataclass

from .history import valid_supersession
from .identity import digest
from .intake import calendar_date
from .records import ConsentRecord, LedgerAssessment
from .serialization import assessment_digest


@dataclass(frozen=True)
class RestrictedEvidence:
    reference: str
    body: str
    readers: frozenset[str]
    retention_until: str
    correction_of: str = ""
    tombstone: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.retention_until, str):
            raise ValueError("retention_until must be a YYYY-MM-DD date")
        try:
            calendar_date(self.retention_until)
        except ValueError:
            raise ValueError(
                "retention_until must be a valid YYYY-MM-DD calendar date"
            ) from None

    def resolve(self, reader: str) -> str:
        if reader not in self.readers:
            raise PermissionError("reader has no access to this reference")
        return "TOMBSTONE" if self.tombstone else self.body


def _identifier_text(value: object) -> bool:
    """True when ``value`` is nonblank Unicode scalar text."""

    return isinstance(value, str) and bool(value.strip()) and _scalar_text(value)


def _scalar_text(value: str) -> bool:
    try:
        value.encode("utf-8")
    except UnicodeError:
        return False
    return True


def _retired(record: ConsentRecord, history: tuple[ConsentRecord, ...]) -> bool:
    """True when another history row validly and explicitly supersedes it."""

    return any(
        other is not record
        and record.statement_id in other.supersedes
        and valid_supersession(record, other)
        for other in history
    )


def public_scope_export(
    assessment: LedgerAssessment, statement_ids: tuple[str, ...] | list[str]
) -> dict[str, object]:
    """Explicit opt-in scope export; reject missing references and unresolved scopes.

    Structured party, recorder, and provenance fields and raw evidence are
    omitted. Scope text, material identifiers, and descriptor values are copied
    verbatim, not sanitized; callers must review all of them for disclosure.
    """
    if not isinstance(statement_ids, (tuple, list)):
        raise ValueError("statement_ids must be a tuple or list")
    if not statement_ids:
        raise ValueError("scope export must name statements")
    for identifier in statement_ids:
        if not _identifier_text(identifier):
            raise ValueError(
                "scope export statement ids must be nonblank Unicode scalar text"
            )
    notices = []
    for identifier in sorted(set(statement_ids)):
        matches = [r for r in assessment.history if r.statement_id == identifier]
        if len(matches) != 1:
            raise ValueError(
                "export incomplete: statement id must match exactly one history row"
            )
        record = matches[0]
        if not record.scope or not record.material_id:
            raise ValueError("export incomplete: referenced scope/material unavailable")
        notices.append(
            {
                "statement_ref": digest(identifier),
                "material_id": record.material_id,
                "scope": record.scope,
                "state": record.state,
                "retired": _retired(record, assessment.history),
                "descriptors": list(record.descriptors),
            }
        )
    return {
        "schema_version": "violet.scope-notice/1.1",
        "review_ref": assessment_digest(assessment),
        "review_identity": dict(assessment.identity),
        "status": assessment.status.value,
        "notices": notices,
        "nonclaim": "documentation only; no authority; offline copying is not prevented",
    }
