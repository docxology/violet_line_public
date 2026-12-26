# Getting started — violet_line

Python >= 3.11 and uv; `uv sync --locked` installs the locked environment (CI tests Python 3.11 through 3.15).

## Repository layout

- `docs/` — documentation, guides, manuscript, API notes, release notes
- `tests/` — test suite
- `.github/workflows/` — continuous integration
- stack manifest: `pyproject.toml`

## First checks

```bash
uv run --no-sync pytest tests/
python scripts/check_versioning.py --root .
python scripts/standard_manuscript.py --root . --validate-only
```

See [../verification.md](../verification.md) for what each command proves and
[../repository-standard.md](../repository-standard.md) for the standard.
