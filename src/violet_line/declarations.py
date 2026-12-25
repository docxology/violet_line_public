"""Validate bounded applicability and documentation declarations, not their truth."""

from __future__ import annotations

from .intake import MAX_RECORDS, descriptors_valid, text
from .records import AffectedProject, Documentation, UseDeclaration
from .registry import RULE_TAG_VOCABULARY


def project_diagnostics(project: AffectedProject) -> tuple[str, ...]:
    issues: list[str] = []
    if not text(project.description):
        issues.append("project description is empty or not text")
    if project.schema_version != "violet.submission/2.0":
        issues.append("UNSUPPORTED_SUBMISSION_SCHEMA")
    if (
        not isinstance(project.tags, (frozenset, set, list, tuple))
        or not project.tags
        or len(project.tags) > MAX_RECORDS
    ):
        issues.append("tag declaration must be a nonempty collection")
    elif any(
        not isinstance(tag, str) or tag not in RULE_TAG_VOCABULARY
        for tag in project.tags
    ):
        issues.append("unknown or malformed project tags; applicability indeterminate")
    if not isinstance(project.uses, tuple) or len(project.uses) > MAX_RECORDS:
        issues.append("malformed use declarations")
    elif any(
        not isinstance(u, UseDeclaration)
        or not all(text(v) for v in (u.party, u.statement_id, u.material_id, u.scope))
        or not descriptors_valid(u.descriptors)
        or not isinstance(u.destination, str)
        or not isinstance(u.scope_reference, str)
        or (u.destination != "" and not text(u.destination))
        or (u.scope_reference != "" and not text(u.scope_reference))
        for u in project.uses
    ):
        issues.append("malformed use declaration")
    if (
        not isinstance(project.documentation, tuple)
        or len(project.documentation) > MAX_RECORDS
    ):
        issues.append("malformed documentation declarations")
    elif any(
        not isinstance(d, Documentation)
        or not all(text(v) for v in (d.party, d.label, d.reference))
        or type(d.available) is not bool
        for d in project.documentation
    ):
        issues.append("malformed documentation declaration")
    return tuple(issues)
