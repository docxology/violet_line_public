# Verification — violet_line

These commands run from a clean checkout and prove the repository-standard and
repository-specific surfaces without network access (install the stack
dependencies first as described in the README or `docs/guides/getting-started.md`).

## Commands and what they prove

```bash
uv run --no-sync pytest tests/
uv run --no-sync python scripts/check_versioning.py --root .
uv run --no-sync python scripts/standard_manuscript.py --root . --validate-only
uv run --no-sync python scripts/build_api_docs.py --check
uv run --no-sync python scripts/check_registry.py
uv run --no-sync python scripts/check_publication.py
uv run --no-sync ruff check src tests scripts
uv run --no-sync python -m pytest --noconftest tests/test_repository_standard.py -q
```

| Surface | Verified by |
| --- | --- |
| Repository tests | `uv run --no-sync pytest tests/` |
| Registry invariants | `uv run --no-sync python scripts/check_registry.py` |
| Publication consistency | `uv run --no-sync python scripts/check_publication.py` |
| Lint | `uv run --no-sync ruff check src tests scripts` |
| Versioning | `uv run --no-sync python scripts/check_versioning.py --root .` — version matches `pyproject.toml`, `CITATION.cff`, `CHANGELOG.md`, manuscript `paper.version`, and package `__version__` resolved from `src/violet_line/version.py` |
| Manuscript sources | `uv run --no-sync python scripts/standard_manuscript.py --root . --validate-only` — listed sections exist, are non-empty, and contain no unresolved `{{token}}`/`<<TOKEN>>` placeholders |
| Rendered manuscript check (optional offline render) | `uv run --no-sync python scripts/standard_manuscript.py --root . --formats md,html` then `uv run --no-sync python scripts/standard_manuscript.py --root . --check` — outputs match `output/manuscript/render_manifest.json` digests |
| API docs | `uv run --no-sync python scripts/build_api_docs.py --check` compares `docs/api/index.md` with generator output |
| Repository-standard tests | `uv run --no-sync python -m pytest --noconftest tests/test_repository_standard.py -q` — required files, docs layout, README surfaces, manuscript contract, version alignment, and CI workflow presence |
| External compliance audit | `python scripts/check_compliance.py --root <repo>` from `docxology/template_docxology_public` — all required checks of the docxology public-repository standard |

CI runs `uv run --no-sync pytest tests/` with branch coverage, Ruff, basedpyright, registry/ledger/publication checks, and wheel/sdist smoke tests. The compliance job adds versioning, manuscript validation, API-doc freshness, and `tests/test_repository_standard.py`.

CI runs the commands above in `.github/workflows/`.

## Expected results

Version 0.6.0 is consistent across `pyproject.toml`, `src/violet_line/version.py` (re-exported as `violet_line.__version__`), `CITATION.cff`, `docs/manuscript/config.yaml`, and `CHANGELOG.md`. The manuscript validator reports all checks passing;
the repository-standard tests pass; the repository's own test suite passes as
recorded in its CI or local run. Do not hand-edit generated artifacts such as
`docs/api/index.md` or `output/manuscript/render_manifest.json`.
