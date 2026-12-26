# scripts

Build and check scripts. The fixed-argument gates reject argv through `_cli.py`;
the standard and API-document scripts accept explicit flags. Logic usually
lives in `src/violet_line/`; these scripts orchestrate, while
`check_distribution.py` keeps its installed-environment checks script-local.

| Script | Purpose | Delegates to | Command |
|--------|---------|--------------|---------|
| `build_figures.py` | Rebuild `output/figures/` from the registry | `violet_line.figures.build_figures()` | `uv run python scripts/build_figures.py` |
| `check_registry.py` | Run the structural invariant battery over the live registry | `violet_line.all_invariants()`, `violet_line.registry_digest()` | `uv run python scripts/check_registry.py` |
| `check_distribution.py` | Validate an installed wheel or sdist in an isolated environment | Self-contained (uses the installed `violet_line` package) | isolated environment's `python scripts/check_distribution.py` |
| `gen_formalism_ledger.py` | Regenerate `data/formalism_claim_ledger.json` | `violet_line.formalism_ledger.build_ledger()` | `uv run python scripts/gen_formalism_ledger.py` |
| `gen_release_artifacts.py` | Regenerate synthetic vectors and envelopes | `violet_line.release_artifacts.build_release_artifacts()` | `uv run python scripts/gen_release_artifacts.py` |
| `check_publication.py` | Check versions, manuscript, claim map and vectors | `violet_line.publication.publication_issues()` | `uv run python scripts/check_publication.py` |
| `check_versioning.py` | Check pyproject, package/version.py, CITATION, manuscript config, and changelog versions | Self-contained (`--root`) | `uv run python scripts/check_versioning.py --root .` |
| `build_api_docs.py` | Generate or check `docs/api/index.md` from the package AST | Self-contained (`--write`, `--check`) | `uv run python scripts/build_api_docs.py --check` |
| `standard_manuscript.py` | Validate manuscript sources; render Markdown/HTML and check the render manifest offline | Self-contained (`--root`, `--output-dir`, `--formats`, `--validate-only`, `--check`) | `uv run python scripts/standard_manuscript.py --root . --validate-only` |
| `render_manuscript.py` | Invoke the isolated external engine | `violet_line.rendering.render_manuscript()` | `uv run python scripts/render_manuscript.py` |
| `gen_release_packet.py` | Write the dated release packet from local receipts | `violet_line.release_report.write_release_packet()` | `uv run python scripts/gen_release_packet.py` |
