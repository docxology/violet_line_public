# Changelog

## [Unreleased]

## 0.6.0 — 2026-12-24

- Harden the native review contract: reject malformed envelope identities,
  registry-version drift, invalid review dates, and malformed record or
  evidence structures at their declared boundaries. Preserve the native
  assessment 3.0, evaluator 3.0, submission 2, and envelope 1 schemas.
- Export the `LINE_SET_BINDING` declaration for cross-line registration and
  keep the packaged synthetic reports, envelopes, and figure metadata current.
- Package `py.typed`, the `python -m violet_line` entry point, Apache-2.0 code
  and CC BY 4.0 prose license notices, complete project metadata, an sdist
  manifest, and an installed-distribution round-trip check. Add continuous
  integration for Python 3.11 through 3.15, branch coverage, type and
  publication gates, a standalone lane, and wheel and sdist verification.
- Expand the publication and release gates: indentation-aware CITATION.cff
  parsing, lockfile and manuscript version alignment, preferred-citation
  edition and date checks, manuscript figure-embedding coverage, nonempty
  render reports, PASS-only registry receipts, and repository-local HEAD
  resolution for release packets.
- Improve the API guide, figure documentation, README quickstart and
  verification commands, and the edition metadata. No version DOI has been
  minted for 0.6.0; the 0.5.0 and 0.1.0 DOIs remain historical references.

## 0.5.0 — 2026-12-10 (released)

- Install the `violet-line` entry point for native reports and transport
  envelopes. Both outputs are canonical UTF-8 bytes and the envelope points
  to the SHA-256 of the exact corresponding report.
- Add an executable synthetic quotation review and controls for missing party
  records, scope changes, declines, withdrawals, and rejected submissions.
  Derive the graphical abstract from the packaged example.
- Record the exact working paper 0.5.0 DOI and preserve the historical 0.1.0
  citation. Compare the ledger with consent-management, provenance, and
  use-policy methods.

## 0.4.0 — 2026-11-09

- Reject bare-string, byte, and mapping envelope reference collections instead
  of treating their contents as provenance. Detach supported tuple/list inputs,
  preserving reference order, duplicates, and exact text.
- Require scalar Unicode subject and reference text at envelope creation;
  references remain nonblank and subjects remain blank-allowed. Keep native
  intake policy, registry-version checks, consent authority, valid canonical
  payloads, and historical consumer bytes unchanged.
- Convert descriptor pairs only from JSON arrays; object keys cannot manufacture
  scope matches. Preserve distinct malformed-record and use-diagnostic handling.
- Resolve caller review dates before JSON decoding or file-open failure handling,
  so unusable dates remain API errors and failure reports retain a valid day.
- Bind complete available submission bytes at or below the byte limit to their
  exact SHA-256 identity even when rejected. Do not invent identities for
  unavailable files, oversized payloads, or their bounded prefixes; registry-less
  failures still cannot produce envelopes.
- Clarify the opt-in scope export privacy boundary: structured party, recorder,
  and provenance fields are omitted, but scope, material identifiers, and
  descriptor values are copied verbatim and require disclosure review.
- Separate local version/date publication checks from historical DOI references; regenerate current synthetic vectors and envelopes through the native producer without replacing versioned historical companion exports.
- Keep native evaluator, registry, submission, and envelope schemas unchanged.
  Rejected-byte identity intentionally changes affected archives; historical
  artifacts and private source custody are not relabeled.

## 0.3.1 — 2026-11-08

- Documentation-only family orientation: distinguish affected-party consent
  from Copper allocation, Iron recovery, and ongoing Blue care. Keep private
  repository references access-aware; allocation and recovery grant no consent
  or permission and do not compensate for refusals.
- Remove incidental wording and internal-wiring assertions while retaining
  behavioral, schema, and publication-metadata validity checks.
- Update current package/publication metadata while preserving native
  assessment/evaluator 3.0, submission 2, envelope 1, registry content, prior DOI
  ownership, CI policy, private custody, and historical release evidence.
  Current synthetic artifacts require a separate private native refresh.

## 0.3.0 — 2026-11-06

- Emit figure registry 2.0 with canonical `alt_text`, including cover metadata.
  Preserve authored descriptions, historical evidence, native assessment and
  evaluator revision 3.0, and the private/public disclosure boundary.
- Retire an explicitly superseded statement from current-as-reviewed use
  documentation on the replacement's effective day, while retaining both
  statements. No implicit latest-row winner or historical-use date is added.
- Require a usable declared withdrawal capture date (with an optional declared
  effective date) and an available removal/fencing-note reference for the
  withdrawal predicate. Undated statements remain visible; recording-only
  predicates retain their independent semantics.
- Break current native vocabulary to `RuleKind.HONORING` / `HONORING` and
  `withdrawal-honored`, without aliases. Historical releases used `HONOURING`
  and `withdrawal-honoured`; their reports, envelopes and receipts remain
  version-bound historical evidence.
- Advance native assessment schema to `violet.assessment/3.0` and evaluator
  revision to `violet.evaluator/3.0`, independently of package publication
  metadata. Submission schema 2 and shared envelope schema 1 are unchanged.
- Use American English in maintained prose and current envelope nonclaims.
  Published release entries and packets below remain historical records.
- Add boundary, replacement-use, invalid-supersession, withdrawal-date and
  note-availability behavioral regressions; remove an incidental generator
  summary-text assertion.
- Lay out the registry family legend in two columns with derived footer height.
- Exercise writing CLIs in copied-project sandboxes while preserving the parent
  environment; pair valid and invalid arguments with artifact and immutability
  checks, retaining historical and retired-vocabulary negative controls.
- Reject duplicate JSON object members at every nesting level rather than
  silently replacing a declared refusal or withdrawal with a later value.
  Reject non-JSON NaN/Infinity constants as whole-submission decode failures.
- Refresh current synthetic reports and envelopes with package version 0.3.0;
  native assessment/evaluator 3.0, submission 2 and envelope 1 stay independent.
  Keep historical packets and pinned consumer bytes unchanged. The retained
  DOI identifies the previous deposit, not a new public release or deposit.

## 0.2.0 — 2026-10-21

- Resolve outcome precedence: invalid/empty registries and indeterminate
  applicability fail closed; proven no-rule scope preserves intake diagnostics.
- Add declared affected-party manifests, retained statement history, explicit
  recording/scope/withdrawal/transfer predicates and provenance references.
- Add bounded JSON/file intake, full review identities, disclosure-aware scope
  exports, pinned witness-consumer tests and reproducible synthetic vectors.
- Strengthen report-envelope binding and empty registry gates; synchronize
  manuscript, examples, figure semantics, claim boundaries and publication gates.
- Original manuscript date: 2026-08-29. Historical set admission was reported
  2026-09-01; the previous citation/deposit metadata was dated 2026-09-18.
  Those later additions did not belong to the original displayed paper date.
  The publication-grounded review dated 2026-10-20 was implemented in this revision.
- Keep the last verified previous DOI; a new Zenodo version is Daniel's
  reserve-first publication step, separate from the software release.

## 0.1.0 — 2026-08-29

Initial release of the Violet Line, the consent-ledger colour of the
docxology line-set.

- Versioned consent-rule registry (8 rules across 4 families).
- Fail-closed staged intake with set-aside codes and notes.
- Executable review returning ACCOUNTED / UNACCOUNTED / OUT_OF_SCOPE.
- Deterministic figure builders (5 plates) with artifact digests.
- line.report-envelope/1.0 envelope support for the witness register.
- Prepared binding declaration for line_set admission (working_position
  null; assigned at admission).
