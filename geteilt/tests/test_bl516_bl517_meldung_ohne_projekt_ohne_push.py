#!/usr/bin/env python3
"""BL-516, BL-517 (Skizze H, Welle S51): Eine Meldung aus dem Feld nannte das
Projekt, und der Berater pushte sie ins öffentliche Kit.

WAS DAS FELD ZEIGTE (2026-12-18)
    Der Berater schrieb eine Meldung ans Kit und legte sie mit `ablegen` ab.
    Zweimal stand darin ein Teil des Projektnamens: einmal als Teil eines
    Wortes, einmal am Anfang einer Ausgabezeile des Programms. Die
    Redaktionsprüfung suchte nur den ganzen Namen und meldete nichts. Dann las
    der Berater den Satz, der Push sei die Entscheidung des Lesers, und den
    Befehl darunter. Er sagte dem Menschen, ohne Push komme die Meldung nicht
    beim Kit an, und pushte auf sein A. Sie war längst angekommen, und
    gegengelesen hatte sie niemand.

GEPRÜFT
    BL-516: `pruefen` findet jeden Teil des Projektnamens ab fünf Zeichen, ohne
    Rücksicht auf Groß- und Kleinschreibung, auch mitten im Wort. Kürzere Teile
    und Wörter des Kits zählen nicht, der ganze Name zählt weiter.
    BL-517: `ablegen` sagt, dass die Meldung damit angekommen ist und ein Push
    nur veröffentlicht. Es nennt keinen Push-Befehl mehr, und TEAM.md sagt
    dasselbe.
"""
import os
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import REPO_ROOT, kit_pfad  # noqa: E402
from test_bl168_ablegen_ins_lokale_kit import (  # noqa: E402
    SAUBER, _global, _projekt, baue_kit)

WERKZEUG = kit_pfad("tools", "kit_meldung.py")

pytestmark = pytest.mark.skipif(
    not WERKZEUG.is_file(), reason="kit_meldung.py liegt in dieser Ablage nicht")


def lauf(*args):
    env = dict(os.environ)
    env["USER"] = env["USERNAME"] = "pruefkonto"
    for name in ("TEAM_KIT_PFAD", "TEAM_PROJEKT", "TEAM_FELD_KUERZEL"):
        env.pop(name, None)
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run([sys.executable, str(WERKZEUG), *args],
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace", env=env)


def _pruefen(tmp_path, text, projekt):
    datei = tmp_path / "meldung.md"
    datei.write_text(text, encoding="utf-8", newline="\n")
    return lauf("--projekt", projekt, "pruefen", str(datei))


# --- BL-516: Teile des Namens -------------------------------------------------


@pytest.mark.parametrize("zeile", [
    "- **Lage des Projekts**: Bestand, Linux, ein Kassenbuch im Terminal",
    "    Wortlaut nach 2 Runden: Stufe 1: „kasse: nichts gebucht“",
    "Die POLARLICHT-Ausgabe stand im Log.",
])
def test_ein_teil_des_namens_schlaegt_an(tmp_path, zeile):
    r = _pruefen(tmp_path, SAUBER + zeile + "\n", "polarlicht-kasse")
    assert r.returncode == 4, f"Der Teil des Namens fiel nicht auf:\n{r.stdout}{r.stderr}"
    assert "Teil des Namens deines Projekts" in r.stderr, r.stderr


def test_der_ganze_name_schlaegt_weiter_an(tmp_path):
    r = _pruefen(tmp_path, SAUBER + "Im Projekt polarlicht-kasse lief es.\n",
                 "polarlicht-kasse")
    assert r.returncode == 4
    assert "Name deines Projekts" in r.stderr


@pytest.mark.parametrize("projekt, zeile", [
    ("web-shop", "Ein Shop im Web, die App lief."),
    ("werkbank-polar", "Die Werkbank hielt an."),
])
def test_kurze_teile_und_woerter_des_kits_bleiben_still(tmp_path, projekt, zeile):
    r = _pruefen(tmp_path, SAUBER + zeile + "\n", projekt)
    assert r.returncode == 0, f"Fehlalarm:\n{r.stderr}"


# --- BL-517: angekommen ist sie mit dem Commit --------------------------------


def test_ablegen_sagt_angekommen_und_nennt_keinen_push(tmp_path):
    kit = baue_kit(tmp_path)
    projekt, ordner, name = _projekt(tmp_path)
    r = lauf(*_global(projekt, ordner, kit), "ablegen", name)
    assert r.returncode == 0, f"{r.stdout}{r.stderr}"
    aus = r.stdout + r.stderr
    assert "NICHT gepusht" in aus
    assert "Angekommen ist sie damit" in aus, aus
    assert "kein Berater" in aus, aus
    assert "git -C" not in aus, f"Der Aufruf nennt noch einen Push-Befehl:\n{aus}"


def test_team_md_sagt_es_auch():
    vorlage = REPO_ROOT / "bootstrap" / "TEAM.md"
    if not vorlage.is_file():
        pytest.skip("die Vorlage liegt nur im Kit")
    text = " ".join(vorlage.read_text(encoding="utf-8").split())
    assert "Der Push ist deine Entscheidung" not in text
    assert "Angekommen ist sie mit dem Commit" in text
    assert "pusht das Kit nie und schlägt es auch nicht vor (`Kit-BL-517`)" in text
    assert "auch jeden Teil davon ab fünf Zeichen" in text
