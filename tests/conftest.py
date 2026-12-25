"""Shared fixtures: real data only; no mocking framework."""

from __future__ import annotations

from datetime import date

import pytest

from violet_line import AffectedProject, ConsentRecord, CONSENT_RULES, registry_digest
from violet_line import (
    CoverageManifest,
    CoverageParty,
    Documentation,
    EvidenceReference,
    UseDeclaration,
)


REVIEW_DATE = date(2026, 8, 29)


@pytest.fixture
def review_date() -> date:
    return REVIEW_DATE


@pytest.fixture
def clean_project() -> AffectedProject:
    return AffectedProject(
        description="Community interview study",
        tags=frozenset({"research", "community"}),
        records=(
            ConsentRecord(
                "interviewees",
                "CONSENTED",
                scope="quoted, named",
                recorded_on="2026-08-01",
                statement_id="a",
                material_id="interview-a",
                descriptors=(("audience", "publication"),),
                provenance=EvidenceReference(
                    "restricted:a",
                    "recorder",
                    "2026-08-01",
                    "self-statement",
                    "verified",
                ),
            ),
            ConsentRecord(
                "moderator", "CONSENTED", scope="not included", recorded_on="2026-08-02"
            ),
            ConsentRecord(
                "declining party",
                "DECLINED",
                scope="not included",
                recorded_on="2026-08-03",
            ),
        ),
        coverage=CoverageManifest(
            tuple(
                CoverageParty(p, "synthetic roster")
                for p in ("interviewees", "moderator", "declining party")
            ),
            "synthetic project",
            ("declared roster only",),
        ),
        uses=(
            UseDeclaration(
                "interviewees",
                "a",
                "interview-a",
                "quoted, named",
                (("audience", "publication"),),
            ),
        ),
        documentation=tuple(
            Documentation(p, "intermediary_note", "restricted:roster")
            for p in ("interviewees", "moderator", "declining party")
        ),
    )


@pytest.fixture
def silent_project() -> AffectedProject:
    """One party recorded, one party UNRECORDED — silence is not consent."""

    return AffectedProject(
        description="Community interview study",
        tags=frozenset({"research", "community"}),
        records=(
            ConsentRecord(
                "interviewees",
                "CONSENTED",
                scope="quoted, named",
                recorded_on="2026-08-01",
            ),
            ConsentRecord("moderator", "UNRECORDED"),
        ),
    )


@pytest.fixture
def registry_digest_value() -> str:
    return registry_digest(CONSENT_RULES)
