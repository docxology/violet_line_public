# Extending the Violet Line

## Adding a consent rule

Append one `ConsentRule` to `_DECLARED_RULES` in
`src/violet_line/registry.py` and add its id to `_OBLIGATIONS` in the same
file (`CONSENT_RULES` is derived from both; an unlisted id raises `KeyError`
at import):

```python
ConsentRule(
    "new-rule-id",
    "Short title",
    "What the ledger must do.",
    frozenset({"research"}),        # tags from RULE_TAG_VOCABULARY
    ("required_evidence_label",),   # lowercase, snake_case
    RuleKind.RECORDING,
    obligation="recording",         # predicate in obligations.OBLIGATIONS
    require_provenance=False,       # True demands available verified provenance
    conflict_sensitive=True,        # unresolved conflicts block the finding
)
```

Constraints, each enforced by an invariant check that fails closed:

| Field | Constraint | Check |
| --- | --- | --- |
| `id` | Distinct, non-blank. | `check_rule_ids_distinct` |
| `title`/`wire` | Non-blank. | `check_rule_fields_populated` |
| `tags` | Non-empty, from `RULE_TAG_VOCABULARY`. | `check_rule_tags_reachable` |
| `required_evidence` | Non-empty tuple of lowercase distinct labels. | `check_evidence_labels_matchable` |
| `kind` | A real `RuleKind` member. | `check_rule_kind_valid` |
| `obligation` | A predicate name in `obligations.OBLIGATIONS`. | `check_rule_fields_populated` and evaluator registry shape |
| `require_provenance`, `conflict_sensitive` | Real booleans. | `check_rule_fields_populated` and evaluator registry shape |

The whole family must retain at least one rule (`check_kind_coverage`). The
digest changes on any edit — that is the drift signal working, not a bug.

## Documentation predicates and flags

`src/violet_line/obligations.py` owns the predicate vocabulary
(`OBLIGATIONS`) and the `rule_finding` dispatch. The shipped registry maps each
rule id through `_OBLIGATIONS` in `registry.py` to one of `recording`,
`coverage`, `recording_scope`, `withdrawal`, `scope`, `intermediaries`, or
`downstream`. Adding a new predicate means adding its name to `OBLIGATIONS`
and implementing its branch in `rule_finding`; matching rules to project tags
still stays in `evaluator.py`.

Two per-rule flags tune predicate behavior. `require_provenance=True` requires
every kept record to have available, verified, non-third-party provenance.
`conflict_sensitive=True` makes unresolved same-boundary conflicts, duplicate
statement identifiers, and unresolved supersession block the finding. Scope
and downstream predicates enforce those conflict checks independently of the
flag and require a nonempty descriptor set on the statement and declared use.
Shipped rules declare `conflict_sensitive=True`; the default constructor values
remain `require_provenance=False` and `conflict_sensitive=False` for custom
recording-only rules.

## Adding a recorded state

Extend `ConsentState` in `enums.py` and the gloss map in
`figures/plates.py`. The plate coverage guard fails the figure build until
the gloss exists, so a new state cannot ship without its printed meaning.
Update `ACCEPTED_STATES` (derived — it follows the enum automatically) and
any manuscript prose that names the state set.

## Adding an intake disposition

Extend `IntakeCode`, the gloss map, and the classification in
`intake.py`. The coverage guard again refuses an unglossed member. Intake
glosses must describe the actual checks: malformed party, state, scope,
identity, annotations, provenance, or non-record values; and date validation
on `recorded_on`, `effective_on`, and `provenance.captured_on`. Shared calendar
resolution lives in `intake.calendar_date` and `resolve_review_date`; reuse it
for new date fields.

## What extension never touches

`evaluator.py` matches rules by tag and needs no edit for a new rule;
`serialization.py` digests whatever the registry holds; `envelope.py` is
per-assessment. If adding a rule requires editing the evaluator, stop and
ask whether the thing being added is a consent rule at all.

## Adding a further color to the line set

Not this repo's decision. Prepare `data/binding_declaration.json` here;
admission happens in line_set per its `docs/extensibility.md`. The set's
four opus stages are allocated, so any new color is stageless
(`opus_stage=None`) by design — a constraint, and the correct outcome.
