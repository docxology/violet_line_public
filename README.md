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
sha256sum report.json
```

The [synthetic submission](src/violet_line/affected-parties.json) includes
two declared parties, a recorded decline, and an explicitly scoped use.
The native report returns `ACCOUNTED` and retains the decline. The envelope's
`report_ref` equals the SHA-256 printed above. Both commands emit compact
canonical UTF-8 JSON bytes. Each report is a restricted native dossier
unless the complete synthetic example is reviewed for disclosure.
The [worked cases](docs/manuscript/04_examples.md) vary missing-party,
scope, and date conditions.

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

```
uv sync --locked
uv run --no-sync pytest tests/ --cov=src --cov-report=term
uv run --no-sync ruff check src tests scripts
uv run --no-sync python scripts/check_registry.py
uv run --no-sync python scripts/build_figures.py
```

See the [documentation index](docs/README.md), [edition guide](docs/publication.md),
and [release index](docs/releases/README.md) for qualification and edition
history. The December 10, 2026 working paper is version 0.5.0. Its earlier
version 0.1.0 was issued September 18, 2026.
[Working paper 0.5.0](https://doi.org/10.5281/zenodo.25069476) · [Historical paper](https://doi.org/10.5281/zenodo.22833488) · [Software v0.5.0](https://github.com/docxology/violet_line_public/releases/tag/v0.5.0)

## License

The software is licensed under [Apache-2.0](LICENSE). The manuscript prose is
licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The
vendored Witness test fixture retains its [MIT notice](tests/fixtures/pinned_consumer/LICENSE).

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
- Copper Line records dimensioned resource use, outstanding commitments, and burden attribution.
- Iron Line records named-disruption recovery exercises and target comparisons.
- [The Line Set](https://github.com/docxology/line_set) — the cross-line set reader holding instruments apart
- [The Witness Register](https://github.com/docxology/witness_register) — co-registration without aggregation

Violet remains affected-party consent documentation, not allocation accounting
or recovery evaluation. A named cost bearer, paid cost, authorization reference,
exercise participant, or restored service does not establish agreement.
Neither allocation nor recovery grants permission or compensates for a Red
refusal, missing consent, or a recorded decline or withdrawal. Blue continues
to describe ongoing care; no other instrument supplies Violet's records.
