"""Abnahme K30, Stufe 2 (Lücke aus K29): bausteine.abnahme lässt pytest in einer Wegwerf-Kopie laufen. Was ein
Test schreibt, auch über einen absoluten Pfad an seiner Wurzel, landet nie im Repo; Code, Zahlen und an_sich wie
bisher. Echte pytest-Läufe unter tmp_path."""
import subprocess

import pytest

import bausteine

SCHREIBT = ("from pathlib import Path\n\n\ndef test_schreibt():\n"
            "    Path('verirrt.txt').write_text('x')\n"
            "    (Path(__file__).resolve().parent.parent / 'werkzeug.py').write_text('kaputt')\n"
            "    assert 1 == 2\n")


@pytest.fixture
def repo(git_repo):
    (git_repo / "werkzeug.py").write_text("HEIL = True\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "werkzeug"], check=True, capture_output=True)
    (git_repo / "tests").mkdir()
    (git_repo / "tests" / "test_schreibt.py").write_text(SCHREIBT, encoding="utf-8")
    return git_repo


def test_was_der_test_schreibt_bleibt_in_der_kopie(repo):
    erg = bausteine.abnahme(repo, ["tests/test_schreibt.py"])
    assert (erg["code"], erg["gescheitert"], erg["an_sich"]) == (1, 1, [])
    assert not (repo / "verirrt.txt").exists()
    assert (repo / "werkzeug.py").read_text(encoding="utf-8") == "HEIL = True\n"
    assert bausteine.unsauber(repo) == ["?? tests/test_schreibt.py"]


def test_ohne_git_ebenso(tmp_path):
    (tmp_path / "test_x.py").write_text("from pathlib import Path\n\n\ndef test_x():\n"
                                         "    Path('spur.txt').write_text('x')\n    assert True\n", encoding="utf-8")
    erg = bausteine.abnahme(tmp_path, ["test_x.py"])
    assert (erg["code"], erg["bestanden"]) == (0, 1)
    assert not (tmp_path / "spur.txt").exists()
