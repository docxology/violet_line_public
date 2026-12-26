# Violet Line

Violet Line helps project stewards and reviewers check whether a dated
dossier accounts for the people and groups in its declared affected-party
roster. A review takes a bounded JSON submission or a typed Python project,
a calendar date, and a versioned rule registry. It returns a documentation
outcome and findings that explain which records, scopes, or references need
attention.

- `ACCOUNTED` means every applicable documentation predicate is satisfied.
- `UNACCOUNTED` means the dossier has a gap or applicability is indeterminate.
- `OUT_OF_SCOPE` means the declared tags match no rule in a valid nonempty
  registry.

The reviewer retains the statements, refusals, and withdrawals as evidence.
Permission and agreement remain decisions for the affected parties and the
governing process. See the [decision contract](docs/decision_contract.md).

## Quickstart

From a clone of this repository, install the locked development environment
with [uv](https://docs.astral.sh/uv/).

```sh
uv sync --locked
uv run --no-sync violet-line --help
source_json=src/violet_line/affected-parties.json
uv run --no-sync violet-line report "$source_json" --as-of 2026-10-20 > report.json
uv run --no-sync violet-line envelope "$source_json" --as-of 2026-10-20 \
  --subject synthetic-quotation-review > envelope.json
sha256sum report.json  # on macOS: shasum -a 256 report.json
```

The [synthetic submission](src/violet_line/affected-parties.json) includes
two declared parties, a recorded decline, and an explicitly scoped use.
The native report returns `ACCOUNTED` and retains the decline. The envelope's
`report_ref` equals the SHA-256 printed above. Both commands emit compact
canonical UTF-8 JSON bytes. Each report is a restricted native dossier
unless the complete synthetic example is reviewed for disclosure.
The [worked cases](docs/manuscript/04_examples.md) vary missing-party,
scope, and date conditions. The [API guide](docs/api/README.md) maps the
public exports and installed commands to their source and boundaries.

Install a packaged distribution with `pip install` and its wheel or sdist path.
The distribution includes the worked input. Within that environment,
retrieve the input using `importlib.resources.files("violet_line").joinpath(
"affected-parties.json")`. See [installed checks](docs/development.md#installed-distributions).

## Python API

`review_project` takes an `AffectedProject`. `review_json` accepts UTF-8 bytes
and `review_file` accepts a filesystem path. Pass a review day explicitly for
reproducibility. A rejected bounded submission retains its exact source digest
and has a report-level diagnosis. See the [privacy guide](docs/privacy.md)
before retaining or sharing it.

To transport a completed review, call
`ledger_envelope(assessment, __version__, subject_id, source_snapshot_refs)`.
The subject must be a Unicode scalar string; an empty subject is allowed.
Source references must be a tuple or list of nonblank Unicode scalar strings,
not a bare string, bytes, or mapping. The builder freezes a detached tuple,
preserving order, duplicates, whitespace, and Unicode text without normalization;
`canonical()` returns a fresh reference list. These caller declarations do not
verify evidence, sanitize private text, or establish consent.

## Standalone

The review contract is in [docs/decision_contract.md](docs/decision_contract.md).
It defines named documentation predicates, declared affected-party coverage,
retained statement history, exact use/scope boundaries and review identities.
See [the privacy boundaries](docs/privacy.md). JSON/file intake is available through
`review_json` and `review_file`; unsupported versions and decode failures are
explicit outcomes. Existing constructors remain readable; missing new evidence
is reported rather than invented. A recording-only custom rule can account
for recorded declines or withdrawals while permitting nothing.

The repo installs, tests, checks, builds figures, and renders with zero
sibling line projects present. See `STANDALONE.md`.

## Verify

Figure generation requires `rsvg-convert` from `librsvg` and the DejaVu fonts
(for example, `librsvg2-bin` and `fonts-dejavu-core` on Debian or Ubuntu).
The type gate runs basedpyright in a separate pinned tool environment, so the
runtime and development dependencies remain unchanged.

```
uv sync --locked
uv run --no-sync python scripts/build_figures.py
uv run --no-sync python scripts/check_registry.py
uv run --no-sync python scripts/gen_formalism_ledger.py
uv run --no-sync python scripts/gen_release_artifacts.py
uv run --no-sync python scripts/check_publication.py
uv run --no-sync pytest tests/ --cov=src --cov-branch --cov-report=term --cov-fail-under=90
uv run --no-sync ruff check src tests scripts
uv run --no-sync ruff format --check src tests scripts
uv tool run --from basedpyright==1.40.2 basedpyright --pythonpath .venv/bin/python
git diff --exit-code
```

The branch-inclusive coverage floor is 90%. The ledger and release-artifact
generators must leave the tracked files unchanged. The continuous integration
workflow runs the same gates on Python 3.11 through 3.15, a standalone lane
with `LINE_SET_SIBLINGS` empty, and wheel and sdist installation checks.

See the [documentation index](docs/README.md), [API guide](docs/api/README.md),
[edition guide](docs/publication.md), and [release index](docs/releases/README.md)
for qualification and edition history. The December 24, 2026 edition is version
0.6.0. The prior December 10, 2026 working paper is version 0.5.0; its version
DOI is `10.5281/zenodo.25069476`. The earlier working paper version 0.1.0 was
issued September 18, 2026 with version DOI `10.5281/zenodo.22833488`. The
publication-family concept DOI is `10.5281/zenodo.22833487`. Version 0.6.0 has
no minted version DOI; cite the repository version and exact commit until a
version deposit exists.
[Prior working paper 0.5.0](https://doi.org/10.5281/zenodo.25069476) · [Historical paper 0.1.0](https://doi.org/10.5281/zenodo.22833488) · [Publication family](https://doi.org/10.5281/zenodo.22833487) · [Software repository](https://github.com/docxology/violet_line)

## License

The software is licensed under [Apache-2.0](LICENSE). The manuscript prose,
documentation, and figures are licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) as recorded in
[LICENSE-PROSE](LICENSE-PROSE). The vendored Witness test fixture retains its
[MIT notice](tests/fixtures/pinned_consumer/LICENSE).

## The Line Set

The [current Line Set declaration](https://github.com/docxology/line_set/blob/main/src/line_set/registry.py)
identifies the instruments and their cross-line reader. The Witness Register
co-registers scoped evidence as a separate companion. The Line Set declaration
records availability for each instrument.

- [Black Line](https://github.com/docxology/black_line) — declared practice and evidence-label coverage
- [Golden Line](https://github.com/docxology/golden_line) — the aspiration and horizon registry
- [Red Line](https://github.com/docxology/red_line) — the cognitive-security registry of self-assessments
- [White Line](https://github.com/docxology/white_line) — the absence and omission ledger
- [Silver Line](https://github.com/docxology/silver_line) — the memory-and-succession instrument
- [Blue Line](https://github.com/docxology/blue_line) — the stewardship instrument for maintained commitments
- [Green Line](https://github.com/docxology/green_line) — the capacity-under-development instrument
- [Copper Line](https://github.com/docxology/copper_line) — records dimensioned resource use, outstanding commitments, and burden attribution.
- [Iron Line](https://github.com/docxology/iron_line) — records named-disruption recovery exercises and target comparisons.
- [The Line Set](https://github.com/docxology/line_set) — the cross-line set reader holding instruments apart
- [The Witness Register](https://github.com/docxology/witness_register) — co-registration without aggregation

Violet remains affected-party consent documentation, not allocation accounting
or recovery evaluation. A named cost bearer, paid cost, authorization reference,
exercise participant, or restored service does not establish agreement.
Neither allocation nor recovery grants permission or compensates for a Red
refusal, missing consent, or a recorded decline or withdrawal. Blue continues
to describe ongoing care; no other instrument supplies Violet's records.

## Citation

Cite Violet Line using [CITATION.cff](CITATION.cff). Documentation lives under [docs/](docs/README.md), including [docs/verification.md](docs/verification.md) and the [API reference](docs/api/README.md).
