"""Bounded UTF-8 JSON boundary; decoding failure is never an empty-ledger pass."""

from __future__ import annotations

import hashlib
import json
from dataclasses import replace
from datetime import date
from pathlib import Path

from .evaluator import review_project
from .intake import resolve_review_date
from .records import (
    AffectedProject,
    ConsentRecord,
    CoverageManifest,
    CoverageParty,
    Documentation,
    EvidenceReference,
    LedgerAssessment,
    UseDeclaration,
)
from .enums import LedgerStatus

MAX_BYTES = 1_048_576
MAX_DEPTH = 16


def _descriptors(raw: object) -> tuple[object, ...]:
    """Convert JSON arrays only; malformed elements remain for diagnostics."""
    if not isinstance(raw, list):
        raise ValueError("descriptors must be a JSON array")
    return tuple(tuple(pair) if isinstance(pair, list) else pair for pair in raw)


def _record(raw: object) -> object:
    if not isinstance(raw, dict):
        return raw
    values = dict(raw)
    provenance = values.get("provenance")
    if isinstance(provenance, dict):
        try:
            values["provenance"] = EvidenceReference(**provenance)
        except (TypeError, ValueError):
            pass
    if "supersedes" in values and isinstance(values["supersedes"], list):
        values["supersedes"] = tuple(
            tuple(v) if isinstance(v, list) else v for v in values["supersedes"]
        )
    if "descriptors" in values and isinstance(values["descriptors"], list):
        values["descriptors"] = _descriptors(values["descriptors"])
    try:
        return ConsentRecord(**values)
    except (TypeError, ValueError):
        return raw


def _project(raw: object) -> AffectedProject:
    if not isinstance(raw, dict):
        raise ValueError("top level must be a project object")
    values = dict(raw)
    schema = values.get("schema_version", "violet.submission/1.0")
    if schema not in ("violet.submission/1.0", "violet.submission/2.0"):
        raise ValueError("UNSUPPORTED_SUBMISSION_SCHEMA")
    values["schema_version"] = "violet.submission/2.0"
    if not isinstance(values.get("records", []), list) or not isinstance(
        values.get("tags", []), list
    ):
        raise ValueError("records and tags must be JSON arrays")
    values["records"] = tuple(_record(r) for r in values.get("records", []))
    values["tags"] = tuple(values.get("tags", []))
    if values.get("coverage") is not None:
        if not isinstance(values["coverage"], dict):
            raise ValueError("coverage must be an object")
        c = dict(values["coverage"])
        if not isinstance(c.get("parties"), list) or not isinstance(
            c.get("limitations"), list
        ):
            raise ValueError("coverage parties and limitations must be arrays")
        parties = []
        for p in c["parties"]:
            if not isinstance(p, dict) or not isinstance(p.get("members", []), list):
                raise ValueError("coverage parties must be objects with member arrays")
            party = dict(p)
            party["members"] = tuple(p.get("members", []))
            parties.append(CoverageParty(**party))
        c["parties"] = tuple(parties)
        c["limitations"] = tuple(c["limitations"])
        values["coverage"] = CoverageManifest(**c)
    uses = []
    if not isinstance(values.get("uses", []), list) or not isinstance(
        values.get("documentation", []), list
    ):
        raise ValueError("uses and documentation must be arrays")
    for u in values.get("uses", []):
        if not isinstance(u, dict) or not isinstance(u.get("descriptors", []), list):
            raise ValueError("uses must be objects with descriptor arrays")
        use = dict(u)
        use["descriptors"] = _descriptors(u.get("descriptors", []))
        uses.append(UseDeclaration(**use))
    values["uses"] = tuple(uses)
    documentation = []
    for d in values.get("documentation", []):
        if not isinstance(d, dict):
            raise ValueError("documentation entries must be objects")
        documentation.append(Documentation(**d))
    values["documentation"] = tuple(documentation)
    return AffectedProject(**values)


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    values: dict[str, object] = {}
    for key, value in pairs:
        if key in values:
            raise ValueError("duplicate JSON object member")
        values[key] = value
    return values


def _reject_constant(value: str) -> object:
    raise ValueError("non-JSON numeric constant: " + value)


def _check_depth(text_payload: str) -> None:
    depth = 0
    in_string = False
    escaped = False
    for character in text_payload:
        if in_string:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == '"':
                in_string = False
            continue
        if character == '"':
            in_string = True
        elif character in "[{":
            depth += 1
            if depth > MAX_DEPTH:
                raise ValueError("file exceeds nesting limit")
        elif character in "]}":
            depth = max(depth - 1, 0)


def review_json(payload: bytes, *, as_of: str) -> LedgerAssessment:
    """Review bounded JSON with a validated caller day.

    Exact bytes at or below MAX_BYTES are hashed even when rejected. Oversized
    payloads have no source-file digest. Schema 1 adds unknown optional evidence
    only; unsupported versions remain report-level failures.
    """
    if not isinstance(payload, bytes):
        raise TypeError("payload must be bytes")
    return _review_json(payload, resolve_review_date(as_of))


def _review_json(payload: bytes, review_date: date) -> LedgerAssessment:
    if not isinstance(payload, bytes):
        raise TypeError("payload must be bytes")
    source_identity = (
        (("source_file_digest", hashlib.sha256(payload).hexdigest()),)
        if len(payload) <= MAX_BYTES
        else ()
    )
    try:
        if len(payload) > MAX_BYTES:
            raise ValueError("file exceeds byte limit")
        text_payload = payload.decode("utf-8")
        _check_depth(text_payload)
        raw = json.loads(
            text_payload,
            object_pairs_hook=_unique_object,
            parse_constant=_reject_constant,
        )
        stack = [(raw, 0)]
        while stack:
            value, depth = stack.pop()
            if depth > MAX_DEPTH:
                raise ValueError("file exceeds nesting limit")
            if isinstance(value, dict):
                stack.extend((v, depth + 1) for v in value.values())
            elif isinstance(value, list):
                stack.extend((v, depth + 1) for v in value)
        project = _project(raw)
    except ValueError as exc:
        code = (
            "UNSUPPORTED_SUBMISSION_SCHEMA"
            if str(exc) == "UNSUPPORTED_SUBMISSION_SCHEMA"
            else "DECODE_FAILURE: malformed or over-limit submission"
        )
        return LedgerAssessment(
            LedgerStatus.UNACCOUNTED,
            (),
            evaluated_as_of=review_date.isoformat(),
            report_notes=(code,),
            identity=source_identity,
        )
    except (TypeError, KeyError, RecursionError):
        return LedgerAssessment(
            LedgerStatus.UNACCOUNTED,
            (),
            evaluated_as_of=review_date.isoformat(),
            report_notes=(
                "DECODE_FAILURE: malformed, unsupported, or over-limit submission",
            ),
            identity=source_identity,
        )
    result = review_project(project, as_of=review_date)
    return replace(result, identity=tuple(sorted(result.identity + source_identity)))


def review_file(path: Path, *, as_of: str) -> LedgerAssessment:
    """Review a bounded file; unavailable or oversized files have no byte digest."""
    review_date = resolve_review_date(as_of)
    try:
        with path.open("rb") as stream:
            return _review_json(stream.read(MAX_BYTES + 1), review_date)
    except OSError:
        return LedgerAssessment(
            LedgerStatus.UNACCOUNTED,
            (),
            evaluated_as_of=review_date.isoformat(),
            report_notes=("FILE_UNAVAILABLE",),
        )
