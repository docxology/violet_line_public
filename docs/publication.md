# Versioned publication procedure

## GitHub edition history

The [release index](releases/README.md) records publication history and the
relationship between the clean source and the earlier editions.

For each new source release, verify metadata, tests, distribution
installs, renders, and hashes on the commit selected for publication. Obtain
an independent read-only audit of that complete diff. Repository-wide
publication requires prior approval of the reachable history and associated
GitHub surfaces. The exact candidate and disclosure decision belong in
the release receipt.

## Historical Zenodo edition

Zenodo and DataCite identify *The Violet Line: A Consent Ledger of Affected
Parties* as working paper version 0.1.0, issued September 18, 2026, by
Daniel Ari Friedman, Active Inference Institute, ORCID 0000-0001-6232-9096.
Its version DOI is `10.5281/zenodo.22833488`. The concept DOI is
`10.5281/zenodo.22833487`. The historical record lists one open-access
`violet_line_combined.pdf` of 93,857 bytes with recorded MD5
`b78893b70a077a8c045f2842b291b4ca`. The exact source revision and PDF
redistribution rights remain open. [Zenodo](https://zenodo.org/api/records/22833488) · [DataCite](https://api.datacite.org/dois/10.5281/zenodo.22833488)

## Stage the new source and deposit

Synchronize the package version across `pyproject.toml`, `uv.lock`,
`src/violet_line/version.py`, `CITATION.cff`, `.zenodo.json`, and manuscript
configuration. The repository version, manuscript edition date, GitHub
publication timestamp, and DOI are separate identifiers. Record the actual
release date once established.

Run the [source and distribution gates](development.md), then the registered
Template render and validation from the exact candidate. Verify the cover,
combined HTML, figure descriptions, and archive hashes. The dated receipt
records the source SHA and tree, commands, renderer versions, independent
review, and local and hosted results.

Confirm the production Zenodo record and reserve the next version DOI when
the new deposit uses the historical paper concept. Finalize the approved
resource type, version, authorship, affiliations, and license against the
actual uploaded files. Set `publication.doi` to the verified concept DOI
for the cover, then record the immutable edition in `publication.version_doi`
and `publication.version_record`. Link to the exact version DOI in the
manuscript and re-render the packet. Keep the previous version DOI in
historical references and `publication.prior_version_doi`.

After qualification and exposure clearance, annotate the release tag, push
the approved source and tag through the repository lease, and read back the
remote branch, peeled tag, and release asset hashes. Check the authenticated
GitHub repository hooks before publishing a GitHub Release. A Zenodo hook can
mint a DOI from the GitHub Release. Use the selected production route for the
version and reconcile the result before retrying any ambiguous publication.

## Isolated rendering

Use a separate template checkout and install its [system prerequisites](https://github.com/docxology/template/blob/87704feae0a4490ef7dad9c931d268e8c30273c2/START_HERE.md#step-0-install-prerequisites). Put a `pandoc-crossref` binary built for your Pandoc version on `PATH`. For the native figure build, install librsvg so `rsvg-convert` is available.

Run from the Violet project root.

```sh
uv sync --locked
uv run --no-sync python scripts/build_figures.py

project_checkout="$(pwd -P)"
render_parent="$(mktemp -d)"
git clone https://github.com/docxology/template.git "$render_parent/template"
cd "$render_parent/template"
git checkout --detach 87704feae0a4490ef7dad9c931d268e8c30273c2
uv sync --locked
mkdir -p projects/working
ln -s "$project_checkout" projects/working/violet_line
uv run --no-sync python scripts/pipeline/stage_03_render.py --project working/violet_line
uv run --no-sync python scripts/pipeline/stage_04_validate.py --project working/violet_line
```

The native figure builder writes the cover and registry under `output/figures/`. Check the cover in `output/pdf/violet_line_combined.pdf` and read the combined manuscript at `output/web/index.html`. Keep `output/reports/validation_report.json` and `output/reports/rendered_provenance.json` with the build.

### Project adapter

From the Violet project root, `uv run python scripts/render_manuscript.py` invokes the template's `RenderManager` API in an external Python process. Set `VIOLET_TEMPLATE_ROOT` to the isolated pinned template checkout and `VIOLET_RENDER_PYTHON` to its interpreter. This adapter renders the combined PDF and HTML. Use the registered Stage 03 and Stage 04 commands above for the pipeline validation and provenance receipt.
