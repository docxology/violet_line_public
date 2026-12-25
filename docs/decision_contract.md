# Canonical review contract

This contract governs the assessment schema `violet.assessment/3.0`. I review
declared documentation, never consent itself or authority to act. No count,
average, other party, or other color compensates for an unmet obligation.

| Precedence | Registry and applicability | Applicable rules | Kept evidence | Outcome |
|---|---|---|---|---|
| First | Missing, empty, malformed, unsupported registry or registry digest failure | Unknown | Any | UNACCOUNTED with registry diagnostics |
| Second | Malformed project, unsupported submission, unknown/empty/malformed tags, or failed input boundary | Unknown | Any | UNACCOUNTED with report diagnostics |
| Third | Valid nonempty registry and known declared tags | None | Any, including empty or entirely set aside | OUT_OF_SCOPE with explanation and preserved intake dispositions |
| Fourth | Valid determinate applicability | At least one | Empty | UNACCOUNTED; each applicable rule has an unmet obligation |
| Fifth | Valid determinate applicability | At least one | Nonempty | ACCOUNTED iff every applicable predicate has no unmet obligations; otherwise UNACCOUNTED |

A valid zero-rule registry is deliberately unsupported: the repository's
empty-scan gate contract wins over the review's optional zero-rule proposal.
A nonempty synthetic registry with disjoint **known** tags demonstrates proven
non-applicability. The shipped registry matches `writing`; an empty writing
ledger is UNACCOUNTED. OUT_OF_SCOPE is no clearance and never a green light.
Intake always runs before registry and applicability decisions, preserving
one disposition per supported submitted item even when there are no rules.
An invalid registry has no rule findings; that empty collection is not a clean
review. Applicable rules with no evidence each have an UNACCOUNTED finding.

## Separate predicates

`ConsentRule.obligation` selects a documented predicate. The default
`recording` preserves the old constructor for custom recording-only rules;
`required_evidence` names human-inspectable evidence categories, not a parser
that manufactures those categories from arbitrary strings. Every shipped
rule explicitly declares its predicate. Per-rule outputs separate statement
identifiers (`evidence`) from `unmet_obligations`.

| Shipped rule | Predicate | Documentation checked |
|---|---|---|
| affected-parties-named | coverage | Manifest with identification sources, boundary, limitations and records for the declared units |
| ask-before-include | recording_scope | A non-UNRECORDED statement and verbatim scope for each kept party |
| decline-recorded | recording | Recorded states retained, including DECLINED; no consent-only test |
| withdrawal-honored | withdrawal | Recording with a usable declared capture date and effective date (defaulting to capture date), plus an available removal/fencing-note reference for each withdrawal |
| scope-matched | scope | Current-as-reviewed use tied to an exact unretired statement, material, scope and nonempty descriptors; unresolved refusal/withdrawal blocks the use documentation |
| absence-never-inferred | recording | Explicit UNRECORDED remains unsatisfied; an omitted party generates a finding, never an invented statement |
| intermediaries-checked | intermediaries | Available intermediary-note references for each declared record party |
| downstream-visible | downstream | Scope predicate with nonempty descriptors plus destination and scope-reference declarations for each transfer |

All shipped predicates report ambiguous conflicts. Scope and downstream
predicates always reject unresolved conflicts, duplicate statement identities
and invalid supersession, independently of the custom recording-rule flag.
A scope or downstream predicate requires a nonempty descriptor set on both
the matched statement and declared use; an empty descriptor list cannot
establish scope documentation.
A custom recording-only
rule may account for all-declined, all-withdrawn, or mixed recorded states.
That outcome never permits including their material. A recording predicate
need not adjudicate conflicting statements; a conflict-sensitive predicate
fails on the unresolved conflict. Provenance requirements are explicit via
`require_provenance`; mere record keeping does not imply verified evidence.
Reference availability and verification are declarations, not network probes
or an assertion that Violet authenticated a statement.
The withdrawal predicate requires `recorded_on`; an explicit `effective_on`
does not fill an unknown capture date. Intake validates declared dates and
excludes future evidence. Undated withdrawals remain in history and remain
UNACCOUNTED for this predicate even with an available note. A note reference
does not verify actual removal, fencing or prompt action.


## Coverage, history and time

A coverage manifest declares project-scoped party identifiers, identification
sources, the project boundary, limitations and coverage units. An enumerated
cohort checks its enumerated members, not its label. An assertion by a
representative remains unresolved for member coverage. I do not discover the
real affected population. Omitting the manifest reports COVERAGE_UNDECLARED;
the shipped coverage predicate then remains unmet. Unknown populations belong
in the limitations. A changed manifest changes its digest; `previous_digest`
and `change_note` permit an explicit review trail. They do not authenticate
the old manifest. Preserve both versions when contesting a scope change.

The raw submission is an ordered sequence. Intake dispositions and kept
input preserve that order. Party identifiers are trimmed of leading and
trailing whitespace before normalization and comparison; state values are
trimmed and uppercased. Normalized history collapses exact duplicate
statements, sorts annotations and supersession references, and sorts complete
normalized statements. Different scope, material, evidence, date or
identifier means a different statement. Distinct records sharing a statement
identifier produce a diagnostic for every party that carries the identifier;
a supersession reference to a shared identifier remains unresolved rather
than selecting one row. No last-row winner exists. Conflicting same-boundary
states at the same effective date, or where dates are missing, remain
unresolved. Refusals and withdrawals are retained even when later statements
explicitly supersede them. A refusal or withdrawal with an empty material
identifier blocks material-specific use documentation for that party unless a
valid same-boundary supersession retires it; an empty material identifier does
not satisfy a material-specific consent match.

`recorded_on` is when the statement was captured in the ledger, not a finding
about when consent happened. `effective_on` optionally declares a different
effective calendar date; absent that field it defaults to `recorded_on` for
comparison. `provenance.captured_on` dates the referenced capture. Review
excludes a statement if any of these dates is future evidence. Calendar dates
are exactly YYYY-MM-DD, inclusive on the review day, with no time or timezone.
No UTC/local-midnight conversion occurs; the caller supplies the review day.
Undated statements stay visible but cannot satisfy use-specific temporal
documentation. The default review day is the system's local day; reproducible
runs must supply it explicitly.

Supersession references must identify a strictly older effective statement for
the same party, scope and material, with capture dates on both statements.
They never delete the prior statement. A valid explicit replacement retires
the referenced statement from current-use documentation on the replacement's
effective day, including when both statements are CONSENTED and their
descriptors differ. Before that day the replacement is future evidence and
does not retire the prior statement. A newer row without an explicit valid
reference does not retire anything. Invalid, cross-boundary, or ambiguous
references remain unresolved, not evidence of retirement.

A renewal for an exact use requires its own dated scope, material, descriptors
and available verified provenance, with explicit references to prior
refusals/withdrawals. Same-time conflicts remain unresolved. A wider scope
requires a new statement and review; the evaluator never expands text by
interpretation.

## Scope and evidence boundaries

Descriptors use the explicit keys purpose, material, audience, channel,
duration, attribution and onward_sharing. They are annotations supplied with
evidence, not meanings inferred from prose. Exact matching is intentionally
conservative: unrecognized or ambiguous language cannot be broadened. Each
use binds a party, statement identifier, material identifier/digest, verbatim
scope and descriptors. Transfer declarations additionally carry destination
and scope reference. These checks inspect declarations, not an actual remote
recipient or every offline copy. An export naming unavailable scope fails at the export API. `public_scope_export`
emits `violet.scope-notice/1.1`. It accepts a tuple or list of nonblank
Unicode scalar statement identifiers and rejects a bare string, blank
identifier, or other collection shape. Each notice carries the statement's
recorded `state` and a `retired` flag indicating valid explicit supersession in
the reviewed history, alongside the scope, material identifier, and
descriptors. Violet cannot prevent copying outside that boundary.

Use declarations describe current use as of the review day. They have no
historical-use date, and the evaluator does not reconstruct past use or
invent such a date. Retained historical statements alone cannot justify a
current use once explicitly retired.

JSON record and use descriptors must be arrays of two-string arrays, for
example `[["audience", "internal"]]`. Object elements are not shorthand:
neither their keys nor their values become descriptor pairs. Malformed record
descriptors cause that record to be set aside; malformed use descriptor
elements produce declaration diagnostics and cannot establish applicability.
An outer descriptor value that is not an array is malformed at intake.

Provenance distinguishes self-statement, authorized-representative assertion,
and unverified third-party report, with recorder, capture date, reference,
availability and verification status. Even a `verified` declaration is not
Violet's verification of freedom, honesty, authority or lack of coercion.
Witness admission or signing authenticates neither the person's statement nor
their representative's authority. Unavailable evidence is a coverage gap only
where the selected predicate requires it.

## Bounded intake and diagnostics

Text must be UTF-8 encodable; lone surrogate code points are unsupported and
produce bounded diagnostics. Review identity represents rejected Unicode
explicitly rather than crashing during hashing. It never truncates accepted
declaration sequences. Tag collections share the record-count bound.
Rejected integer values use hexadecimal identity tokens, avoiding the host's
decimal-conversion limit while retaining distinct input identities. This is
an encoding of rejected evidence, never a numeric consent measure.

The Python boundary supports inert `ConsentRecord` values and malformed inert
items inside a tuple/list bounded by `MAX_RECORDS`. Text and annotations are
bounded by the exported constants in `violet_line.intake`. Unsupported batch
shape/size becomes INPUT_BOUNDARY_FAILURE in `review_project`; low-level
`run_intake` raises ValueError for such a batch. It does not promise recovery
from arbitrary executable properties or memory exhaustion. The JSON/file API
additionally bounds UTF-8 bytes (`MAX_BYTES`) and decoded depth (`MAX_DEPTH`)
in `violet_line.submission`. Decode/file failures return report-level
diagnostics, never a fabricated valid empty ledger. Both `review_json` and
`review_file` validate the caller's `as_of` before decoding or opening a file,
including malformed JSON, unsupported schemas, and unavailable files. Invalid
caller review dates are API errors, not report diagnostics. Valid review days
are stored as ISO calendar dates on failure reports as well as completed
reviews. Calendar day parsing is owned by `violet_line.intake.calendar_date` and
`resolve_review_date`, shared by evaluator, JSON/file submission, envelope,
and privacy-view checks. Limits are implementation constants, not manuscript measurements.
A bounded diagnostic carries disposition and a usable party identifier, not
the whole private submission. Malformed JSON record objects retain a usable
party identifier when one is present, and distinct malformed raw inputs keep
distinct raw identities. Keep the original evidence in restricted storage for
inspection.
Duplicate JSON object members (including escape-equivalent names) and non-JSON
NaN/Infinity constants reject the whole submission. A later member never
replaces a declared state, availability flag, or collection silently. Repeated
member names in distinct statement objects are ordinary input, not duplicates.

Collections are distinct: ordered intake dispositions, registry diagnostics,
canonical coverage findings, canonical rule findings, and report notes.
Malformed mixed input retains valid statements. All-invalid input is
UNACCOUNTED when rules apply; proven non-applicability takes precedence while
retaining all diagnostics. Strings are serialized as data. HTML presentation
must escape them; the package emits JSON, not executable markup.

## Identity and migration

Schema-1 JSON (or unversioned original input) migrates by adding optional
unknown evidence only. Existing Python constructor fields keep their meaning.
No statement, authority, manifest or date is invented. Outputs intentionally
use assessment schema 3 and evaluator revision `violet.evaluator/3.0`; old
report hashes change. Submission schema 2 and shared envelope schema 1 remain
unchanged. Future submission/envelope versions are unsupported, not equivalent.

The current enum member and serialized family are `RuleKind.HONORING` and
`HONORING`; the current registry identifier is `withdrawal-honored`. Historical
releases used `HONOURING` and `withdrawal-honoured`. There are no current aliases
or dual IDs. Preserve original reports, source declarations, envelopes,
published packets and their original versions/digests instead of rewriting
them as current evidence. Current synthetic vectors/envelopes and figures
must be regenerated together after the vocabulary change.

The review identity binds assessment schema, evaluator and registry version,
registry content digest, review day, project/tag/use/document declarations,
manifest digest, ordered raw-submission digest, normalized-history digest,
normalization policy and canonicalization profile. JSON and file reviews
additionally bind the exact source bytes in `source_file_digest` when the
complete available payload is at most `MAX_BYTES`, including rejected UTF-8,
malformed JSON, excessive nesting, and unsupported schemas. Identical rejected
bytes replay identically; distinct rejected bytes retain distinct source
digests. Rejected whole submissions remain UNACCOUNTED with no registry
digest and cannot be enveloped; a source digest alone is not a completed
review. Unavailable files have no source digest. Oversized inputs also have
no source digest: `review_file` reads at most `MAX_BYTES + 1` bytes to detect
the bound, and that prefix is not the identity of the complete file. Direct
oversized `review_json` payloads are rejected without hashing them.
Canonical rule and coverage findings ignore input ordering; whole-report
hashes intentionally bind ordered input. Canonical
JSON uses UTF-8, sorted keys, compact separators, no Unicode normalization,
and SHA-256. The profile is local, not a claim of cross-implementation
agreement or anonymity. Golden vectors are generated and checked by the
release-artifact gate; hash-seed and locale tests run real subprocesses.

The shared envelope remains `line.report-envelope/1.0`; review identity and
evidence references live in the native report addressed by `report_ref`.
No ignored extension field is invented. The pinned witness consumer checks
shape and keeps outcomes opaque. It does not dereference the report or verify
payload integrity. Violet's report-binding helper checks the report digest,
date, registry, Violet identity, schema and outcome; it is not a signature.
Subject and transport source references are caller declarations, outside that
helper's native-report binding. Enveloping requires a nonempty Unicode scalar
registry digest and a recorded `registry_version` identity matching the
caller's pinned version; an assessment missing either is refused. The
assessment's review day must be a valid `YYYY-MM-DD` calendar date. The
envelope factory requires Unicode scalar strings for both subject and source
references: surrogate code points are rejected rather than repaired or
normalized. Empty or whitespace-only subject strings remain allowed. Source
references must be nonblank strings supplied in a tuple or list; bare strings,
bytes, mappings, and other container shapes are rejected. The factory detaches
references to a tuple, preserving their order, duplicates, and exact text.
Each canonical export returns a fresh list, so neither caller-owned lists nor
exported lists can mutate the frozen envelope. Native record-intake size limits
are not additional transport limits. These checks do not sanitize disclosures,
change custom-registry export policy, or establish consent or permission.
Sibling admission remains a maintainer step.
