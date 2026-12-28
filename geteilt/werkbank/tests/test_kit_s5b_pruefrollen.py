"""Skizze H, Welle S5b: die Pruefrollen der Werkbank nehmen ihre Pfade aus der Konfiguration des Kits.

In `Feld H` standen sie fest: plans/beutebuch.md, plans/frank/, plans/ermittlungsakten, CHANGELOG.md, „fix(uat)“,
src/, und beutebuch.py lag unter team/tools/ neben src/. Im Kit kommen sie aus team.config (der Einstieg reicht
sie in die Umgebung); frank.py liest sie beim Start, deshalb laufen die Faelle mit anderen Werten als eigener
Prozess. Den Stand der Sweeps setzt die Werkbank im Kit nie — das tut das Kit (Welle S2).
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import axel
import bau
import frank
import sweep

WERKBANK = Path(__file__).resolve().parent.parent


def _werte(umgebung):
    code = ("import json, axel, frank, sweep; print(json.dumps({'beutebuch': frank.BEUTEBUCH, 'changelog': "
            "frank.CHANGELOG, 'ordner': frank.ORDNER, 'akten': frank.AKTEN, 'archiv': sweep.ARCHIV}))")
    env = {k: v for k, v in os.environ.items() if not k.startswith("TEAM_")}
    env.update(umgebung)
    r = subprocess.run([sys.executable, "-c", code], cwd=WERKBANK, env=env, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=60)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def test_ohne_konfiguration_die_vorgabe_des_kits():
    assert _werte({}) == {"beutebuch": "plans/beutebuch.md", "changelog": "CHANGELOG.md", "ordner": "plans/frank",
                          "akten": "plans/ermittlungsakten", "archiv": "plans/beutebuch-archiv.md"}


def test_die_pfade_kommen_aus_der_konfiguration():
    werte = _werte({"TEAM_PLAN_ORDNER": "plaene/", "TEAM_BEUTEBUCH": "plaene/funde.md",
                    "TEAM_ERMITTLUNGSAKTEN": "plaene/akten", "TEAM_CHANGELOG": "doku/CHANGES.md"})
    assert werte == {"beutebuch": "plaene/funde.md", "changelog": "doku/CHANGES.md", "ordner": "plaene/frank",
                     "akten": "plaene/akten", "archiv": "plaene/beutebuch-archiv.md"}
    # Ohne eigenen Wert leiten Beutebuch und Akten sich vom Plan-Ordner ab, wie in team.config.
    werte = _werte({"TEAM_PLAN_ORDNER": "plaene/"})
    assert (werte["beutebuch"], werte["akten"]) == ("plaene/beutebuch.md", "plaene/ermittlungsakten")


def test_beutebuch_py_liegt_neben_der_werkbank():
    """Im Kit geteilt/tools/beutebuch.py, in einem Projekt team/tools/beutebuch.py — beides ../tools/."""
    assert frank.WERKZEUG == WERKBANK.parent / "tools" / "beutebuch.py"
    assert frank.WERKZEUG.is_file(), frank.WERKZEUG


def test_axel_findet_die_abnahme_auch_unter_ralph_kaskade(tmp_path):
    for name in ("team-kaskade-3-a", "ralph-kaskade-4-b"):
        ziel = tmp_path / "plans" / name / "stufe-1" / "tests"
        ziel.mkdir(parents=True)
        (ziel / f"test_{name[:4]}.py").write_text("def test_x():\n    pass\n", encoding="utf-8")
    assert axel.kaskaden_abnahme(tmp_path, "tests/test_team.py") == "plans/team-kaskade-3-a/stufe-1/tests/test_team.py"
    assert axel.kaskaden_abnahme(tmp_path, "tests/test_ralp.py") == "plans/ralph-kaskade-4-b/stufe-1/tests/test_ralp.py"
    assert axel.kaskaden_abnahme(tmp_path, "tests/test_fehlt.py") is None


def test_franks_fix_traegt_den_praefix_der_konfiguration(monkeypatch):
    monkeypatch.setenv("TEAM_FIX_PRAEFIX", "fix")
    auftrag = SimpleNamespace(plan="plans/frank/hm-3.md", stufe=1, titel="Teiler durch null")
    assert bau._nachricht(auftrag, 0.0, [], ["lokal/m"]).startswith("fix: Teiler durch null\n")


def test_der_sweep_setzt_keinen_stand():
    """Die Werkbank liest .<rolle>-state nur; weiter setzt ihn das Kit nach einem quittierten Lauf. Bis Welle S98 stand
    dafür ein toter Schalter weiter = False im Sweep."""
    quelle = (WERKBANK / "sweep.py").read_text(encoding="utf-8")
    # Welle S8c1: Aus wege nimmt der Sweep nur die feste Tabelle der Sprachen — keinen Weg aus werkbank.toml. Seit
    # Welle S75c dazu die Helfer der Tabelle und den Stack, nur für die Endungen der Dateien eines Punkts.
    for erlaubt in ("wege.SPRACHEN", "wege.sprache_aus_dateien", "wege.zaun", "wege.endungen",
                    "wege.stack_oder_python"):
        quelle = quelle.replace(erlaubt, "")
    assert re.findall(r'^.*-state".*$', quelle, re.M) == [
        '        von = von or (wurzel / f".{rolle}-state").read_text(encoding="utf-8-sig").strip()']
    assert "wege." not in quelle
