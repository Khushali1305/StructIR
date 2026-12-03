from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def test_repo_layout_and_gitignore():
    for p in ["src/structir/schemas", "src/structir/evaluation", "configs/experiments", "docs/reproduction_audit.md",
              "docs/research_log.md", "docs/limitations.md", "tests/fixtures/pmrr_official_fixture.json"]:
        assert (REPO / p).exists(), p
    gi = (REPO / ".gitignore").read_text()
    assert "data/raw/*" in gi            # corpora must never be committed


def test_no_corpus_text_committed():
    """Checks TRACKED files only (a working copy with downloaded data is normal and gitignored)."""
    import subprocess
    try:
        out = subprocess.run(["git", "ls-files", "data"], cwd=REPO, capture_output=True, text=True, check=True).stdout.split()
    except Exception:
        import pytest
        pytest.skip("not a git checkout")
    tracked = [p for p in out if not p.endswith(".gitkeep")]
    assert tracked == [], f"tracked data files: {tracked}"
