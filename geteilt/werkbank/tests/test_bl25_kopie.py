"""Abnahme K30, Stufe 1 (Lücke aus K29): bausteine.kopie legt eine Wegwerf-Kopie des Arbeitsbaums an: versionierte
und neue, nicht ignorierte Dateien Byte für Byte, ohne .git, ohne Ignoriertes und ohne gelöschte Dateien; ohne
Git-Repo jede Datei. Nach dem with-Block ist sie weg, auch bei einem Fehler. Unter tmp_path."""
import subprocess

import pytest

import bausteine


def _git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


@pytest.fixture
def repo(git_repo):
    (git_repo / "src").mkdir()
    (git_repo / "src" / "a.py").write_bytes(b"x = 1\r\n")
    (git_repo / "src" / "weg.py").write_bytes(b"y = 2\n")
    (git_repo / ".gitignore").write_text("__pycache__/\n.pytest_cache/\nnotizen/\n", encoding="utf-8")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "stand")
    (git_repo / "src" / "a.py").write_bytes(b"x = 3\r\n")
    (git_repo / "src" / "weg.py").unlink()
    (git_repo / "tests").mkdir()
    (git_repo / "tests" / "test_neu.py").write_bytes(b"def test_x():\n    assert True\n")
    (git_repo / "notizen").mkdir()
    (git_repo / "notizen" / "n.md").write_text("ignoriert", encoding="utf-8")
    return git_repo


def test_kopie_traegt_den_arbeitsbaum(repo):
    with bausteine.kopie(repo) as ort:
        assert ort != repo and ort.is_dir()
        assert (ort / "src" / "a.py").read_bytes() == b"x = 3\r\n"
        assert (ort / "tests" / "test_neu.py").read_bytes() == b"def test_x():\n    assert True\n"
        assert (ort / ".gitignore").is_file()
        assert not (ort / "src" / "weg.py").exists()
        assert not (ort / "notizen").exists()
        assert not (ort / ".git").exists()
    assert not ort.exists()


def test_kopie_ist_weg_auch_bei_einem_fehler(repo):
    with pytest.raises(RuntimeError):
        with bausteine.kopie(repo) as ort:
            raise RuntimeError("abbruch")
    assert not ort.exists()


def test_aenderung_in_der_kopie_bleibt_dort(repo):
    with bausteine.kopie(repo) as ort:
        (ort / "src" / "a.py").write_text("kaputt", encoding="utf-8")
        (ort / "fremd.txt").write_text("x", encoding="utf-8")
    assert (repo / "src" / "a.py").read_bytes() == b"x = 3\r\n"
    assert not (repo / "fremd.txt").exists()


def test_ordner_ohne_git(tmp_path):
    ordner = tmp_path / "ordner"
    (ordner / "tests").mkdir(parents=True)
    (ordner / "test_a.py").write_text("def test_a():\n    assert True\n", encoding="utf-8")
    (ordner / "tests" / "hilfe.py").write_text("X = 1\n", encoding="utf-8")
    with bausteine.kopie(ordner) as ort:
        dateien = sorted(p.relative_to(ort).as_posix() for p in ort.rglob("*") if p.is_file())
        assert dateien == ["test_a.py", "tests/hilfe.py"]
    assert not ort.exists()
