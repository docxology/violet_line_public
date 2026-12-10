# STANDALONE — violet_line

The Violet Line is built to run alone. Every gate below passes in a checkout
with no sibling line projects, no line_set, and no witness_register present.

## What standalone means here

- `uv sync` resolves from this repo's own `pyproject.toml` only.
- `uv run pytest tests/` runs the full suite; coverage of `src/` is >= 90%
  and depends on no sibling.
- `uv run ruff check src tests scripts` is clean.
- `uv run python scripts/build_figures.py` writes deterministic SVG+PNG
  figures and `output/figures/figure_registry.json` using only the live
  package. Rasterization requires `rsvg-convert` (librsvg) on PATH; the
  failure names the missing prerequisite rather than emitting a placeholder.
- `uv run python scripts/check_registry.py` runs the invariant battery.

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
