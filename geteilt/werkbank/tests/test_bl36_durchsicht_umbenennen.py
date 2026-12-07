"""Abnahme K29, Stufe 20 (BL-36): umbenennen ersetzt die alten Namen als ganzes Wort in den Dateien der Durchsicht,
Zeilenenden bleiben; nur wenn alles kompiliert und die volle Suite grün ist, ein Commit mit genau diesen Dateien,
sonst ist alles wie vorher, auch bei Strg+C. Ein schmutziger Baum oder ein offener Fund ist ein Fehler. Die volle
Suite ist eine Attrappe; alte Namen stehen hier zusammengesetzt."""
import subprocess

import pytest

import durchsicht

ALT32 = "MODELL_" + "32K"
OFFEN = "# Beutebuch\n\n## Funde\n\n### HM-3 — x\n- **Status**: an Frank übergeben\n"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _repo(git_repo, dateien):
    for name, inhalt in dateien.items():
        pfad = git_repo / name
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_bytes(inhalt.encode("utf-8"))
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "x")
    return git_repo


def _projekt(git_repo, buch="# Beutebuch\n"):
    return _repo(git_repo, {"src/a.py": f"{ALT32} = 1\nY = {ALT32} + 1\n",
                            "tests/test_a.py": f"from a import {ALT32}\r\n", "plans/beutebuch.md": buch,
                            "plans/p.md": f"{ALT32}\n", "src/b.py": "x = 1\n"})


def _suite(monkeypatch, ergebnis):
    aufrufe = []
    monkeypatch.setattr(durchsicht.bausteine, "smoke_test", lambda w: aufrufe.append(w) or ergebnis)
    return aufrufe


def test_gruen_ein_commit(git_repo, monkeypatch):
    _projekt(git_repo)
    aufrufe = _suite(monkeypatch, (0, "ok", 1.0))
    code, meldung = durchsicht.umbenennen(git_repo)
    assert code == 0 and meldung.startswith("Umbenennen: 3 Stellen in 2 Dateien, Commit "), meldung
    assert len(aufrufe) == 1
    assert (git_repo / "src/a.py").read_bytes() == b"MODELL_TURBO = 1\nY = MODELL_TURBO + 1\n"
    assert (git_repo / "tests/test_a.py").read_bytes() == b"from a import MODELL_TURBO\r\n"
    assert (git_repo / "plans/p.md").read_text(encoding="utf-8") == ALT32 + "\n"
    assert _git(git_repo, "log", "-1", "--format=%s").strip() == durchsicht.NACHRICHT
    assert set(_git(git_repo, "show", "--name-only", "--format=", "HEAD").split()) == {"src/a.py", "tests/test_a.py"}
    assert _git(git_repo, "status", "--porcelain").strip() == ""


def test_suite_rot_alles_zurueck(git_repo, monkeypatch):
    _projekt(git_repo)
    _suite(monkeypatch, (1, "E   assert False", 1.0))
    kopf = _git(git_repo, "rev-parse", "HEAD")
    code, meldung = durchsicht.umbenennen(git_repo)
    assert code == 6 and "volle Suite rot (Code 1)" in meldung and "E   assert False" in meldung
    assert (git_repo / "src/a.py").read_text(encoding="utf-8") == f"{ALT32} = 1\nY = {ALT32} + 1\n"
    assert _git(git_repo, "rev-parse", "HEAD") == kopf and _git(git_repo, "status", "--porcelain").strip() == ""


def test_kompiliert_nicht_alles_zurueck_ohne_suite(git_repo, monkeypatch):
    _repo(git_repo, {"src/a.py": f"{ALT32} = 1\n", "src/k.py": f"x = {ALT32}\ndef (\n"})
    aufrufe = _suite(monkeypatch, (0, "", 0.0))
    code, meldung = durchsicht.umbenennen(git_repo)
    assert code == 6 and "src/k.py kompiliert nicht" in meldung and aufrufe == []
    assert (git_repo / "src/a.py").read_text(encoding="utf-8") == f"{ALT32} = 1\n"
    assert _git(git_repo, "status", "--porcelain").strip() == ""


def test_strg_c_alles_zurueck(git_repo, monkeypatch):
    _projekt(git_repo)

    def abbruch(wurzel):
        raise KeyboardInterrupt

    monkeypatch.setattr(durchsicht.bausteine, "smoke_test", abbruch)
    with pytest.raises(KeyboardInterrupt):
        durchsicht.umbenennen(git_repo)
    assert _git(git_repo, "status", "--porcelain").strip() == ""


def test_offener_fund_und_schmutziger_baum(git_repo, monkeypatch):
    _projekt(git_repo, OFFEN)
    aufrufe = _suite(monkeypatch, (0, "", 0.0))
    with pytest.raises(durchsicht.DurchsichtFalsch, match="HM-3"):
        durchsicht.umbenennen(git_repo)
    (git_repo / "neu.txt").write_text("x", encoding="utf-8")
    with pytest.raises(durchsicht.DurchsichtFalsch, match="nicht sauber"):
        durchsicht.umbenennen(git_repo)
    assert aufrufe == [] and (git_repo / "src/a.py").read_text(encoding="utf-8").startswith(ALT32)


def test_nichts_zu_tun(git_repo):
    _repo(git_repo, {"src/a.py": "x = 1\n"})
    assert durchsicht.umbenennen(git_repo) == (0, "Umbenennen: nichts zu tun")
