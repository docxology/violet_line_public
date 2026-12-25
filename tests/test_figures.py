"""Deterministic figure plates: legibility floor, coverage guards, output."""

from __future__ import annotations

from importlib.resources import files
from xml.etree import ElementTree

import pytest

from violet_line import review_json
from violet_line.enums import ConsentState, IntakeCode, LedgerStatus, RuleKind
from violet_line.figures.canvas import (
    MIN_TEXT_SIZE,
    open_canvas,
    rect,
    text,
)
from violet_line.figures.plates import (
    FIGURE_PLATES,
    INTAKE_GLOSS,
    KIND_GLOSS,
    STATE_GLOSS,
    STATUS_GLOSS,
    WORKED_REVIEW_DAY,
    question_plate,
)


def test_at_least_three_plates() -> None:
    assert len(FIGURE_PLATES) >= 3


def test_glosses_cover_enums_exactly() -> None:
    assert set(STATE_GLOSS) == set(ConsentState)
    assert set(INTAKE_GLOSS) == set(IntakeCode)
    assert set(STATUS_GLOSS) == set(LedgerStatus)
    assert set(KIND_GLOSS) == set(RuleKind)


def test_every_plate_renders_svg() -> None:
    for plate in FIGURE_PLATES:
        svg = str(plate.render())
        assert svg.startswith("<svg ")
        assert svg.rstrip().endswith("</svg>")


def test_every_plate_parses_as_svg_xml() -> None:
    for plate in FIGURE_PLATES:
        root = ElementTree.fromstring(str(plate.render()))
        assert root.tag.endswith("svg")
        texts = [node for node in root.iter() if node.tag.endswith("text")]
        assert texts, plate.name


def test_every_plate_respects_legibility_floor() -> None:
    for plate in FIGURE_PLATES:
        root = ElementTree.fromstring(str(plate.render()))
        sizes = [
            int(node.attrib["font-size"])
            for node in root.iter()
            if node.tag.endswith("text")
        ]
        assert sizes, plate.name
        assert min(sizes) >= MIN_TEXT_SIZE, plate.name


def test_plate_names_and_labels_are_unique() -> None:
    names = [plate.name for plate in FIGURE_PLATES]
    labels = [plate.label for plate in FIGURE_PLATES]
    assert len(names) == len(set(names))
    assert len(labels) == len(set(labels))
    assert all(label.startswith("fig:") for label in labels)


def test_plates_have_nonempty_alt_and_caption() -> None:
    for plate in FIGURE_PLATES:
        assert plate.caption.strip(), plate.name
        assert plate.alt.strip(), plate.name
        assert plate.interpretive_claim.strip(), plate.name
        assert plate.epistemic_boundary.strip(), plate.name


def test_question_plate_names_the_refusal() -> None:
    svg = question_plate()
    assert "permission-scraping" in svg
    assert "never inferred" in svg


def test_legibility_floor_enforced() -> None:
    with pytest.raises(ValueError):
        text(0, 0, "too small", MIN_TEXT_SIZE - 1)


def test_canvas_width_cap_enforced() -> None:
    with pytest.raises(ValueError):
        open_canvas(2000, 100)


def test_text_escaping() -> None:
    svg = text(0, 0, 'a & b < c > d " e', MIN_TEXT_SIZE)
    assert "a &amp; b &lt; c &gt; d &quot; e" in svg


def test_rect_smoke() -> None:
    assert rect(0, 0, 10, 10).startswith("<rect ")


def test_cover_plate_leads_the_registry() -> None:
    assert FIGURE_PLATES[0].name == "violet_line_cover"


def test_cover_labels_reproduce_the_packaged_worked_review() -> None:
    source = files("violet_line").joinpath("affected-parties.json").read_bytes()
    assessment = review_json(source, as_of=WORKED_REVIEW_DAY)
    cover = FIGURE_PLATES[0]
    svg = ElementTree.fromstring(cover.render())
    labels = {node.text for node in svg.findall("{*}text")}
    satisfied = sum(
        finding.status.value == "ACCOUNTED" for finding in assessment.findings
    )
    assert {
        "1  Declared roster",
        "2  Kept statements",
        "3  Rule findings",
        assessment.status.value,
        f"{satisfied} of {len(assessment.findings)} satisfied",
        "No permission is issued",
    } <= labels
    for record in assessment.history:
        assert f"{record.party}  {record.state}" in labels
        assert record.recorded_on in labels
        assert record.state in cover.alt.upper()
