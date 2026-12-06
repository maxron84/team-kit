#!/usr/bin/env python3
"""BL-329, der Folgepunkt: die Hilfe der uebrigen Werkzeuge unter `team/tools/`.

WAS FEHLTE
    Welle 2 gab `kosten.py` und `kit-melden` ihre Hilfe; die uebrigen
    Werkzeuge waren der Folgepunkt aus dem Entscheid des Owners. Erhoben am
    2026-12-04: `beutebuch.py`, `kit_basis.py`, `kit_stand.py`,
    `protokolle.py`, `prozesse.py` und `schreibzone.py` beantworteten
    `--hilfe`, `--help` und `-h` mit einem Fehler (Exit 2), `zitat_lint.py`
    mit einem Fehler, bei `-h` und einem vertippten Verb mit einem Traceback;
    `kit_meldung.py` kannte `--hilfe` nicht.

WAS GEBAUT IST (Bauform von `kosten.py`, BL-223)
    Die drei Schreibweisen an jeder Stelle, als exakter Token: der Dateikopf,
    Exit 0, und sonst nichts — hinter einem schreibenden Verb wird nichts
    geschrieben. Ein Bedienfehler endet mit einem Satz und dem
    Bedienfehler-Code, den der Kopf des Werkzeugs dokumentiert, nie mit einem
    Traceback. Der Code bleibt je Werkzeug: Bei `beutebuch.py` heisst 1
    „first: keiner", bei `smoke_warten.py` kann 1 der Exit der Suite sein —
    dort ist 2 der Bedienfehler, und die Rollen werten ihn so aus.

    `kit_meldung.py` behaelt fuer `--help` und `-h` die Hilfe von argparse
    (Entscheid aus Welle 2 fuer `kit-melden`); `--hilfe` druckt den Kopf.

GEPRUEFT WIRD DIE GATTUNG
    Jedes `*.py` unter `team/tools/` — ein neues Werkzeug ist damit sofort im
    Fall, statt wieder ein Folgepunkt zu werden (dieselbe Lehre wie BL-154).
"""
import os
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import kit_pfad

WERKZEUGE = sorted(p for p in Path(kit_pfad("tools")).glob("*.py")
                   if not p.name.startswith("_"))
SCHALTER = ("--hilfe", "--help", "-h")
# Der Bedienfehler-Code je Werkzeug, wie sein Kopf ihn nennt. Wer hier einen
# Eintrag aendert, aendert einen Vertrag, den Rollen und Bahnen auswerten.
BEDIENFEHLER = {"kosten.py": 1, "startpruefung.py": 1, "zitat_lint.py": 1}


def _lauf(werkzeug, *args, cwd):
    return subprocess.run([sys.executable, str(werkzeug), *args], cwd=cwd,
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=60)


def test_die_gattung_ist_nicht_leer():
    assert len(WERKZEUGE) >= 12, [p.name for p in WERKZEUGE]


@pytest.mark.parametrize("schalter", SCHALTER)
@pytest.mark.parametrize("werkzeug", WERKZEUGE, ids=lambda p: p.name)
def test_jeder_schalter_zeigt_die_hilfe(tmp_path, werkzeug, schalter):
    r = _lauf(werkzeug, schalter, cwd=tmp_path)
    aus = r.stdout + r.stderr
    assert r.returncode == 0, f"{werkzeug.name} {schalter}: Exit {r.returncode}\n{aus}"
    assert "Traceback" not in aus, aus
    assert len(r.stdout.strip().splitlines()) >= 3, (
        f"{werkzeug.name} {schalter}: keine Hilfe auf stdout\n{aus}")


@pytest.mark.parametrize("falsch", ("--gibt-es-nicht", "gibt-es-nicht"))
@pytest.mark.parametrize("werkzeug", WERKZEUGE, ids=lambda p: p.name)
def test_ein_bedienfehler_ist_ein_satz(tmp_path, werkzeug, falsch):
    r = _lauf(werkzeug, falsch, cwd=tmp_path)
    erwartet = BEDIENFEHLER.get(werkzeug.name, 2)
    assert r.returncode == erwartet, (
        f"{werkzeug.name} {falsch}: Exit {r.returncode}, dokumentiert ist "
        f"{erwartet}\n{r.stdout}{r.stderr}")
    assert "Traceback" not in r.stdout + r.stderr, r.stderr
    assert r.stderr.strip(), f"{werkzeug.name}: der Fehler sagt nichts"


# Je Werkzeug ein Verb, hinter dem der Schalter stehen kann. Der Ordner bleibt
# leer: `smoke_warten.py start --hilfe` startete vorher die Suite.
HINTER_DEM_VERB = {
    "auswerteregel.py": ("pruefen", "--seit", "HEAD"),
    "beutebuch.py": ("next-id",),
    "changelog.py": ("pruefen", "--seit", "HEAD"),
    "gegenprobe.py": ("pruefen", "--datei", "x", "--start", "HEAD",
                      "--befehl", "true"),
    "kit_basis.py": ("gitignore", "--ziel", ".", "--kit", "."),
    "kit_meldung.py": ("neu", "--titel", "Probe"),
    "kit_stand.py": ("vorher",),
    "konsolenprobe.py": ("pruefen", "--befehl", "exit 0"),
    "kosten.py": ("ledger",),
    "programmstufe.py": ("fahren", "--plan", "plans/p.md", "--stufe", "1",
                         "--befehl", "true {plan} {stufe}", "--log", "x.json"),
    "protokolle.py": ("ablegen",),
    "prozesse.py": ("pruefen",),
    "schreibzone.py": ("pruefen",),
    "smoke_warten.py": ("start",),
    "startpruefung.py": ("plan",),
    "steuerzeichen.py": ("pruefen",),
    "zitat_lint.py": ("--backlog", "plans/backlog.md"),
}


def test_jedes_werkzeug_steht_in_der_liste_hinter_dem_verb():
    """Ein neues Werkzeug faellt hier auf, statt still zu fehlen."""
    if not WERKZEUGE:
        pytest.skip("keine Werkzeuge in dieser Ablage")
    assert {p.name for p in WERKZEUGE} == set(HINTER_DEM_VERB), (
        "HINTER_DEM_VERB nachziehen: "
        f"{sorted({p.name for p in WERKZEUGE} ^ set(HINTER_DEM_VERB))}")


@pytest.mark.parametrize("schalter", ("--hilfe", "-h"))
@pytest.mark.parametrize("name", sorted(HINTER_DEM_VERB))
def test_hinter_dem_verb_nur_die_hilfe(tmp_path, name, schalter):
    werkzeug = Path(kit_pfad("tools", name))
    if not werkzeug.is_file():
        pytest.skip(f"{name} liegt hier nicht")
    umgebung = dict(os.environ, TEAM_SMOKE_TEST="sleep 5")
    r = subprocess.run([sys.executable, str(werkzeug), *HINTER_DEM_VERB[name],
                        schalter], cwd=tmp_path, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=umgebung,
                       timeout=60)
    assert r.returncode == 0, f"{name}: Exit {r.returncode}\n{r.stdout}{r.stderr}"
    assert "Traceback" not in r.stdout + r.stderr, r.stderr
    assert name in r.stdout, (
        f"{name}: keine Hilfe, sondern das Verb lief:\n{r.stdout}")
    assert list(tmp_path.iterdir()) == [], (
        f"{name}: die Hilfe hat etwas angelegt: {list(tmp_path.iterdir())}")


def _beutebuch(tmp_path):
    pfad = tmp_path / "beutebuch.md"
    pfad.write_text("# Beutebuch\n\n## HM-1 — Probe\n\n- **Status:** offen\n",
                    encoding="utf-8")
    return pfad


def test_hinter_einem_schreibenden_verb_wird_nichts_geschrieben(tmp_path):
    """Der teure Fall: `set HM-1 erledigt --help` darf den Status nicht
    setzen — vorher wurde der Schalter uebergangen."""
    werkzeug = Path(kit_pfad("tools", "beutebuch.py"))
    if not werkzeug.is_file():
        pytest.skip("beutebuch.py liegt hier nicht")
    buch = _beutebuch(tmp_path)
    vorher = buch.read_bytes()
    r = _lauf(werkzeug, "--pfad", str(buch), "set", "HM-1", "erledigt", "--help",
              cwd=tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    assert buch.read_bytes() == vorher, "die Hilfe hat ins Beutebuch geschrieben"


@pytest.mark.parametrize("name, args", [
    ("kit_basis.py", ("schreiben", "--ziel", "{ziel}", "--kit", "{ziel}")),
    ("kit_stand.py", ("schreiben", "--ziel", "{ziel}", "--kit", "{ziel}")),
    ("protokolle.py", ("ablegen", "--projekt", "{ziel}", "--ziel", "{ziel}/ablage")),
], ids=["kit_basis", "kit_stand", "protokolle"])
def test_die_hilfe_legt_nichts_an(tmp_path, name, args):
    werkzeug = Path(kit_pfad("tools", name))
    if not werkzeug.is_file():
        pytest.skip(f"{name} liegt hier nicht")
    ziel = tmp_path / "ziel"
    ziel.mkdir()
    r = _lauf(werkzeug, *(a.format(ziel=ziel) for a in args), "-h", cwd=tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    assert list(ziel.iterdir()) == [], (
        f"{name}: die Hilfe hat angelegt: {list(ziel.iterdir())}")


def test_zitat_lint_nennt_eine_fehlende_datei(tmp_path):
    werkzeug = Path(kit_pfad("tools", "zitat_lint.py"))
    if not werkzeug.is_file():
        pytest.skip("zitat_lint.py liegt hier nicht")
    (tmp_path / "plans").mkdir()
    backlog = tmp_path / "plans" / "backlog.md"
    backlog.write_text("| BL-1 | x | y | offen |\n", encoding="utf-8")
    r = _lauf(werkzeug, "--backlog", str(backlog), "plans/gibt-es-nicht.md",
              cwd=tmp_path)
    assert r.returncode == 1, r.stdout + r.stderr
    assert "gibt es nicht" in r.stderr and "Traceback" not in r.stderr, r.stderr


def test_kit_meldung_hilfe_ist_der_kopf(tmp_path):
    werkzeug = Path(kit_pfad("tools", "kit_meldung.py"))
    if not werkzeug.is_file():
        pytest.skip("kit_meldung.py liegt hier nicht")
    r = _lauf(werkzeug, "--hilfe", cwd=tmp_path)
    assert r.returncode == 0 and "Rückkanal Feld → Kit" in r.stdout, r.stderr
    r = _lauf(werkzeug, "--help", cwd=tmp_path)
    assert r.returncode == 0 and "usage:" in r.stdout, (
        "--help bleibt die Hilfe von argparse")


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
