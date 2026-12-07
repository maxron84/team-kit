"""Abnahme K14, Stufe 3 (BL-10): Bericht über die versionierten .md-Dateien oder die genannten,
Wachstum seit einem Commit. Test-Repo unter tmp_path; am echten Repo wird nur CLAUDE.md gelesen."""
import subprocess
from pathlib import Path

import pytest

import bauauftrag
import textmass

WURZEL = Path(__file__).resolve().parent.parent


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True,
                          text=True).stdout.strip()


def _commit(repo, dateien, nachricht):
    for pfad, inhalt in dateien.items():
        ziel = repo / pfad
        if inhalt is None:
            ziel.unlink()
        else:
            ziel.parent.mkdir(parents=True, exist_ok=True)
            ziel.write_text(inhalt, encoding="utf-8", newline="\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", nachricht)
    return _git(repo, "rev-parse", "HEAD")


def test_dateien_nur_versionierte_md(git_repo):
    _commit(git_repo, {"a.md": "A.\n", "plans/b.md": "B.\n", "c.txt": "C\n"}, "eins")
    (git_repo / "d.md").write_text("D.\n", encoding="utf-8")
    assert textmass.dateien(git_repo) == ["a.md", "plans/b.md"]


def test_bericht_zeilen(git_repo):
    text = "Ein Satz.\n"
    _commit(git_repo, {"a.md": text, "plans/beutebuch-archiv.md": "x" * 30000}, "eins")
    a, archiv = textmass.bericht(git_repo)
    assert a == {"pfad": "a.md", "art": "wissen", "token": bauauftrag.schaetze(text),
                 "grenze": 8192, "woerter_je_satz": 2.0, "hinweise": []}
    assert archiv == {"pfad": "plans/beutebuch-archiv.md", "art": "archiv", "token": 10000,
                      "grenze": None, "woerter_je_satz": 1.0, "hinweise": []}


def test_bericht_mit_hinweis(git_repo):
    _commit(git_repo, {"plans/x.md": "a" * 24579}, "eins")
    (zeile,) = textmass.bericht(git_repo)
    assert zeile["hinweise"] == ["plans/x.md: 8193 Token, höchstens 8192"]


def test_bericht_mit_pfaden(git_repo):
    _commit(git_repo, {"plans/b.md": "B.\n", "c.md": "C.\n"}, "eins")
    assert [z["pfad"] for z in textmass.bericht(git_repo, ["plans\\b.md"])] == ["plans/b.md"]
    assert [z["pfad"] for z in textmass.bericht(git_repo, ["./plans/b.md", "c.md"])] == ["plans/b.md", "c.md"]


def test_bericht_lehnt_ab(git_repo):
    with pytest.raises(textmass.TextmassFalsch, match="Datei fehlt: fehlt.md"):
        textmass.bericht(git_repo, ["fehlt.md"])
    with pytest.raises(textmass.TextmassFalsch, match="außerhalb des Repos"):
        textmass.bericht(git_repo, ["../x.md"])


# K40 (HM-238): Der Bericht liest die versionierten Dateien des Projekts mit git. In der Wegwerf-Kopie ohne .git
# (bau je Versuch) läuft dieser Test nicht, nur in der vollen Suite im Repo (wie K30).


def test_wachstum(git_repo):
    eins = _commit(git_repo, {"a.md": "a" * 300, "weg.md": "w" * 30, "c.txt": "c"}, "eins")
    _commit(git_repo, {"a.md": "a" * 600, "neu.md": "n" * 90, "weg.md": None, "c.txt": "cc"}, "zwei")
    assert textmass.wachstum(git_repo, eins) == [
        {"pfad": "a.md", "vorher": 100, "nachher": 200, "zuwachs": 100},
        {"pfad": "neu.md", "vorher": 0, "nachher": 30, "zuwachs": 30},
        {"pfad": "weg.md", "vorher": 10, "nachher": 0, "zuwachs": -10},
    ]


def test_wachstum_unbekannter_stand(git_repo):
    with pytest.raises(textmass.TextmassFalsch, match="Stand unbekannt: gibtsnicht"):
        textmass.wachstum(git_repo, "gibtsnicht")
