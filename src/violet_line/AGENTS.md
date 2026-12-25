# AGENTS.md — violet_line/src/violet_line

The Violet Line package: a consent ledger of affected parties per
project. Design invariant (from `__init__.py`): absence of consent is
RECORDED (UNRECORDED state), never inferred; never a proxy for consent
or a permission-scraping mechanism.

Modules and packaged files: `__init__.py` (public exports including
`LINE_SET_BINDING`), `__main__.py` (module entry point), `cli.py`
(installed `violet-line` CLI), `affected-parties.json` (packaged synthetic
input), `py.typed` (typing marker), `enums.py`, `envelope.py`
(report-envelope builder requiring registry-version identity and a nonempty
digest), `evaluator.py`, `intake.py` (fail-closed staged intake and shared
`calendar_date`), `invariants.py`, `records.py`, `registry.py`,
`serialization.py`, `version.py`, `coverage.py`, `declarations.py`,
`history.py`, `identity.py`, `obligations.py` (documentation predicates and
rule flags), `privacy.py` (scope export 1.1), `submission.py` (bounded
JSON/file intake), `publication.py`, `release_artifacts.py`,
`release_report.py`, `formalism_ledger.py`, `rendering.py`, and `figures/`.
Review verdicts: ACCOUNTED / UNACCOUNTED / OUT_OF_SCOPE.

## Verify

```
uv run --no-sync pytest tests/ --cov=src --cov-report=term
uv run --no-sync ruff format --check src tests scripts
uv run --no-sync ruff check src tests scripts
uv run --no-sync python scripts/check_registry.py
uv run --no-sync python scripts/check_publication.py
uv tool run --from basedpyright==1.40.2 basedpyright --pythonpath .venv/bin/python
```

Run `scripts/check_distribution.py` with an isolated environment's Python after
installing a built wheel or sdist.