import json
import re
import shutil

from violet_line import __version__
from violet_line.figures.plates import FIGURE_PLATES
from violet_line.publication import publication_issues
from violet_line.release_artifacts import (
    ROOT,
    build_release_artifacts,
    check_release_artifacts,
)
from tests.test_scripts_cli import _run, _sandbox


def test_publication_consistency_and_negative_controls(tmp_path):
    _copy_publication_tree(tmp_path)
    assert not publication_issues(tmp_path)

    citation = tmp_path / "CITATION.cff"
    original = citation.read_text(encoding="utf-8")
    changed = re.sub(
        r'(?m)^(  date-released: )"[^"]+"',
        r'\1"2025-01-01"',
        original,
        count=1,
    )
    assert changed != original
    citation.write_text(changed, encoding="utf-8")
    assert "metadata mismatch: release date" in publication_issues(tmp_path)
    citation.write_text(original, encoding="utf-8")

    changed = re.sub(
        r'(?m)^(  version: )"[^"]+"',
        r'\1"0.0.0"',
        original,
        count=1,
    )
    assert changed != original
    citation.write_text(changed, encoding="utf-8")
    assert "version mismatch: CITATION.cff preferred-citation" in publication_issues(
        tmp_path
    )
    citation.write_text(original, encoding="utf-8")

    stale = original.replace(
        "preferred-citation:\n",
        'preferred-citation:\n  doi: "10.5281/zenodo.25069476"\n',
        1,
    )
    citation.write_text(stale, encoding="utf-8")
    assert (
        "preferred-citation DOI duplicates a historical reference"
        in publication_issues(tmp_path)
    )
    citation.write_text(original, encoding="utf-8")

    invalid_doi = original.replace(
        "preferred-citation:\n",
        'preferred-citation:\n  doi: "not-a-doi"\n',
        1,
    )
    citation.write_text(invalid_doi, encoding="utf-8")
    assert "invalid preferred-citation DOI" in publication_issues(tmp_path)
    citation.write_text(original, encoding="utf-8")

    citation.write_text(original + 'date-released: "2025-01-01"\n', encoding="utf-8")
    assert "metadata mismatch: release date" in publication_issues(tmp_path)
    citation.write_text(original, encoding="utf-8")

    pyproject = tmp_path / "pyproject.toml"
    original_pyproject = pyproject.read_text(encoding="utf-8")
    pyproject.write_text(
        original_pyproject.replace(
            f'version = "{__version__}"', 'version = "0.0.0"', 1
        ),
        encoding="utf-8",
    )
    assert "version mismatch: pyproject.toml" in publication_issues(tmp_path)
    pyproject.write_text(original_pyproject, encoding="utf-8")

    lock = tmp_path / "uv.lock"
    original_lock = lock.read_text(encoding="utf-8")
    lock.write_text(
        re.sub(
            r'(?ms)(name = "violet-line"\nversion = ")[^"]+(")',
            r"\g<1>0.0.0\2",
            original_lock,
            count=1,
        ),
        encoding="utf-8",
    )
    assert "version mismatch: uv.lock" in publication_issues(tmp_path)
    lock.write_text(original_lock, encoding="utf-8")

    zenodo = tmp_path / ".zenodo.json"
    original_zenodo = zenodo.read_text(encoding="utf-8")
    metadata = json.loads(original_zenodo)
    metadata["publication_date"] = "2025-01-01"
    zenodo.write_text(json.dumps(metadata), encoding="utf-8")
    assert "metadata mismatch: .zenodo.json publication_date" in publication_issues(
        tmp_path
    )
    zenodo.write_text("[]", encoding="utf-8")
    assert "unreadable .zenodo.json" in publication_issues(tmp_path)
    zenodo.write_text("{", encoding="utf-8")
    (tmp_path / "docs/manuscript/03b_formalism.md").write_text(
        "bad :::\n", encoding="utf-8"
    )
    assert any("unreadable" in issue for issue in publication_issues(tmp_path))
    assert any("inline formalism" in issue for issue in publication_issues(tmp_path))
    (tmp_path / "docs/claim_test_map.md").write_text(
        "`test_no_such_function`\n", encoding="utf-8"
    )
    assert any("claim-to-test" in issue for issue in publication_issues(tmp_path))


def test_empty_publication_scan_fails(tmp_path):
    assert publication_issues(tmp_path)
    assert check_release_artifacts(tmp_path)


def test_synthetic_vectors_are_reproducible_and_detect_edits(tmp_path):
    assert not check_release_artifacts()
    build_release_artifacts(tmp_path)
    assert not check_release_artifacts(tmp_path)
    path = next((tmp_path / "data/review_vectors").glob("*.json"))
    path.write_text("{}\n")
    assert check_release_artifacts(tmp_path)


def test_publication_cli_and_argument_guards(tmp_path):
    assert _run("check_publication.py").returncode == 0
    assert _run("check_publication.py", "--nope").returncode != 0
    root = _sandbox(tmp_path)
    generated = _run("gen_release_artifacts.py", root=root)
    assert generated.returncode == 0, generated.stdout + generated.stderr
    assert not check_release_artifacts(root)
    assert _run("gen_release_artifacts.py", "--nope", root=root).returncode != 0
    assert not check_release_artifacts(root)
    assert _run("render_manuscript.py").returncode != 0
    assert _run("render_manuscript.py", "--nope").returncode != 0
