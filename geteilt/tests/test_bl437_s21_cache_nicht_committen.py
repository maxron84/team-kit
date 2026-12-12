#!/usr/bin/env python3
"""BL-437 (Skizze H, Welle S21): Die Schlussmeldung des Updates riet, einen Cache von Python zu committen.

WAS IM FELD PASSIERT IST (2026-12-12)
    Vor einem Update lag `tests/__pycache__/` im Baum eines Projekts; der Loop hatte die Tests mit pytest gefahren.
    Das gitignore-Fragment nimmt mit Absicht nur `team/**/__pycache__/` aus Git (BL-432). `kit_stand.py
    commit-vorschlag` nannte jede Datei darin unter „Nicht im Commit … Getrennt committen:“, und wer dem Rat folgt,
    committet Bytecode.

DER WEG
    Pfade unter einem Ordner `__pycache__/` (das Muster aus TEAM_GUARD_LAUFZEIT) stehen in keiner Liste und nie in der
    Pfadliste des Commits, auch nicht, wenn das Update selbst einen Cache anlegt. Eine Zeile nennt ihre Zahl und dass
    sie nie in Git gehören. Die Fälle führen die gedruckten Zeilen wörtlich aus, wie die von BL-318.
"""
import os
import shlex
import subprocess
import sys

import pytest

from conftest import kit_pfad

KIT_STAND = kit_pfad("tools", "kit_stand.py")


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True,
                          text=True, encoding="utf-8", errors="replace")


def _repo(tmp_path):
    repo = tmp_path / "projekt"
    (repo / "src").mkdir(parents=True)
    (repo / "team").mkdir()
    (repo / "tests").mkdir()
    for befehl in (("init", "-q"), ("config", "user.email", "t@l"), ("config", "user.name", "T"),
                   ("config", "core.autocrlf", "false")):
        _git(repo, *befehl)
    (repo / "src" / "werkzeug.sh").write_text("echo a\n", encoding="utf-8")
    (repo / "team" / "lib.sh").write_text("x\n", encoding="utf-8")
    (repo / "tests" / "test_a.py").write_text("def test_a():\n    pass\n", encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "start")
    return repo


def _werkzeug(*args):
    if not KIT_STAND.is_file():
        pytest.skip("kit_stand.py liegt hier nicht")
    return subprocess.run([sys.executable, str(KIT_STAND), *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def _cache(repo, *namen):
    for name in namen:
        pfad = repo / name
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_bytes(b"\x00bytecode")


def _update(repo):
    with open(repo / "team" / "lib.sh", "a", encoding="utf-8") as fh:
        fh.write("vom Update\n")


def _vorschlag_ausfuehren(repo):
    r = _werkzeug("commit-vorschlag", "--ziel", str(repo), "--nachricht", "chore: T.E.A.M. aktualisiert")
    assert r.returncode == 0, r.stderr
    befehle = [z.strip() for z in r.stdout.splitlines() if z.strip().startswith("git -C ")]
    for befehl in befehle:
        teile = [t.replace('"', "") for t in shlex.split(befehl, posix=(os.name != "nt"))]
        e = subprocess.run(teile, capture_output=True, text=True, encoding="utf-8", errors="replace")
        assert e.returncode == 0, (befehl, e.stdout, e.stderr)
    return r.stdout


def _im_commit(repo):
    return sorted(z for z in _git(repo, "show", "--name-only", "--format=", "HEAD").stdout.splitlines() if z)


def _gelistet(ausgabe):
    """Die Pfade, die die Ausgabe einzeln aufführt (sechs Leerzeichen vorn, wie _auflisten)."""
    return [z.strip() for z in ausgabe.splitlines() if z.startswith("      ") and not z.strip().startswith("…")]


def test_der_cache_steht_nicht_unter_getrennt_committen(tmp_path):
    """Der Fall aus dem Feld: vorher eine geänderte Datei des Menschen und zwei Dateien im Cache der Tests."""
    repo = _repo(tmp_path)
    with open(repo / "src" / "werkzeug.sh", "a", encoding="utf-8") as fh:
        fh.write("echo vom Menschen\n")
    _cache(repo, "tests/__pycache__/test_a.cpython-313-pytest-8.3.5.pyc",
           "tests/__pycache__/test_b.cpython-313-pytest-8.3.5.pyc")
    _werkzeug("vorher", "--ziel", str(repo))
    _update(repo)
    ausgabe = _vorschlag_ausfuehren(repo)
    assert _im_commit(repo) == ["team/lib.sh"], ausgabe
    assert "Getrennt committen:" in ausgabe and _gelistet(ausgabe) == ["src/werkzeug.sh"], ausgabe
    assert "Nie committen: 2 Dateien unter __pycache__/" in ausgabe and "Kit-BL-437" in ausgabe, ausgabe


def test_ein_cache_aus_dem_update_kommt_nicht_in_den_commit(tmp_path):
    """Legt das Update selbst einen Cache an, wo Git ihn nicht ignoriert, steht er nicht in der Pfadliste."""
    repo = _repo(tmp_path)
    _werkzeug("vorher", "--ziel", str(repo))
    _update(repo)
    _cache(repo, "src/__pycache__/werkzeug.cpython-313.pyc")
    ausgabe = _vorschlag_ausfuehren(repo)
    assert _im_commit(repo) == ["team/lib.sh"], ausgabe
    assert "Getrennt committen:" not in ausgabe and _gelistet(ausgabe) == [], ausgabe
    assert "Nie committen: 1 Datei unter __pycache__/" in ausgabe, ausgabe
    assert "src/__pycache__/werkzeug.cpython-313.pyc" in _git(repo, "status", "--porcelain",
                                                              "--untracked-files=all").stdout


def test_nur_ein_ordner_namens_pycache_ist_ein_cache(tmp_path):
    """Ein Name, der nur so ähnlich heißt, bleibt eine Datei des Menschen und steht in der Liste."""
    repo = _repo(tmp_path)
    (repo / "src" / "__pycache__.txt").write_text("notiz\n", encoding="utf-8")
    (repo / "pycache").mkdir()
    (repo / "pycache" / "x.py").write_text("x = 1\n", encoding="utf-8")
    _werkzeug("vorher", "--ziel", str(repo))
    _update(repo)
    ausgabe = _vorschlag_ausfuehren(repo)
    assert _gelistet(ausgabe) == ["pycache/x.py", "src/__pycache__.txt"], ausgabe
    assert "Nie committen" not in ausgabe, ausgabe


def test_ohne_vorher_stand_bleibt_der_cache_draussen(tmp_path):
    """Ohne Vorher-Stand nimmt die Liste alles, was geändert ist, aber keinen Cache."""
    repo = _repo(tmp_path)
    _update(repo)
    _cache(repo, "tests/__pycache__/test_a.cpython-313.pyc")
    ausgabe = _vorschlag_ausfuehren(repo)
    assert "ACHTUNG: Kein Vorher-Stand" in ausgabe, ausgabe
    assert _im_commit(repo) == ["team/lib.sh"], ausgabe
    assert "Nie committen: 1 Datei unter __pycache__/" in ausgabe, ausgabe
