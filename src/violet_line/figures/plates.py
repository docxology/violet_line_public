"""Deterministic Violet Line figure plates.

Each plate derives its content from the live registry and enums at build
time. A rule renamed or a state added without the plates following fails
the build here rather than drifting silently from the manuscript.
"""

from __future__ import annotations

from dataclasses import dataclass
from collections.abc import Callable
from importlib.resources import files
import json
from textwrap import wrap

from ..enums import ConsentState, IntakeCode, LedgerStatus, RuleKind
from ..registry import CONSENT_RULES, RULE_TAG_VOCABULARY
from ..submission import review_json
from .canvas import (
    INK,
    LINE,
    MUTED,
    OK,
    PANEL,
    VIOLET,
    WARN,
    close_canvas,
    line,
    open_canvas,
    rect,
    text,
)

#: Glosses must cover every enum member; the coverage check below makes a
#: new or renamed member fail this build instead of drifting from the
#: manuscript's intake-stage rules.
STATE_GLOSS: dict[ConsentState, str] = {
    ConsentState.CONSENTED: "recorded yes, inside its named scope",
    ConsentState.DECLINED: "recorded no, kept in the ledger",
    ConsentState.WITHDRAWN: "recorded withdrawal; the earlier statement may be absent",
    ConsentState.UNRECORDED: "no statement is recorded; no attitude inferred",
}

INTAKE_GLOSS: dict[IntakeCode, str] = {
    IntakeCode.KEPT: "record enters the ledger as submitted",
    IntakeCode.SET_ASIDE_MALFORMED: "malformed party/state/scope/identity/annotations/provenance or non-record; set aside",
    IntakeCode.SET_ASIDE_UNREADABLE_DATE: "recorded_on, effective_on or provenance.captured_on is not an ISO date; set aside",
    IntakeCode.SET_ASIDE_FUTURE_DATE: "recorded_on, effective_on or provenance.captured_on is after the review date; set aside",
    IntakeCode.SET_ASIDE_UNKNOWN_STATE: "state outside the vocabulary; set aside",
}

STATUS_GLOSS: dict[LedgerStatus, str] = {
    LedgerStatus.ACCOUNTED: "every applicable documentation predicate is satisfied; no permission",
    LedgerStatus.UNACCOUNTED: "an obligation is unmet or applicability is indeterminate",
    LedgerStatus.OUT_OF_SCOPE: "valid nonempty registry, known tags, no applicable rule; no clearance",
}

KIND_GLOSS: dict[RuleKind, str] = {
    RuleKind.NAMING: "who else is affected",
    RuleKind.RECORDING: "what was actually answered",
    RuleKind.HONORING: "what a recorded no or withdrawal obliges",
    RuleKind.BOUNDING: "how far a recorded yes reaches",
}


def _coverage_guard() -> None:
    if set(STATE_GLOSS) != set(ConsentState):
        raise ValueError("STATE_GLOSS must cover exactly the ConsentState members")
    if set(INTAKE_GLOSS) != set(IntakeCode):
        raise ValueError("INTAKE_GLOSS must cover exactly the IntakeCode members")
    if set(STATUS_GLOSS) != set(LedgerStatus):
        raise ValueError("STATUS_GLOSS must cover exactly the LedgerStatus members")
    if set(KIND_GLOSS) != set(RuleKind):
        raise ValueError("KIND_GLOSS must cover exactly the RuleKind members")


def question_plate() -> str:
    """Draw the line's question, job, and refusal as three stacked panels."""

    _coverage_guard()
    parts = open_canvas(1600, 420)
    parts += rect(40, 40, 1520, 100)
    parts += text(
        70, 105, "Who else is affected, and have they agreed?", 40, VIOLET, "700"
    )
    parts += rect(40, 170, 1520, 110)
    parts += text(
        70,
        215,
        "Job: a consent ledger of affected parties per project;",
        26,
        INK,
        "700",
    )
    parts += text(70, 255, "absence of consent is recorded, never inferred.", 26, INK)
    parts += rect(40, 310, 1520, 70, PANEL, WARN)
    parts += text(
        70,
        355,
        "Must never become: a proxy for anyone's consent or a permission-scraping mechanism.",
        24,
        WARN,
        "700",
    )
    parts += close_canvas()
    return parts


def intake_plate() -> str:
    """Draw the staged intake path and every set-aside disposition."""

    _coverage_guard()
    top = 60
    stride = 90
    row_height = 76
    height = top + len(INTAKE_GLOSS) * stride + 180
    parts = open_canvas(1600, height)
    parts += text(
        60,
        45,
        "Staged intake: each bounded submission receives a disposition",
        30,
        VIOLET,
        "700",
    )
    parts += rect(60, top, 620, row_height)
    parts += text(
        90, top + 46, "submitted consent records (in submission order)", 24, INK, "700"
    )
    parts += line(680, top + 38, 760, top + 38, VIOLET)
    y = top
    for code in IntakeCode:
        parts += rect(760, y, 760, row_height)
        kept = code is IntakeCode.KEPT
        parts += text(
            790,
            y + 24,
            code.value,
            22,
            OK if kept else WARN,
            "700",
        )
        for offset, gloss_line in enumerate(wrap(INTAKE_GLOSS[code], width=60)):
            parts += text(790, y + 46 + offset * 19, gloss_line, 18, MUTED)
        y += stride
    fy = y + 30
    parts += rect(60, fy, 1460, 90, PANEL, WARN)
    parts += text(
        90,
        fy + 38,
        "Applicable rules with no kept records return UNACCOUNTED.",
        24,
        INK,
        "700",
    )
    parts += text(
        90,
        fy + 72,
        "Proven no-rule scope returns OUT_OF_SCOPE; diagnostics remain visible.",
        24,
        INK,
    )
    parts += close_canvas()
    return parts


def states_plate() -> str:
    """Draw the four recorded consent states and their meaning."""

    _coverage_guard()
    top = 70
    stride = 90
    height = top + len(ConsentState) * stride + 60
    parts = open_canvas(1600, height)
    parts += text(
        60,
        45,
        "Recorded consent states: only what someone recorded appears here",
        30,
        VIOLET,
        "700",
    )
    y = top
    for state in ConsentState:
        parts += rect(60, y, 1460, 70)
        parts += text(90, y + 44, state.value, 26, VIOLET, "700")
        parts += text(470, y + 44, STATE_GLOSS[state], 22, INK)
        y += stride
    parts += close_canvas()
    return parts


def verdict_plate() -> str:
    """Draw the three overall verdicts with their fail-closed glosses."""

    _coverage_guard()
    top = 70
    stride = 110
    height = top + len(LedgerStatus) * stride + 60
    parts = open_canvas(1600, height)
    parts += text(
        60,
        45,
        "Verdicts: ledger coverage at a review date, not permission",
        30,
        VIOLET,
        "700",
    )
    y = top
    for status in LedgerStatus:
        warn = status is LedgerStatus.UNACCOUNTED
        parts += rect(60, y, 1460, 90, PANEL, WARN if warn else OK)
        parts += text(90, y + 38, status.value, 28, WARN if warn else OK, "700")
        parts += text(90, y + 72, STATUS_GLOSS[status], 22, INK)
        y += stride
    parts += close_canvas()
    return parts


def registry_plate() -> str:
    """Draw the live rule registry grouped by kind with tag counts."""

    _coverage_guard()
    top = 70
    stride = 58
    family_rows = (len(RuleKind) + 1) // 2
    height = top + len(CONSENT_RULES) * stride + 128 + family_rows * 36
    parts = open_canvas(1600, height)
    parts += text(
        60,
        45,
        f"Consent-rule registry: {len(CONSENT_RULES)} rules across {len(RuleKind)} families",
        30,
        VIOLET,
        "700",
    )
    y = top
    for rule in CONSENT_RULES:
        parts += rect(60, y, 1460, 48)
        parts += text(90, y + 32, rule.id, 22, VIOLET, "700")
        parts += text(560, y + 32, rule.title, 20, INK)
        parts += text(1390, y + 32, f"tags: {len(rule.tags)}", 19, MUTED)
        y += stride
    ky = y + 30
    parts += text(60, ky, "Families:", 24, INK, "700")
    for index, kind in enumerate(RuleKind):
        row, column = divmod(index, 2)
        label = f"{kind.value} — {KIND_GLOSS[kind]}"
        parts += text(60 + column * 760, ky + 40 + row * 36, label, 20, MUTED)
    ty = ky + 60 + family_rows * 36
    parts += text(
        60, ty, "Tag vocabulary: " + ", ".join(sorted(RULE_TAG_VOCABULARY)), 20, MUTED
    )
    parts += close_canvas()
    return parts


WORKED_REVIEW_DAY = "2026-10-20"


def cover_plate() -> str:
    """Follow the packaged synthetic submission through its native review."""
    source = files("violet_line").joinpath("affected-parties.json").read_bytes()
    submission = json.loads(source)
    assessment = review_json(source, as_of=WORKED_REVIEW_DAY)

    parts = open_canvas(1600, 730)
    parts += text(60, 82, "VIOLET LINE", 54, VIOLET, "700")
    parts += text(60, 143, "Review an affected-party ledger", 43, INK, "700")
    parts += text(
        60, 196, f"Synthetic quotation review | {assessment.evaluated_as_of}", 29, MUTED
    )
    for x in (60, 580, 1100):
        parts += rect(x, 240, 440, 280)
    for x in (500, 1020):
        parts += line(x, 377, x + 80, 377, VIOLET, 4)
        parts += line(x + 65, 367, x + 80, 377, VIOLET, 4)
        parts += line(x + 65, 387, x + 80, 377, VIOLET, 4)

    parts += text(88, 293, "1  Declared roster", 34, INK, "700")
    for index, party in enumerate(submission["coverage"]["parties"]):
        parts += text(88, 357 + index * 48, f"Party {party['party']}", 32)
    parts += text(88, 475, "Declared demonstration only", 26, MUTED)

    parts += text(608, 293, "2  Kept statements", 34, INK, "700")
    for index, record in enumerate(
        sorted(assessment.history, key=lambda row: row.party)
    ):
        y = 353 + index * 58
        parts += text(608, y, f"{record.party}  {record.state}", 28, INK, "700")
        parts += text(965, y, record.recorded_on or "undated", 24, MUTED, anchor="end")
    use_party = submission["uses"][0]["party"]
    parts += text(608, 475, f"Use declared for {use_party}'s material", 26, MUTED)

    parts += text(1128, 293, "3  Rule findings", 34, INK, "700")
    met = sum(finding.status.value == "ACCOUNTED" for finding in assessment.findings)
    parts += text(1128, 354, f"{met} of {len(assessment.findings)} satisfied", 30, INK)
    parts += text(1128, 410, assessment.status.value, 34, VIOLET, "700")
    parts += text(1128, 475, "Documentation outcome", 26, MUTED)

    parts += rect(60, 560, 1480, 116, "none", LINE)
    parts += text(88, 608, "Input  JSON submission and review day", 29, INK, "700")
    parts += text(
        88, 648, "Output  Findings, retained history and an optional envelope", 29
    )
    parts += text(1512, 648, "No permission is issued", 29, MUTED, anchor="end")
    parts += close_canvas()
    return parts


@dataclass(frozen=True)
class FigurePlate:
    """One deterministic plate and its registered metadata.

    ``label`` is the migrated ``fig:*`` accessibility label: it is what the
    publication engine's figure-registry reader requires and what a
    manuscript anchor ``{#fig:...}`` must match exactly.
    """

    name: str
    label: str
    caption: str
    alt: str
    interpretive_claim: str
    epistemic_boundary: str
    render: Callable[[], str]


FIGURE_PLATES: tuple[FigurePlate, ...] = (
    FigurePlate(
        "violet_line_cover",
        "fig:violet-line-cover",
        "A worked review of the packaged synthetic quotation submission.",
        "Three connected panels show the declared roster, dated kept statements and "
        "documentation findings. Party A's CONSENTED statement covers internal quotation. "
        "Party B has a DECLINED statement. The declared use names A only. The displayed "
        "ACCOUNTED outcome summarizes the satisfied rule findings and issues no permission.",
        "shows how one declared roster, the retained statements and one declared use "
        "produce a dated documentation outcome",
        "the fixture describes synthetic statements and a declared use",
        cover_plate,
    ),
    FigurePlate(
        "violet_question",
        "fig:violet-question",
        "The line's question, job, and the drift it refuses, as three stacked panels.",
        "Three panels: the question 'Who else is affected, and have they agreed?', "
        "the consent-ledger job with absence recorded never inferred, and the "
        "refusal to become a consent proxy or permission scraper.",
        "shows the question, job, and refusal that fix what the instrument is for",
        "the contract is declared here, not enforced by the drawing",
        question_plate,
    ),
    FigurePlate(
        "violet_intake",
        "fig:violet-intake",
        "The intake stage dispositions every submission; set-asides carry notes.",
        "A flow from submitted records to five dispositions: KEPT plus four "
        "set-aside codes (malformed, unreadable date, future date, unknown state), "
        "with the fail-closed rule for empty scans stated below.",
        "shows how intake dispositions every submission, including the set-asides",
        "a set-aside says the record could not be read under the declared rules, "
        "not that the submitter or the submission is at fault",
        intake_plate,
    ),
    FigurePlate(
        "violet_states",
        "fig:violet-states",
        "The four ledger states; UNRECORDED records absence without inventing it.",
        "Four rows: CONSENTED, DECLINED, WITHDRAWN, and UNRECORDED, each with "
        "its gloss; the UNRECORDED row states that absence is recorded, never inferred.",
        "shows the four recorded consent states and their glosses",
        "UNRECORDED is a ledger state about records, never a claim about what "
        "an unrecorded party would say",
        states_plate,
    ),
    FigurePlate(
        "violet_verdicts",
        "fig:violet-verdicts",
        "ACCOUNTED, UNACCOUNTED, and OUT_OF_SCOPE, each with its gloss.",
        "Three rows with the verdict nouns and their fail-closed glosses, "
        "including the note that OUT_OF_SCOPE is an outcome, not an error.",
        "shows the three overall verdicts with their fail-closed glosses",
        "a verdict counts ledger coverage at a pinned digest and date; it is "
        "not consent, permission, or a judgment of persons",
        verdict_plate,
    ),
    FigurePlate(
        "violet_registry",
        "fig:violet-registry",
        "The live rules grouped by family, with tag counts and vocabulary.",
        f"A table of the {len(CONSENT_RULES)} consent rules with titles and tag "
        "counts, followed by the four rule families and the reviewed tag vocabulary.",
        "shows the live consent rules grouped by family with their tag counts",
        "the registry digest pins rule content; it does not certify the rules "
        "were reviewed or are followed",
        registry_plate,
    ),
)
