# Violet Line interfaces

Use Violet Line to compare a declared consent ledger with documented review
rules at a stated date. Read the [decision contract](../decision_contract.md)
for applicability, coverage, and supersession, and the
[privacy guide](../privacy.md) before handling outputs. An assessment records
documentation coverage and gaps. Authority and disclosure decisions remain
with the people responsible for the work.

## Reading and reporting

| Interface | Inputs and result |
| --- | --- |
| `review_project(project, rules=CONSENT_RULES, *, as_of=None)` | Read an `AffectedProject` and return a `LedgerAssessment` with rule and coverage findings, intake dispositions, history, and identity. Use an explicit ISO calendar day or `datetime.date` for repeatable review. Omitting the day uses the local calendar day. [Evaluator](../../src/violet_line/evaluator.py) |
| `run_intake(records, *, as_of)` | Take a bounded list or tuple and a `datetime.date`. Return `(kept, dispositions)`: kept accepted submissions and one disposition finding per input, both in input order. A KEPT disposition emits both a kept record and a KEPT finding; a set-aside emits only its finding. An invalid batch raises `ValueError`; the evaluator records the batch failure in its assessment. [Intake](../../src/violet_line/intake.py) |
| `calendar_date(value)` and `resolve_review_date(as_of)` | Validate an exact `YYYY-MM-DD` calendar day or resolve `None`, ISO text, or `datetime.date` for a review. These shared helpers in [intake](../../src/violet_line/intake.py) are reused by evaluator, JSON/file submission, envelope, and privacy-view checks. |
| `review_json(payload, *, as_of)` and `review_file(path, *, as_of)` | Read a versioned UTF-8 JSON submission from bytes or a filesystem path at the supplied ISO day. Reject duplicate object keys and non-JSON numeric constants as decode failures. Preserve the exact source-byte digest for in-limit bytes, including rejected payloads. Malformed JSON record objects retain usable party identifiers and distinct raw identities where available. Unavailable and oversized inputs supply no source-file digest. [Submission adapter](../../src/violet_line/submission.py) |
| `canonical_assessment(assessment)` and `assessment_digest(assessment)` | Produce the canonical native report JSON text and its SHA-256 identity. Treat the full report as restricted because it retains history, scopes, and provenance. `canonical_registry(rules)` and `registry_digest(rules)` serve the rule registry. [Serialization](../../src/violet_line/serialization.py) |
| `ledger_envelope(assessment, registry_version, subject_id, source_snapshot_refs=())` | Build the `line.report-envelope/1.0` transport record from a scorable assessment and its pinned package version. The assessment must carry a nonempty registry digest and a recorded `registry_version` identity matching the caller-supplied version; its review day must be a valid `YYYY-MM-DD` date. `LedgerEnvelope.canonical()` returns the wire mapping. Source references are caller-supplied, nonblank Unicode scalar strings in a list or tuple, retained in order. Review the supplied subject and references for disclosure. [Envelope](../../src/violet_line/envelope.py) |
| `envelope_matches_assessment(envelope, assessment)` | Compare the envelope's line, schema, status, nonclaims, applicable registry identity, registry version, report reference, and review date to the native assessment. The caller remains responsible for checking the subject and source references. [Envelope identity check](../../src/violet_line/envelope.py) |
| `public_scope_export(assessment, statement_ids)` | Return an opt-in `violet.scope-notice/1.1` for named statement identifiers supplied as a tuple or list of nonblank Unicode scalar strings; a bare string or blank identifier is rejected. The export deduplicates and sorts the requested IDs. Each distinct ID must name exactly one history row; missing scope/material raises `ValueError`. Each notice carries the statement's recorded `state` and a `retired` flag for valid explicit supersession alongside its material identifier, scope, and descriptors. Review all of these for disclosure because their values are preserved verbatim. `RestrictedEvidence.retention_until` requires a valid date, and `RestrictedEvidence.resolve(reader)` enforces local reader membership and supports a tombstone view. [Privacy views](../../src/violet_line/privacy.py) |

The internal decision phases have separate owners in
[declarations](../../src/violet_line/declarations.py),
[coverage](../../src/violet_line/coverage.py), [history](../../src/violet_line/history.py),
and [obligations](../../src/violet_line/obligations.py). The obligations module
owns the predicate vocabulary and per-rule provenance/conflict flags; the
[identity module](../../src/violet_line/identity.py) owns the canonical
identity helpers used by the native assessment.

## Package exports

| Owning module | Names importable from `violet_line` |
| --- | --- |
| package root ([`__init__.py`](../../src/violet_line/__init__.py)) | `LINE_SET_BINDING` (`line-set-binding/1` declaration naming the vocabulary enums, registry, and digest helper) |
| [`enums`](../../src/violet_line/enums.py) | `ConsentState`, `IntakeCode`, `LedgerStatus`, `RuleKind`, `RuleStatus` |
| [`envelope`](../../src/violet_line/envelope.py) | `ENVELOPE_SCHEMA`, `LedgerEnvelope`, `SCOPE_AND_NONCLAIMS`, `VIOLET_LINE_ID`, `envelope_matches_assessment`, `ledger_envelope` |
| [`evaluator`](../../src/violet_line/evaluator.py) | `review_project` |
| [`intake`](../../src/violet_line/intake.py) | `ACCEPTED_STATES`, `run_intake` |
| [`invariants`](../../src/violet_line/invariants.py) | `RegistryCheck`, `all_invariants`, `check_evidence_labels_matchable`, `check_kind_coverage`, `check_registry_digest_computable`, `check_rule_fields_populated`, `check_rule_ids_distinct`, `check_rule_kind_valid`, `check_rule_tags_reachable`, `invariants_hold` |
| [`privacy`](../../src/violet_line/privacy.py) | `RestrictedEvidence`, `public_scope_export` |
| [`records`](../../src/violet_line/records.py) | `AffectedProject`, `ConsentRecord`, `ConsentRule`, `CoverageFinding`, `CoverageManifest`, `CoverageParty`, `Documentation`, `EvidenceReference`, `IntakeFinding`, `LedgerAssessment`, `RuleFinding`, `UseDeclaration` |
| [`registry`](../../src/violet_line/registry.py) | `CONSENT_RULES`, `RULE_TAG_VOCABULARY`, `registry_ids` |
| [`serialization`](../../src/violet_line/serialization.py) | `assessment_digest`, `canonical_assessment`, `canonical_registry`, `registry_digest` |
| [`submission`](../../src/violet_line/submission.py) | `review_file`, `review_json` |
| [`version`](../../src/violet_line/version.py) | `__version__` |

## Installed command and local producers

The [installed entry point](../../pyproject.toml) dispatches to
[`violet_line.cli:main`](../../src/violet_line/cli.py). The package also ships
[`__main__.py`](../../src/violet_line/__main__.py), so `python -m violet_line`
uses the same commands and exit behavior. From a checkout, install the locked
environment with `uv sync --locked` and use `uv run --no-sync violet-line`. A
packaged wheel or sdist can be installed with `pip install`; retrieve its
packaged synthetic input with
`importlib.resources.files("violet_line").joinpath("affected-parties.json")`.

| Command | Inputs and output |
| --- | --- |
| `violet-line --version` | Print the installed package version. |
| `violet-line report SUBMISSION --as-of YYYY-MM-DD` | Write canonical restricted assessment JSON as UTF-8 to standard output. Exits 0 for every accepted invocation, including a rejected, malformed, or unavailable submission; inspect the status and findings. Keep the resulting native report restricted unless disclosure review clears it. |
| `violet-line envelope SUBMISSION --as-of YYYY-MM-DD --subject SUBJECT [--source-ref REFERENCE ...]` | Write a disclosure-reviewable transport envelope as compact canonical UTF-8 JSON to standard output. Optional `--source-ref` values are repeatable reviewed public source declarations retained in `source_snapshot_refs`, not verified evidence. Refuses an unscorable assessment, a missing registry digest, or a mismatched `registry_version` identity with exit 2 and no output. Use a separately reviewed subject and references. |

`report` and `envelope` require a valid calendar date; an invalid date exits 2.
An invalid argument also exits 2. Review the native assessment's status and
findings for the substantive result. The
[synthetic quickstart](../../README.md#quickstart) exercises the installed
command with public example inputs.

The [script index](../../scripts/README.md) lists the fixed-argument local
commands for registry checks, figures, manuscript claims, publication checks,
and release generation; installed-distribution validation is described in the
[development guide](../development.md#installed-distributions). The
[release artifact producer](../../src/violet_line/release_artifacts.py)
writes the synthetic [review vectors and transport envelopes](../../data/README.md).
The envelope is the cross-repository contract. Admission to a downstream
index has its own maintainer and review workflow.

The [figure package](../../src/violet_line/figures/__init__.py) exports
`FIGURE_PLATES`, `FIGURE_REGISTRY_SCHEMA`, `FigurePlate`, `MIN_TEXT_SIZE`,
`build_figures`, and `open_canvas`. Build the native figures before rendering
the manuscript. The [pinned Template procedure](../publication.md#isolated-rendering)
identifies the Stage 03 and Stage 04 commands and the output and provenance
files to retain.

## Generated API index

`docs/api/index.md` is generated from the package source under `src/` by
`scripts/build_api_docs.py --write` (Python AST, no imports). Verify freshness
with `python scripts/build_api_docs.py --check`; never hand-edit the generated
index.

