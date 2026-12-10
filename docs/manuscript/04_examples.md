# Worked review and boundary cases

The packaged `src/violet_line/affected-parties.json` declares two synthetic
parties, A and B, for a quotation review. The `research` tag selects the
shipped research predicates. A has a CONSENTED statement for internal
quotation, recorded on `2026-10-01`, with a synthetic provenance declaration.
B has a DECLINED statement, recorded on `2026-10-04`. The declared use names
only A's material, statement, scope, and audience. At `2026-10-20`, all five
applicable rule findings are ACCOUNTED, as shown in the graphical abstract.
B's statement remains a decline. The review grants no permission.

Generate the example with the installed command. The report retains the named
statement history and exact review identity. The envelope carries the report
digest and the native outcome.

```sh
input=src/violet_line/affected-parties.json
violet-line report "$input" --as-of 2026-10-20 > report.json
violet-line envelope "$input" --as-of 2026-10-20   --subject synthetic-quotation-review > envelope.json
sha256sum report.json
```

Compare the printed SHA-256 to `report_ref` in the envelope. The producer
writes canonical UTF-8 bytes, so the digest covers the file exactly.

## Change one part of the dossier

Keep the same description, tags, and roster. The checked cases below vary
one kind of evidence or the review day. They run through `review_json` in
`tests/test_review_contract.py::test_worked_review_matrix`, except where
the table names a narrower control.

| Change | Result | Decisive observation |
|---|---|---|
| Use the packaged dossier on `2026-10-20` | ACCOUNTED | All five selected predicates are satisfied. B's decline remains in history. |
| Remove B's statement | UNACCOUNTED | The reviewer sees a missing party record in the declared roster. |
| Widen A's use to external quotation on `2026-10-20` | UNACCOUNTED | A's use needs fresh scope documentation. |
| Add an A withdrawal dated `2026-10-20` and review on `2026-10-19` | ACCOUNTED | Intake sets aside the future statement and records the disposition. |
| Review that same submission on `2026-10-20` | UNACCOUNTED | Both statements remain in history. The scope predicate records supersession and the need to review the withdrawal. |
| Change A's statement to DECLINED while the use remains | UNACCOUNTED | The scope predicate flags the refusal for review. |
| Duplicate the top-level `records` member | UNACCOUNTED | Whole-file rejection, an exact bounded input digest, and no envelope. |

The diagnostic identifiers for the missing-party and scope rows are
`MISSING_PARTY_RECORD:B` and `FRESH_SCOPE_DOCUMENTATION_REQUIRED:A`.
The rejected-file control is
`test_cli_rejected_submission_reports_identity_and_refuses_envelope`
in `tests/test_cli.py`.

The recording-only rule R1 illustrates a different declared obligation.
A recorded decline or withdrawal can satisfy recording on its own, as checked
by `test_named_recording_rule_does_not_require_consent`. A withdrawal-specific
predicate independently requires the withdrawal date and an available removal
or fencing note. The reviewer still decides how to act.

For scope precedence, the V18 control uses a valid nonempty rule registry
tagged `data` and the same known `research` tag. The result is OUT_OF_SCOPE
and retains its intake diagnostics. An empty registry or unknown tags produce
UNACCOUNTED. These controls exercise what the code can establish about
applicability.

![A submitted record receives KEPT or one of four labeled set-aside dispositions. The footer distinguishes empty applicable intake from a known tag with no applicable rule.](../../output/figures/violet_intake.png){#fig:violet-intake}

![Three documentation outcomes with their applicability and coverage conditions. An unmet obligation and an indeterminate scope both produce UNACCOUNTED.](../../output/figures/violet_verdicts.png){#fig:violet-verdicts}
