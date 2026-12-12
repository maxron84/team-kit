#!/usr/bin/env python3
"""BL-432 (Skizze H, Welle S19): Ein Cache von Python im Baum hielt die Sequenz vor dem Loop an.

WAS IM FELD PASSIERT IST (2026-12-12)
    Der Berater fuhr in einem Projekt in Bash die Tests mit pytest. Python legte `tests/__pycache__/` an, und das
    gitignore-Fragment des Kits nimmt mit Absicht nur `team/**/__pycache__/` aus Git (keine Eintraege fuer den Stack
    des Projekts). Die Startpruefung haette den Ordner als schmutzigen Baum gemeldet, `vollautomatik --pruefen`
    haette mit Exit 3 geendet, und Schritt 2 der Sequenz (`--pruefen && ./vollautomatik.sh`) haette vor dem Loop
    gehalten; der Owner loeschte den Ordner vorher von Hand.

DER WEG
    Nicht das Fragment (ein Update fasst die `.gitignore` eines Projekts nicht an, siehe BL-269), sondern das Muster,
    das jedes Projekt erreicht: `TEAM_GUARD_LAUFZEIT` trifft `__pycache__/` in jedem Ordner, in beiden Bahnen. Was es
    trifft, zaehlt nicht als Arbeit: nicht fuer die Startpruefung, nicht fuer den Guard, nicht fuer den Rollback.
"""
import re
import subprocess
import sys

from conftest import REPO_ROOT, Ruf, Variable

CACHE = ("tests/__pycache__/", "__pycache__/x.cpython-313.pyc", "src/werkzeug/__pycache__/a.cpython-313.pyc")
KEIN_CACHE = ("tests/test_pycache.py", "src/__pycache__.sh", "pycache/x.py", "src/__pycache__x/a.py")


def _muster(schale, tmp_path):
    lib = schale.lib_kopieren(tmp_path)
    r = schale.lauf([Variable("TEAM_GUARD_LAUFZEIT")], cwd=tmp_path, lib=lib)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def _git(repo, *befehl):
    return subprocess.run(["git", "-C", str(repo), *befehl], check=True, capture_output=True, text=True,
                          encoding="utf-8", errors="replace").stdout.strip()


def _repo(tmp_path):
    repo = tmp_path / "repo"
    (repo / "src").mkdir(parents=True)
    (repo / "tests").mkdir()
    (repo / "src" / "a.sh").write_text("echo a\n", encoding="utf-8")
    (repo / "tests" / "test_a.py").write_text("def test_a():\n    pass\n", encoding="utf-8")
    for befehl in (["init", "-q"], ["config", "user.email", "t@l"], ["config", "user.name", "T"], ["add", "-A"],
                   ["commit", "-q", "-m", "start"]):
        _git(repo, *befehl)
    return repo


def test_das_muster_trifft_jeden_cache_von_python(schale, tmp_path):
    muster = re.compile(_muster(schale, tmp_path))
    for pfad in CACHE:
        assert muster.search(pfad), f"{pfad} zaehlt nicht als Laufzeit ({schale.name}): {muster.pattern}"
    for pfad in KEIN_CACHE:
        assert not muster.search(pfad), f"{pfad} gilt als Laufzeit ({schale.name}): {muster.pattern}"


def test_die_startpruefung_schweigt_zum_cache(schale, tmp_path, monkeypatch):
    """Der Fall aus dem Feld: unversioniert nur tests/__pycache__/, und die Pruefung meldet nichts; eine neue Testdatei
    daneben meldet sie weiter."""
    laufzeit = _muster(schale, tmp_path)
    repo = _repo(tmp_path)
    (repo / "tests" / "__pycache__").mkdir()
    (repo / "tests" / "__pycache__" / "test_a.cpython-313-pytest-8.3.5.pyc").write_bytes(b"\x00")
    sys.path.insert(0, str(REPO_ROOT / "geteilt" / "tools"))
    try:
        import startpruefung
    finally:
        sys.path.pop(0)
    monkeypatch.chdir(repo)
    assert startpruefung.schmutz_befunde(laufzeit, r"^\.obsidian(/|$)") == []
    (repo / "tests" / "test_neu.py").write_text("x = 1\n", encoding="utf-8")
    befunde = startpruefung.schmutz_befunde(laufzeit, r"^\.obsidian(/|$)")
    assert len(befunde) == 1 and "    tests/test_neu.py" in befunde[0][1]
    assert not any("__pycache__" in zeile for zeile in befunde[0][1])


def test_der_guard_warnt_nicht_wegen_des_caches(schale, tmp_path):
    repo = _repo(tmp_path)
    (repo / "team").mkdir()
    schale.lib_kopieren(repo)
    schale.config_schreiben(repo, {"TEAM_DOMAENEN": "produkt", "TEAM_PRODUKTIVCODE": "src/"})
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "kit")
    (repo / "tests" / "__pycache__").mkdir()
    (repo / "tests" / "__pycache__" / "test_a.cpython-313.pyc").write_bytes(b"\x00")
    ergebnis = schale.lauf([Ruf("team_guard_begin")], cwd=repo, lib=repo / "team" / schale.lib_name)
    assert "NICHT sauber" not in ergebnis.stderr, ergebnis.stderr
