import shutil

from violet_line.publication import publication_issues
from violet_line.release_artifacts import (
    ROOT,
    build_release_artifacts,
    check_release_artifacts,
)
from tests.test_scripts_cli import _run, _sandbox


def test_publication_consistency_and_negative_controls(tmp_path):
    for name in (
        "pyproject.toml",
        "CITATION.cff",
        ".zenodo.json",
        "docs/manuscript/config.yaml",
        "docs/manuscript/03b_formalism.md",
        "docs/claim_test_map.md",
    ):
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    shutil.copytree(ROOT / "tests", tmp_path / "tests")
    build_release_artifacts(tmp_path)
    assert not publication_issues(tmp_path)
    citation = tmp_path / "CITATION.cff"
    original = citation.read_text()
    citation.write_text(original + 'date-released: "2025-01-01"\n')
    assert "metadata mismatch: release date" in publication_issues(tmp_path)
    citation.write_text("version: wrong\n")
    assert any("version mismatch" in issue for issue in publication_issues(tmp_path))
    (tmp_path / ".zenodo.json").write_text("{")
    (tmp_path / "docs/manuscript/03b_formalism.md").write_text("bad :::\n")
    assert any("unreadable" in issue for issue in publication_issues(tmp_path))
    assert any("inline formalism" in issue for issue in publication_issues(tmp_path))
    (tmp_path / "docs/claim_test_map.md").write_text("`test_no_such_function`\n")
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
