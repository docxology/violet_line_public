# How the dated review works

## Staged review

Intake first dispositions each supported submitted record [@def:intake].
The canonical code enum is in the Formalism. Bounded diagnostics preserve
the disposition without echoing a private conversation. Original submissions
remain the submitter's restricted evidence, including items set aside.

Rules match the project's declared tags and evaluate the kept history
[@def:verdict]. The applicable findings list evidence identifiers and
unmet obligations. Coverage compares that history to the declared manifest.
Use predicates check the exact statement, party, material, scope, and
descriptors, including the submitted provenance fields. A kept UNRECORDED
entry leaves the review UNACCOUNTED when rules apply. A recording-only rule
can account for retained declines and withdrawals under its documentation
predicate. The use predicate independently evaluates the declared use.

| Condition, in order | Outcome |
|---|---|
| Registry invalid, empty or digest failure | UNACCOUNTED with registry diagnostics |
| Project, tags, schema or input boundary cannot establish applicability | UNACCOUNTED with report diagnostics |
| Valid nonempty registry; known tags; no applicable rule | OUT_OF_SCOPE, even with no kept records; intake diagnostics retained |
| Applicable rules; no kept records | UNACCOUNTED; each applicable predicate unmet |
| Applicable rules; kept records | ACCOUNTED iff all documentation obligations are met |

This is the compact form of `docs/decision_contract.md`, the normative
plain-text contract. Empty registries remain unsupported under the repository's
fail-closed gate policy. OUT_OF_SCOPE grants no clearance.

## Fail-closed outcomes

An empty scan under applicable rules, a submission entirely set aside under
applicable rules, and an unscorable registry have explanatory diagnostics
[@prop:fail-closed]. The instrument never returns a fabricated value
because it had nothing to score. JSON decoding/file failures are separate
report-level failures. Resource bounds and invalid caller-date errors are
explicit in the canonical contract; unlimited resilience is not claimed.
Shared calendar resolution lives in `violet_line.intake` (`calendar_date` and
`resolve_review_date`).

## Determinism

Sorts happen before emit; no dict or set iteration order reaches a reading
or a digest. Intake preserves submission order by explicit design — order
is part of the submitter's declaration — and this exception is declared in
code and tested, not accidental. Party identifiers are trimmed before
normalization and comparison.

Review identity binds schema and evaluator versions, registry version/content,
review day, project/tag declarations, coverage manifest, ordered raw input,
normalized history and the canonicalization policy. File review additionally
binds exact input bytes. Complete-report hashes remain sensitive to declared
input order; semantic findings do not. Duplicate statement identifiers are
reported for every party that carries the identifier, and ambiguous
supersession remains unresolved. Golden vectors and hash-seed/locale
subprocess checks establish local reproducibility, not universal agreement.
