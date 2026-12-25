# AGENTS.md — violet_line

## Working contract

Violet Line is the standalone consent-ledger instrument in the docxology Line
Set. It installs, tests, checks, builds figures, and renders with zero
siblings present. Sibling absence is an outcome (`NOT_INSTALLED` in the set
reader; `UNACCOUNTED`/`OUT_OF_SCOPE` here), never an exception.

## Invariants

1. Pure standard library at runtime. Dev deps: pytest, pytest-cov, ruff only.
2. No mocking framework anywhere. Exercise absent/failing inputs with plain
   callables, real temp dirs, and fail-closed paths.
3. Fail closed: every gate fails on an empty scan set; intake sets aside
   unknown/malformed input with notes rather than crashing or inventing values.
4. Nothing sorted by accident: sort before emit; no dict/set iteration order
   reaches a reading or digest. (Intake preserves submission order by design.)
5. Claims: underclaim, first person, narrow. `docs/claim_boundaries.md` is the
   register of record. Never hardcode a number or digest the code can derive.
6. Never modify a sibling line project or the line_set / witness_register
   repos. Integration is prepared here (`data/envelopes/`,
   `data/binding_declaration.json`); admission is a maintainer step elsewhere.

## Content contract

- Question: `Who else is affected, and have they agreed?`
- Job: `Consent ledger of affected parties per project; absence of consent
  recorded, never inferred`
- Must not become: `A proxy for anyone's consent or a permission-scraping
  mechanism`
- Opus stage: `None` (stageless by design; the four classical stages are
  allocated — see line_set `docs/extensibility.md`)

## Verify

```
uv sync --locked
uv run --no-sync ruff format --check src tests scripts
uv run --no-sync ruff check src tests scripts
uv run --no-sync pytest tests/ --cov=src --cov-report=term   # all green, cov >= 90
uv tool run --from basedpyright==1.40.2 basedpyright --pythonpath .venv/bin/python
uv run --no-sync python scripts/check_registry.py
uv run --no-sync python scripts/gen_formalism_ledger.py
uv run --no-sync python scripts/check_publication.py
uv run --no-sync python scripts/build_figures.py
```

After installing a built wheel or sdist in an isolated environment, run that
environment's Python on `scripts/check_distribution.py` to verify metadata,
packaged resources, and canonical CLI round-trip output.
