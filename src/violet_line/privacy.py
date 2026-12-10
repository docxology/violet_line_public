"""Minimal scope notices and local access checks; no network ACL or anonymity claim."""

from __future__ import annotations

from dataclasses import dataclass

from .identity import digest
from .records import LedgerAssessment
from .serialization import assessment_digest


@dataclass(frozen=True)
class RestrictedEvidence:
    reference: str
    body: str
    readers: frozenset[str]
    retention_until: str
    correction_of: str = ""
    tombstone: bool = False

    def resolve(self, reader: str) -> str:
        if reader not in self.readers:
            raise PermissionError("reader has no access to this reference")
        return "TOMBSTONE" if self.tombstone else self.body


def public_scope_export(
    assessment: LedgerAssessment, statement_ids: tuple[str, ...]
) -> dict[str, object]:
    """Explicit opt-in scope export; reject missing references and unresolved scopes.

    Structured party, recorder, and provenance fields and raw evidence are
    omitted. Scope text, material identifiers, and descriptor values are copied
    verbatim, not sanitized; callers must review all of them for disclosure.
    """
    if not statement_ids:
        raise ValueError("scope export must name statements")
    notices = []
    for identifier in sorted(set(statement_ids)):
        matches = [r for r in assessment.history if r.statement_id == identifier]
        if len(matches) != 1 or not matches[0].scope or not matches[0].material_id:
            raise ValueError("export incomplete: referenced scope/material unavailable")
        record = matches[0]
        notices.append(
            {
                "statement_ref": digest(identifier),
                "material_id": record.material_id,
                "scope": record.scope,
                "descriptors": list(record.descriptors),
            }
        )
    return {
        "schema_version": "violet.scope-notice/1.0",
        "review_ref": assessment_digest(assessment),
        "review_identity": dict(assessment.identity),
        "status": assessment.status.value,
        "notices": notices,
        "nonclaim": "documentation only; no authority; offline copying is not prevented",
    }
