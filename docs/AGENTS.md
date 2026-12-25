# AGENTS.md — violet_line/docs

Documentation for the Violet Line (consent-ledger instrument of the
docxology line-set): `claim_boundaries.md` (what the instrument does and
does not claim), `development.md`, `extensibility.md`,
`decision_contract.md` (normative review contract), `privacy.md`,
`claim_test_map.md`, `publication.md`, plus
`manuscript/` and `releases/`.
The [API guide](api/README.md) maps imports, command options, local outputs,
and the transport envelope to the owning source files.

Docs are part of the claim contract — keep them consistent with
`tests/` (e.g. the formalism claim ledger and claim-to-test map) when editing.
`tests/test_documentation_links.py` checks that relative Markdown links resolve,
that non-cover figure plates are embedded with registered paths and alt text,
and that tracked text contains no machine-local absolute paths.
