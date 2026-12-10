# AGENTS.md — violet_line/data/envelopes

Violet Line consent-envelope data files (JSON):
`violet_line_worked.json` and `violet_line_same_subject.json`. Each
envelope carries the ten frozen `line.report-envelope/1.0` fields:
line_id, native_status, registry_digest, registry_version, report_ref,
review_date, schema_version, scope_and_nonclaims, source_snapshot_refs
and subject_id. Tested by `tests/test_envelope_files.py`, whose frozen
field set is the reference; `src/violet_line/envelope.py` builds and
checks envelope records from the public API. Edit deliberately —
these are contract fixtures, not scratch data.