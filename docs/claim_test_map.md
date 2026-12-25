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
| Scope export 1.1 | `test_privacy_export_schema_state_and_retirement` | `test_privacy_export_rejects_malformed_statement_ids`, `test_privacy_export_rejects_missing_and_ambiguous_statement_ids`, `test_privacy_export_retirement_requires_valid_supersession`: bare strings, blank IDs, ambiguous references and invalid retirement fail closed |
| Explicit retirement | `test_positive_replacement_supports_its_own_current_use`, `test_newer_positive_without_explicit_replacement_does_not_retire_use` | `test_explicit_positive_replacement_retires_current_use`: an old positive statement fails at/after its explicit replacement; `test_invalid_positive_supersession_does_not_claim_retirement` preserves unresolved boundaries |
| Party normalization and duplicate findings | `test_padded_party_identifiers_match_across_record_manifest_use_documentation`, `test_intake_findings_trim_usable_party_for_kept_and_set_aside` | `test_duplicate_statement_ids_across_parties_and_ambiguous_supersession`, `test_empty_material_withdrawal_blocks_material_specific_use`, `test_empty_material_withdrawal_is_not_validly_superseded_across_material_boundary`: duplicate identifiers are reported per party and ambiguous supersession or empty-material boundaries remain unresolved |
| Shared calendar resolution | `test_shared_review_date_resolution_alias` | `test_intake_validates_all_date_types_before_parsing_or_future`, `test_datetime_is_not_a_calendar_day`, `test_invalid_review_day_is_an_api_error_before_decode` |
| Unambiguous JSON intake | `test_json_native_replay_retains_distinct_statements_and_source_identity` | `test_duplicate_json_members_cannot_replace_evidence`, `test_non_json_numeric_constants_fail_the_whole_submission`, `test_malformed_json_records_keep_trimmed_party_and_distinct_identity`: decoding never overwrites a refusal or silently accepts non-JSON constants; malformed records keep usable party identity and distinct raw identity |
| Envelope transport preconditions | `test_envelope_matches_assessment_roundtrip`, `test_factory_preserves_reference_text_order_and_canonical_payload` | `test_envelope_refuses_missing_digest`, `test_envelope_builder_rejects_malformed_assessment`, `test_envelope_builder_requires_assessment_record`, `test_envelope_builder_rejects_malformed_registry_version`, `test_envelope_matches_requires_identity_and_digests` |
| Packaged quotation review | `test_worked_review_matrix` | The same synthetic project fails when a declared party's evidence disappears, the use widens, or a dated withdrawal takes effect. |
| Exact-byte command-line transport | `test_cli_report_reference_is_the_digest_of_the_exact_output`, `test_cli_envelope_multiple_source_refs_canonical_bytes` | `test_cli_rejected_submission_reports_identity_and_refuses_envelope`, `test_cli_invalid_as_of_exits_two_without_output`, `test_cli_missing_file_report_and_envelope`, `test_cli_envelope_refuses_unscorable_assessment`, `test_cli_missing_required_arguments_exit_two`: rejected-file reports retain identity, invalid invocations exit 2, and transport/install expectations fail closed |
| Documentation and figure integrity | `test_relative_markdown_links_resolve`, `test_figure_plates_are_embedded_in_manuscript`, `test_manuscript_config_cover_alt_matches_plate` | `test_no_machine_local_absolute_paths` rejects machine-local absolute paths in tracked text |
| Isolated renderer wiring | `test_render_manuscript_invokes_engine_with_root_and_cwd` | `test_render_manuscript_requires_environment` refuses missing engine or interpreter variables; rendering runs a real subprocess |
| Formalism ledger derivation | `test_module_derivation_matches_manuscript_and_ledger`, `test_build_ledger_on_tmp_copy` | `test_build_ledger_refuses_empty_formalism` refuses an empty label scan; explicit-path builds remain deterministic |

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

`tests/test_documentation_links.py` also checks figure embedding paths and alt
text against `FIGURE_PLATES`. `tests/test_rendering.py` exercises the real
subprocess adapter with a minimal temporary engine implementation. The figure
tests parse every plate as XML (`test_every_plate_parses_as_svg_xml`), enforce
the legibility floor (`test_every_plate_respects_legibility_floor`), and
require unique labels and nonempty metadata
(`test_plate_names_and_labels_are_unique`,
`test_plates_have_nonempty_alt_and_caption`).

## Revision record

The original displayed paper date was 2026-08-29. Historical set admission was
reported for 2026-09-01; previous deposit/citation metadata was dated
2026-09-18. The current revision date is in manuscript configuration and
CHANGELOG. The publication-grounded review dated 2026-10-20 arrived on
2026-10-21. Its publication snapshot did not inspect current implementation
source. The implementation disposition records which findings held in source
and which recommendations were adapted to the repository's contracts.

The 0.6.0 working edition is dated 2026-12-24 with no version DOI minted; the
prior 0.5.0 edition DOI remains historical. The 2026-12-24 contract hardening
trims party identifiers for normalization and comparison, reports duplicate
statement identifiers for every party, keeps ambiguous supersession
unresolved, blocks material-specific use documentation for empty-material
refusals or withdrawals unless validly superseded, preserves usable party
identifiers and distinct raw identities for malformed JSON records, advances
scope exports to `violet.scope-notice/1.1` with per-notice `state` and
`retired`, requires a recorded registry version identity and nonempty digest
for envelopes, and moves shared calendar parsing to intake. The map above
records the corresponding positive and adversarial cases.
