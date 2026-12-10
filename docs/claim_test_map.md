# Claim-to-test map and counterexamples

`data/formalism_claim_ledger.json` and `tests/test_formalism_claim_ledger.py`
check declaration/reference bindings and schema shape. They do **not** prove
semantic propositions. The following named behavior tests execute public
interfaces using synthetic inputs; their scope is the canonical decision
contract, not empirical consent or a formal proof system.

| Proposition | Positive behavior test | Adversarial behavior test and counterexample |
|---|---|---|
| Non-permission | `test_named_recording_rule_does_not_require_consent` | `test_withdrawal_requires_declared_date_and_available_note`: an undated withdrawal can satisfy recording-only R1 but cannot satisfy the withdrawal predicate; a date without an available note is also insufficient |
| Fail-closed | `test_V01_to_V10` (V01/V03/V04–V07) | `test_unknown_tags_do_not_prove_nonapplicability`, `test_V18_no_rule_preserves_bad_intake_diagnostic`: unknown tags cannot manufacture no-rule scope; genuine no-rule scope still carries bad intake |
| Declines persist | `test_named_recording_rule_does_not_require_consent` | `test_V12_permutation_changes_input_identity_only`, `test_later_row_cannot_hide_unrecorded_evidence`: another row cannot erase distinct historical evidence |
| Scope travels at declared boundary | `test_downstream_requires_notice_and_withdrawal_is_not_erased` | `test_V14_scope_widening_requires_fresh_documentation`, `test_public_export_requires_referenced_scope`: widened or omitted scope fails at the checked boundary |
| Explicit retirement | `test_positive_replacement_supports_its_own_current_use`, `test_newer_positive_without_explicit_replacement_does_not_retire_use` | `test_explicit_positive_replacement_retires_current_use`: an old positive statement fails at/after its explicit replacement; `test_invalid_positive_supersession_does_not_claim_retirement` preserves unresolved boundaries |
| Unambiguous JSON intake | `test_json_native_replay_retains_distinct_statements_and_source_identity` | `test_duplicate_json_members_cannot_replace_evidence`, `test_non_json_numeric_constants_fail_the_whole_submission`: decoding never overwrites a refusal or silently accepts non-JSON constants |
| Packaged quotation review | `test_worked_review_matrix` | The same synthetic project fails when a declared party's evidence disappears, the use widens, or a dated withdrawal takes effect. |
| Exact-byte command-line transport | `test_cli_report_reference_is_the_digest_of_the_exact_output` | `test_cli_rejected_submission_reports_identity_and_refuses_envelope` confirms the rejected-file report is retained and transport is refused. |

The packet's V01–V10 inputs are UTF-8 JSON in `tests/fixtures/review_cases.json`.
`tests/test_review_contract.py::test_V01_to_V10` adapts them to synthetic R1
(recording-only) or R0 (valid nonempty disjoint known tags), with fixed review
day. V11–V21 and V24 have individually named tests in the same file. V22/V23
are in `tests/test_pinned_consumer.py`, executing the hash-pinned actual shared
consumer. Expected native report bytes are in `data/review_vectors/`, generated
from explicit synthetic declarations by `scripts/gen_release_artifacts.py`.

Additional generated/permutation and malformed-boundary cases enumerate
state/date/input combinations using the standard library. The tests distinguish
ordered intake identity, canonical semantic findings, syntactic transport
admission and substantive documentation coverage. A real negative control
must fail; passing only a reference scan is insufficient.

## Revision record

The original displayed paper date was 2026-08-29. Historical set admission was
reported for 2026-09-01; previous deposit/citation metadata was dated
2026-09-18. The current revision date is in manuscript configuration and
CHANGELOG. The publication-grounded review dated 2026-10-20 arrived on
2026-10-21. Its publication snapshot did not inspect current private code.
The implementation disposition records which findings held in source and
which recommendations were adapted to the repository's contracts.
