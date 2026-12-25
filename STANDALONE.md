# STANDALONE — violet_line

The Violet Line is built to run alone. Every gate below passes in a checkout
with no sibling line projects, no line_set, and no witness_register present.

## What standalone means here

- `uv sync --locked` resolves from this repo's own `pyproject.toml` and lock
  file only.
- `uv run --no-sync pytest tests/` runs the full suite; coverage of `src/` is
  >= 90% and depends on no sibling, including documentation-link, figure, and
  real-subprocess rendering tests.
- `uv run --no-sync ruff format --check src tests scripts` and
  `uv run --no-sync ruff check src tests scripts` are clean.
- `uv run --no-sync python scripts/build_figures.py` writes deterministic
  SVG+PNG figures and `output/figures/figure_registry.json` using only the
  live package. Rasterization requires `rsvg-convert` (librsvg) on PATH; the
  failure names the missing prerequisite rather than emitting a placeholder.
- `uv run --no-sync python scripts/check_registry.py` and
  `scripts/check_publication.py` run the local invariant and publication gates.
  In an isolated environment with a built wheel or sdist installed,
  `python scripts/check_distribution.py` verifies metadata, packaged
  resources, and canonical CLI round-trip output.
- The package root exports `LINE_SET_BINDING` (`line-set-binding/1`) and ships
  `py.typed`, `__main__.py`, and `affected-parties.json`.

## Rendering

PDF/HTML rendering uses a separately pinned template export with explicit
manuscript and output paths, as described in `docs/publication.md`. The engine
is a build tool, not a sibling-line runtime dependency. Standalone source
gates require no engine; publication additionally requires the external render
and visual checks. Never use another owner's dirty template checkout.

## Sibling integration posture

`data/envelopes/` holds prepared witness-register inputs and
`data/binding_declaration.json` holds the prepared line-set entry. Both are
*inputs to* those repositories, produced by this repo's own API and validated
by this repo's tests against frozen local copies of the target schemas. No
gate imports a sibling, and no sibling path is hardcoded in `src/`.
