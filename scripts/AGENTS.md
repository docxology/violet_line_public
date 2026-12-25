# AGENTS.md — violet_line/scripts

Thin CLI entry points (each takes NO options/arguments — argv is rejected;
see `_cli.py` shared argument guard):
- `build_figures.py` — rebuild `output/figures/` from the registry.
- `check_registry.py` — run the structural invariant battery over the live registry.
- `check_distribution.py` — validate an installed wheel or sdist in an isolated environment.
- `gen_formalism_ledger.py` — generate the formalism claim ledger.
- `gen_release_artifacts.py` — regenerate synthetic vectors and envelopes.
- `check_publication.py` — check versions, manuscript, claim map and vectors.
- `render_manuscript.py` — invoke the isolated external engine.
- `gen_release_packet.py` — write the dated release packet from local receipts.
Logic usually lives in `src/violet_line/`; these scripts orchestrate, while
`check_distribution.py` keeps its installed-environment checks script-local.