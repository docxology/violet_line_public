"""Line report envelopes for the Violet Line.

The envelope is a self-describing record of one assessment at one review
date, pinned to the registry version and digest that produced it. It is
what the shared witness register stores. The envelope describes ledger
coverage only; it is not consent, not permission, and not a claim about
any person or group.
"""

from __future__ import annotations

from dataclasses import dataclass

from .enums import LedgerStatus
from .intake import calendar_date
from .records import LedgerAssessment
from .serialization import assessment_digest

VIOLET_LINE_ID = "violet_line"
ENVELOPE_SCHEMA = "line.report-envelope/1.0"

SCOPE_AND_NONCLAIMS: tuple[str, ...] = (
    "describes consent-ledger coverage of affected parties at a stated review date",
    "absence of consent is recorded, never inferred; UNRECORDED is a ledger state, not an accusation",
    "not consent, permission, or authorization: ACCOUNTED never authorizes an action or a release",
    "not a proxy for anyone's consent and not a permission-scraping mechanism",
    "does not verify that a recorded state was given honestly or freely",
    "does not rank, merge, or evaluate the other line instruments",
)


@dataclass(frozen=True)
class LedgerEnvelope:
    """One line.report-envelope/1.0 record, frozen at creation."""

    line_id: str
    native_status: str
    registry_digest: str
    registry_version: str
    report_ref: str
    review_date: str
    schema_version: str
    scope_and_nonclaims: tuple[str, ...]
    source_snapshot_refs: tuple[str, ...]
    subject_id: str

    def canonical(self) -> dict[str, object]:
        return {
            "line_id": self.line_id,
            "native_status": self.native_status,
            "registry_digest": self.registry_digest,
            "registry_version": self.registry_version,
            "report_ref": self.report_ref,
            "review_date": self.review_date,
            "schema_version": self.schema_version,
            "scope_and_nonclaims": list(self.scope_and_nonclaims),
            "source_snapshot_refs": list(self.source_snapshot_refs),
            "subject_id": self.subject_id,
        }


def _scalar_text(value: object) -> bool:
    """Accept transport text without imposing native intake size limits."""

    if not isinstance(value, str):
        return False
    try:
        value.encode("utf-8")
    except UnicodeError:
        return False
    return True


def _calendar_text(value: object) -> bool:
    """True when ``value`` is a valid YYYY-MM-DD calendar date string."""

    if not isinstance(value, str):
        return False
    try:
        calendar_date(value)
    except ValueError:
        return False
    return True


def ledger_envelope(
    assessment: LedgerAssessment,
    registry_version: str,
    subject_id: str,
    source_snapshot_refs: tuple[str, ...] | list[str] = (),
) -> LedgerEnvelope:
    """Build an envelope from a completed assessment.

    ``registry_version`` is the caller's pinned package version; the digest
    and report reference come from the assessment itself. The assessment
    must be a scored ``LedgerAssessment`` with a ``LedgerStatus``, a
    non-empty registry digest, a valid review calendar date, and an identity
    whose ``registry_version`` equals the caller's pinned version.
    Subject text may be empty. Transport text must contain only Unicode
    scalar values; references must be nonblank strings in a tuple or list.
    References are detached without trimming, sorting, or normalization.
    """

    if not isinstance(assessment, LedgerAssessment):
        raise ValueError("assessment must be a LedgerAssessment")
    if not isinstance(assessment.status, LedgerStatus):
        raise ValueError("assessment status must be a LedgerStatus")
    if (
        not isinstance(assessment.registry_digest, str)
        or not assessment.registry_digest
        or not _scalar_text(assessment.registry_digest)
    ):
        raise ValueError(
            "assessment has no registry digest; an unscorable assessment "
            "cannot be enveloped"
        )
    if not _scalar_text(registry_version) or not registry_version.strip():
        raise ValueError("registry_version must be nonblank Unicode scalar text")
    try:
        identity = dict(assessment.identity)
    except (TypeError, ValueError):
        raise ValueError("assessment identity must be a mapping") from None
    if (
        "registry_version" not in identity
        or identity["registry_version"] != registry_version
    ):
        raise ValueError("registry version differs from assessment identity")
    if not _calendar_text(assessment.evaluated_as_of):
        raise ValueError("evaluated_as_of must be a valid YYYY-MM-DD calendar date")
    if not _scalar_text(subject_id):
        raise ValueError("subject_id must be a Unicode scalar string")
    if not isinstance(source_snapshot_refs, (tuple, list)):
        raise ValueError("source_snapshot_refs must be a tuple or list")
    refs = tuple(source_snapshot_refs)
    if not all(_scalar_text(ref) and ref.strip() for ref in refs):
        raise ValueError(
            "source_snapshot_refs must contain nonblank Unicode scalar strings"
        )
    return LedgerEnvelope(
        line_id=VIOLET_LINE_ID,
        native_status=assessment.status.value,
        registry_digest=assessment.registry_digest,
        registry_version=registry_version,
        report_ref=assessment_digest(assessment),
        review_date=assessment.evaluated_as_of,
        schema_version=ENVELOPE_SCHEMA,
        scope_and_nonclaims=SCOPE_AND_NONCLAIMS,
        source_snapshot_refs=refs,
        subject_id=subject_id,
    )


def envelope_matches_assessment(
    envelope: LedgerEnvelope, assessment: LedgerAssessment
) -> bool:
    """True when the envelope still points at exactly this assessment."""

    if not isinstance(envelope, LedgerEnvelope) or not isinstance(
        assessment, LedgerAssessment
    ):
        return False
    if (
        not isinstance(envelope.registry_digest, str)
        or not envelope.registry_digest
        or not isinstance(assessment.registry_digest, str)
        or not assessment.registry_digest
    ):
        return False
    if not isinstance(assessment.status, LedgerStatus):
        return False
    try:
        identity = dict(assessment.identity)
    except (TypeError, ValueError):
        return False
    if (
        "registry_version" not in identity
        or identity["registry_version"] != envelope.registry_version
    ):
        return False
    return (
        envelope.schema_version == ENVELOPE_SCHEMA
        and envelope.line_id == VIOLET_LINE_ID
        and envelope.native_status == assessment.status.value
        and envelope.scope_and_nonclaims == SCOPE_AND_NONCLAIMS
        and envelope.report_ref == assessment_digest(assessment)
        and envelope.registry_digest == assessment.registry_digest
        and envelope.review_date == assessment.evaluated_as_of
    )
