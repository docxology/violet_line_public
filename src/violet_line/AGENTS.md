# AGENTS.md — violet_line/src/violet_line

The Violet Line package: a consent ledger of affected parties per
project. Design invariant (from `__init__.py`): absence of consent is
RECORDED (UNRECORDED state), never inferred; never a proxy for consent
or a permission-scraping mechanism.
Modules: `enums.py`, `envelope.py` (report-envelope builder),
`evaluator.py`, `intake.py` (fail-closed staged intake), `invariants.py`,
`records.py`, `registry.py`, `serialization.py`, `version.py`,
`coverage.py`, `declarations.py`, `history.py`, `identity.py`,
`obligations.py`, `privacy.py`, `submission.py` (bounded JSON/file
intake), `publication.py`, `release_artifacts.py`, `release_report.py`,
`formalism_ledger.py`, `rendering.py`, and `figures/`.
Review verdicts: ACCOUNTED / UNACCOUNTED / OUT_OF_SCOPE.