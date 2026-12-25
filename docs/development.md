# Development

## Layout

- `src/violet_line/` — the package. Pure standard library at runtime;
  Python >= 3.11.
  - `__init__.py` — public exports, including `LINE_SET_BINDING`
    (`line-set-binding/1`), which names the vocabulary enums, registry, and
    digest helper used for line-set integration.
  - `cli.py` and `__main__.py` — the installed `violet-line` console entry
    point and `python -m violet_line` module entry point.
  - `affected-parties.json` and `py.typed` — packaged synthetic input and
    PEP 561 typing marker.
  - `evaluator.py`, `intake.py` (including shared `calendar_date` and
    `resolve_review_date`), `records.py`, `registry.py`, `invariants.py`,
    `coverage.py`, `declarations.py`, `history.py`, `obligations.py`,
    `identity.py`, `serialization.py`, `submission.py`, `privacy.py` (scope
    export 1.1), `envelope.py`, `publication.py`, `release_artifacts.py`,
    `release_report.py`, `formalism_ledger.py`, and `rendering.py`.
  - `figures/` — deterministic SVG plates and the build adapter.
- `tests/` — the suite; >= 90% coverage of `src/`, negative controls for
  every gate, a lexical no-mocks guard that scans itself, documentation link
  and embedding checks, and real subprocess rendering checks.
- `scripts/` — thin CLI orchestrators; each takes no arguments and rejects
  unexpected argv. `scripts/check_distribution.py` validates an installed
  distribution in an isolated environment.
- `data/` — claim ledgers (generated where possible), envelopes, binding.
- `docs/manuscript/` — the project manuscript with formalism blocks.
- `docs/` — this tree; `claim_boundaries.md` is the register of record.

## Environment

```
uv sync --locked
```

Dev dependencies only: pytest, pytest-cov, ruff. Runtime dependencies: none.
The type gate uses an external pinned basedpyright tool environment; it adds
no runtime or development dependency.

## Daily loop

```
uv sync --locked
uv run --no-sync ruff format --check src tests scripts
uv run --no-sync ruff check src tests scripts
uv run --no-sync pytest tests/ --cov=src --cov-report=term
uv tool run --from basedpyright==1.40.2 basedpyright --pythonpath .venv/bin/python
uv run --no-sync python scripts/check_registry.py
uv run --no-sync python scripts/gen_formalism_ledger.py
uv run --no-sync python scripts/check_publication.py
uv run --no-sync python scripts/build_figures.py
```

The repository CI workflow runs on pushes and pull requests with a Python
3.11–3.15 matrix: figure build, `ruff check`, `ruff format --check`, pytest
with the branch coverage floor, basedpyright, registry invariants, formalism
ledger freshness, synthetic artifact freshness, and publication consistency.
A standalone job checks no-sibling operation; a distribution job builds the
wheel and sdist and runs `scripts/check_distribution.py` in isolated
environments. CI does not publish packages, mint DOIs, or run the external
renderer.

## Conventions

- Every module docstring bounds what the code does and does not establish.
- Frozen dataclasses for all records; enums for all vocabularies.
- Fail closed: empty scans are outcomes with notes, never exceptions.
- Sort before emit; no dict/set iteration order reaches output or digests.
  (Intake preserves submission order deliberately; that is declared, not
  accidental.)
- No hardcoded numbers the code can derive: claim ledgers re-derive values
  in tests.
- Party identifiers are trimmed for normalization and comparison. Shared
  calendar resolution lives in `violet_line.intake.calendar_date` and
  `resolve_review_date`.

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

Package 0.6.0 produces native assessment/evaluator 3.0, submission 2, shared
envelope 1, and scope export `violet.scope-notice/1.1`; package and schema
versions are not interchangeable. Review identity binds the registry,
normalized history and exact source bytes where available. Envelopes require
a nonempty registry digest and a recorded `registry_version` identity matching
the caller's pin. Scope exports include per-notice `state` and `retired` and
reject bare strings and blank identifiers. Empty-material refusals and
withdrawals block material-specific uses unless validly superseded; duplicate
statement identifiers are reported for every party and ambiguous supersession
is unresolved.

The type gate checks the package in basedpyright basic mode. The tool runs in
an external uv tool environment; runtime and dev dependencies remain unchanged.
No diagnostics are individually suppressed. Use the pinned tool version
recorded in the release receipt when reproducing that release.

After all source gates, use the [isolated rendering runbook](publication.md#isolated-rendering)
to reproduce the PDF and HTML and collect validation evidence. The
[project adapter](publication.md#project-adapter) describes direct use of the
external renderer library. Inspect the actual pages, HTML, and checksums
before release.

## Installed distributions

Build distributions from a clean Git checkout with `uv build`. Create two
independent temporary environments and install the wheel in one and sdist
in the other. From the checkout, run each environment's interpreter on
`scripts/check_distribution.py`; it verifies prefix containment, installed
version and metadata, absent runtime dependencies, packaged resources
(`py.typed`, `affected-parties.json`), `python -I -m violet_line --version`,
and canonical report/envelope round-trip bytes. From outside the checkout,
also run each environment's installed `violet-line --version`,
`violet-line report --help` and `violet-line envelope --help`. Copy the
packaged synthetic input from
`importlib.resources.files("violet_line").joinpath("affected-parties.json")`
using each interpreter with `python -I`. Run the
[worked commands](../README.md#quickstart) with both installations.
Compare report and envelope bytes from both and verify each `report_ref`
against the exact report SHA-256. Keep the distribution hashes in the receipt.
Treat native reports and release receipts as restricted unless disclosure
review clears them.

## Current artifact refresh

After a current contract change, regenerate only the current synthetic native
reports and envelopes, followed by current figures:

```
uv run --no-sync python scripts/gen_release_artifacts.py
uv run --no-sync python scripts/build_figures.py
uv run --no-sync python scripts/check_publication.py
```

These own `data/review_vectors/`, `data/envelopes/` and `output/figures/`.
Regenerate `data/formalism_claim_ledger.json` with
`uv run --no-sync python scripts/gen_formalism_ledger.py` only if formalism
labels change. Published `docs/releases/` packets and audit receipts are
historical evidence. Do not run `scripts/gen_release_packet.py` to refresh
current artifacts: its dated narrative is not evidence of a new run.

Current figure registry metadata uses schema `2.0`: every figure and the cover
emit the authored `alt_text`, without an `alt` alias. The manuscript's
`paper.cover.alt` repeats the cover plate's registered alt text. Internal plate
properties remain native; the metadata cutover does not change report/evaluator
identities or the disclosure boundary.

For the 0.6.0 working edition, no version DOI is minted. Keep the prior 0.5.0
edition DOI historical and never fabricate a current version DOI. Historical
release packets, consumer fixtures, and prior receipts remain unchanged.
