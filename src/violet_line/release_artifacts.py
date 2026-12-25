"""Reproduce synthetic integration vectors; generated examples are not live consent."""

from __future__ import annotations

import json
from pathlib import Path

from . import (
    AffectedProject,
    ConsentRecord,
    CoverageManifest,
    CoverageParty,
    __version__,
    canonical_assessment,
    ledger_envelope,
    review_project,
)

ROOT = Path(__file__).resolve().parents[2]


def generated_artifacts() -> dict[str, str]:
    result = {}
    for name, records, subject in (
        (
            "violet_line_worked",
            (
                ConsentRecord("A", "CONSENTED", "quoted, named", "2026-08-01"),
                ConsentRecord("B", "UNRECORDED"),
            ),
            "violet-synthetic-study",
        ),
        (
            "violet_line_same_subject",
            (ConsentRecord("A", "DECLINED", "excluded", "2026-08-01"),),
            "lineset-synthetic-shared-subject",
        ),
    ):
        coverage = CoverageManifest(
            tuple(CoverageParty(r.party, "synthetic roster") for r in records),
            "synthetic project",
            ("declared identifiers only",),
        )
        project = AffectedProject(
            "Synthetic release example", records, frozenset({"research"}), coverage
        )
        assessment = review_project(project, as_of="2026-10-20")
        result[f"data/review_vectors/{name}.json"] = (
            canonical_assessment(assessment) + "\n"
        )
        envelope = ledger_envelope(assessment, __version__, subject)
        result[f"data/envelopes/{name}.json"] = (
            json.dumps(
                envelope.canonical(), indent=2, ensure_ascii=False, sort_keys=True
            )
            + "\n"
        )
    return result


def build_release_artifacts(root: Path = ROOT) -> str:
    artifacts = generated_artifacts()
    for relative, body in sorted(artifacts.items()):
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
    return f"generated {len(artifacts)} synthetic release artifacts"


def check_release_artifacts(root: Path = ROOT) -> tuple[str, ...]:
    return tuple(
        relative
        for relative, body in sorted(generated_artifacts().items())
        if not (root / relative).is_file()
        or (root / relative).read_text(encoding="utf-8") != body
    )
