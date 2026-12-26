# Violet Line manuscript

The numbered Markdown sections and `config.yaml` define the manuscript and enable PDF and HTML.

Start with [native figure preparation and the pinned renderer runbook](../publication.md#isolated-rendering). The registered template runner writes `output/pdf/violet_line_combined.pdf` and `output/web/index.html`. Its validation step writes the provenance receipt at `output/reports/rendered_provenance.json`.

The [project adapter](../publication.md#project-adapter) is a separate local route that calls the template rendering library directly.

The current working paper is version 0.6.0, dated December 24, 2026, with no
version DOI minted for this edition. The retained preview evidence covers the
registered Template runner and its validation receipt. Bind a new edition to
the route and revisions that actually produced it.
[Manuscript status](MANUSCRIPT_STATUS.md)

## Repository-standard render path

`docs/manuscript/config.yaml` lists the canonical ordered section `files` for the docxology public-repository standard. Validate and render an offline Markdown/HTML edition with `python scripts/standard_manuscript.py --root . --validate-only` and `python scripts/standard_manuscript.py --root . --formats md,html`; rendered output and `render_manifest.json` go to `output/manuscript/` and are regenerable.
The token-free sections listed in `docs/manuscript/config.yaml` render offline with `python scripts/standard_manuscript.py --root . --formats md,html`; the repository manuscript README and `docs/publication.md` cover the template render pipeline.

