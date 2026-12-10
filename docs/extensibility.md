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

The whole family must retain at least one rule (`check_kind_coverage`). The
digest changes on any edit — that is the drift signal working, not a bug.

## Adding a recorded state

Extend `ConsentState` in `enums.py` and the gloss map in
`figures/plates.py`. The plate coverage guard fails the figure build until
the gloss exists, so a new state cannot ship without its printed meaning.
Update `ACCEPTED_STATES` (derived — it follows the enum automatically) and
any manuscript prose that names the state set.

## Adding an intake disposition

Extend `IntakeCode`, the gloss map, and the classification in
`intake.py`. The coverage guard again refuses an unglossed member.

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
