# Development

## Layout

- `src/violet_line/` — the package. Pure standard library at runtime.
- `src/violet_line/figures/` — deterministic SVG plates and the build adapter.
- `tests/` — the suite; >= 90% coverage of `src/`, negative controls for
  every gate, a lexical no-mocks guard that scans itself.
- `scripts/` — thin CLI orchestrators; each takes no arguments and rejects
  unexpected argv.
- `data/` — claim ledgers (generated where possible), envelopes, binding.
- `docs/manuscript/` — the project manuscript with formalism blocks.
- `docs/` — this tree; `claim_boundaries.md` is the register of record.

## Environment

```
uv sync --locked
```

Dev dependencies only: pytest, pytest-cov, ruff. Runtime dependencies: none.

## Daily loop

```
uv run pytest tests/ --cov=src --cov-report=term
uv run ruff check src tests scripts
uv run python scripts/build_figures.py
uv run python scripts/check_registry.py
uv run python scripts/gen_formalism_ledger.py
uv run pytest tests/test_formalism_claim_ledger.py
uv run python scripts/gen_release_artifacts.py
uv run python scripts/check_publication.py
uv tool run --from basedpyright==1.40.2 basedpyright --pythonpath .venv/bin/python
```

## Conventions

- Every module docstring bounds what the code does and does not establish.
- Frozen dataclasses for all records; enums for all vocabularies.
- Fail closed: empty scans are outcomes with notes, never exceptions.
- Sort before emit; no dict/set iteration order reaches output or digests.
  (Intake preserves submission order deliberately; that is declared, not
  accidental.)
- No hardcoded numbers the code can derive: claim ledgers re-derive values
  in tests.

## Negative controls

Tests plant bad registries and malformed submissions and assert each check
and gate can fail. A green check that never saw a bad input does not count.

Writing CLI tests use real copied-project sandboxes and preserve the parent
environment for subprocesses. Valid arguments must produce the expected native
artifacts; invalid arguments must leave those artifacts unchanged. Historical
consumer fixtures and retired-vocabulary negative controls remain version-bound.
The registry plate places its family legend in two columns and derives the
footer height from the legend rows.

## Review contract and release

`decision_contract.md` is normative for applicability, obligations, coverage,
history, dates, migration and identity. `privacy.md` bounds public/restricted
views. `claim_test_map.md` names executable positive and adversarial cases.

The added type gate checks the package in basedpyright basic mode (the project
previously declared no type gate). The tool runs in an external uv tool
environment; runtime and dev dependencies remain unchanged. No diagnostics
are individually suppressed. Use the pinned tool version recorded in the
release receipt when reproducing that release.

After all source gates, use the [isolated rendering runbook](publication.md#isolated-rendering)
to reproduce the PDF and HTML and collect validation evidence. The
[project adapter](publication.md#project-adapter) describes direct use of the
external renderer library. Inspect the actual pages, HTML, and checksums
before release.

## Installed distributions

Build distributions from a clean Git checkout with `uv build`. Create two
independent temporary environments and install the wheel in one and sdist
in the other. From outside the checkout, run each environment's installed
`violet-line --version`, `violet-line report --help` and
`violet-line envelope --help`. Copy the packaged synthetic input from
`importlib.resources.files("violet_line").joinpath("affected-parties.json")`
using each interpreter with `python -I`. Run the
[worked commands](../README.md#quickstart) with both installations.
Compare report and envelope bytes from both and verify each `report_ref`
against the exact report SHA-256. Keep the distribution hashes in the receipt.

## Current artifact refresh

After a current contract change, regenerate only the current synthetic native
reports and envelopes, followed by current figures:

```
uv run python scripts/gen_release_artifacts.py
uv run python scripts/build_figures.py
```

These own `data/review_vectors/`, `data/envelopes/` and `output/figures/`.
Regenerate `data/formalism_claim_ledger.json` with
`uv run python scripts/gen_formalism_ledger.py` only if formalism labels change.
Published `docs/releases/` packets and audit receipts are historical evidence.
Do not run `scripts/gen_release_packet.py` to refresh current artifacts: its
dated narrative is not evidence of a new run.

Current figure registry metadata uses schema `2.0`: every figure and the cover
emit the authored `alt_text`, without an `alt` alias. Internal plate properties
remain native; the metadata cutover does not change report/evaluator identities
or the privacy boundary.

Package 0.3.1 produces native assessment/evaluator 3.0, submission 2 and shared
envelope 1; package and schema versions are not interchangeable. JSON replay
retains exact source-byte identity and distinct historical statements. Duplicate
object members and NaN/Infinity constants are whole-submission decode failures,
not later-value winners or fabricated empty-ledger successes.

The 0.3.1 family-orientation patch changes no native decision contract. Generate
fresh current synthetic vectors, envelopes, figure metadata, and manuscript
outputs in private custody before new release checks. Historical release packets,
consumer fixtures, and prior receipts remain unchanged. No generated native
report, source locator, or private release receipt is a public export; any
synthetic public envelope needs separate disclosure review with empty
`source_snapshot_refs`.
