# AGENTS.md — violet_line/tests

Test suite (pytest, `conftest.py` provided). Covers: envelope files and
fail-closed intake (`test_envelope_files.py`, `test_intake.py`), the
claim/binding ledgers (`test_binding_declaration.py`,
`test_claim_ledger.py`, `test_formalism_claim_ledger.py`), evaluator and
registry (`test_evaluator.py`, `test_registry.py`), invariants
(`test_invariants.py`), serialization, public API, figures/build scripts,
the scripts CLI guard, the no-mocks policy (`test_no_mocks.py`), and the
standalone contract (`test_standalone_contract.py`). Run:
`pytest tests/` from the repo root. Run ONE project's tests per pytest
process (conftest basename collisions across projects).