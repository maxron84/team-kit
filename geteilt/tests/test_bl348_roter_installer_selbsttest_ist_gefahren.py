#!/usr/bin/env python3
"""BL-348: Schritt 2 beider Selbsttests las einen roten Installer-Selbsttest
als „nicht gefahren".

WAS PASSIERT IST (Kit, 2026-10-26, Nebenbefund zu `BL-347`)
    `kit-test.ps1` meldete auf der Windows-Maschine „der Installer hat seine
    Regressionstests wirklich gefahren (BL-127) — erwartet 'True', ist
    'False'". Gefahren hatte er sie: Das Installer-Log zeigte „2 failed" und
    „Regressionstests nicht vollstaendig gruen". Beide Selbsttests suchten
    nur die Erfolgszeile; `kit-test.sh` brach an derselben Stelle mit
    „Der Installer hat seine Regressionstests NICHT gefahren" ab. Wer der
    Meldung folgte, suchte am Installer statt in der Suite.

DIE SCHNITTSTELLE SIND DIE DREI ZEILEN DER INSTALLER
    „Regressionstests grün", „nicht vollständig grün — Log: …" und „pytest
    nicht gefunden — Regressionstests übersprungen" (pwsh in
    ASCII-Schreibweise). Dieser Waechter nimmt die rote Zeile aus dem
    Installer selbst und verlangt, dass der Selbsttest derselben Bahn genau
    sie kennt — eine Umformulierung im Installer wird hier rot, nicht erst im
    naechsten roten Feldlauf.

    Rot heisst danach „gefahren, aber rot", nennt die roten Faelle und haelt
    den Lauf nicht an (Entscheid des Owners, 2026-12-04: `kit-test.sh` faehrt
    weiter wie `kit-test.ps1`). „übersprungen" bleibt der `BL-127`-Fall.
"""
import re
import subprocess
from pathlib import Path

import pytest

from conftest import BASH, verlange_bash

REPO_ROOT = Path(__file__).resolve().parents[2]

BAHNEN = {
    "bash": {
        "installer": "bash/install.sh",
        "selbsttest": "bash/kit-test.sh",
        "schritt": (r'^kopf "2/11', r'^kopf "3/11'),
        # Der Selbsttest der ERSTINSTALLATION, nicht der des Updates.
        "rote_zeile": r'gelb "  ! (Regressionstests nicht vollständig grün) — Log: \$INIT_LOG"',
        "gruene_frage": "'Regressionstests grün'",
    },
    "pwsh": {
        "installer": "pwsh/install.ps1",
        "selbsttest": "pwsh/kit-test.ps1",
        "schritt": (r"^Kopf '2/9", r"^Kopf '3/9"),
        "rote_zeile": r'Gelb "  \[!\] (Regressionstests nicht vollstaendig gruen) — Log: \$log"',
        "gruene_frage": "'Regressionstests gruen'",
    },
}


def _lies(rel):
    pfad = REPO_ROOT / rel
    if not pfad.is_file():
        pytest.skip(f"{rel} liegt hier nicht (installiertes Projekt statt Kit-Ablage)")
    return pfad.read_text(encoding="utf-8")


def _schritt2(bahn):
    quelle = _lies(BAHNEN[bahn]["selbsttest"])
    anfang, ende = BAHNEN[bahn]["schritt"]
    treffer = re.search(anfang + r".*?(?=" + ende + r")", quelle, re.S | re.M)
    assert treffer, f"Schritt 2 ist in {BAHNEN[bahn]['selbsttest']} nicht auffindbar."
    return treffer.group(0)


def _rote_zeile(bahn):
    quelle = _lies(BAHNEN[bahn]["installer"])
    treffer = re.findall(BAHNEN[bahn]["rote_zeile"], quelle)
    assert len(treffer) == 1, (
        f"{BAHNEN[bahn]['installer']}: Die rote Zeile des Erstinstallations-"
        f"Selbsttests ist nicht genau einmal auffindbar ({len(treffer)}). "
        "Sie ist die Schnittstelle, die Schritt 2 des Selbsttests liest (BL-348).")
    return treffer[0]


@pytest.mark.parametrize("bahn", sorted(BAHNEN))
def test_der_selbsttest_kennt_die_rote_zeile_seines_installers(bahn):
    zeile = _rote_zeile(bahn)
    schritt = _schritt2(bahn)
    assert zeile in schritt, (
        f"{BAHNEN[bahn]['selbsttest']}, Schritt 2: kennt die Zeile '{zeile}' "
        "nicht. Ein gefahrener, aber roter Selbsttest heisst dort dann "
        "'nicht gefahren' (BL-348).")


@pytest.mark.parametrize("bahn", sorted(BAHNEN))
def test_rot_heisst_gefahren_aber_rot_und_nennt_die_faelle(bahn):
    schritt = _schritt2(bahn)
    assert "gefahren, aber rot" in schritt, (
        f"{BAHNEN[bahn]['selbsttest']}: Der rote Zweig sagt nicht 'gefahren, "
        "aber rot' — er ist vom uebersprungenen Fall nicht zu unterscheiden.")
    assert "FAILED" in schritt, (
        f"{BAHNEN[bahn]['selbsttest']}: Der rote Zweig nennt die roten Faelle "
        "nicht (die FAILED-Zeilen aus dem Installer-Log).")
    rot = schritt.find(_rote_zeile(bahn))
    gruen = schritt.find(BAHNEN[bahn]["gruene_frage"])
    assert -1 < rot < gruen, (
        f"{BAHNEN[bahn]['selbsttest']}: Die rote Zeile muss VOR der gruenen "
        "gefragt werden — im Log eines roten Laufs kann der Text der gruenen "
        "in einem Traceback stehen.")


@pytest.mark.parametrize("bahn", sorted(BAHNEN))
def test_uebersprungen_bleibt_der_bl127_fall(bahn):
    schritt = _schritt2(bahn)
    assert re.search(r"NICHT gefahren|wirklich gefahren \(BL-127\)", schritt), (
        f"{BAHNEN[bahn]['selbsttest']}: Der BL-127-Fall (nicht gefahren) hat "
        "seine Meldung verloren.")


def test_kit_test_sh_faehrt_nach_rotem_schritt_2_weiter_und_endet_rot():
    quelle = _lies(BAHNEN["bash"]["selbsttest"])
    assert re.search(r'if \[ "\$SELBSTTEST_ROT" -eq 1 \]; then.*?exit 1',
                     quelle, re.S), (
        "kit-test.sh: Nach einem roten Schritt 2 faehrt der Lauf weiter — am "
        "Ende muss er den Befund dann noch kennen und rot enden (BL-348).")
    schluss = quelle.rindex("Kit-Selbstverifikation grün")
    assert quelle.rindex("SELBSTTEST_ROT") < schluss, (
        "kit-test.sh: Der rote Selbsttest wird erst NACH der gruenen "
        "Schlusszeile gefragt.")


# --- Verhalten der bash-Haelfte, an synthetischen Installer-Logs ------------

def _block_bash():
    """Die Auswertung aus Schritt 2, wie sie in kit-test.sh steht: von
    `SELBSTTEST_ROT=0` bis zum `fi`, das ihr `if` schliesst."""
    schritt = _schritt2("bash")
    treffer = re.search(r"^SELBSTTEST_ROT=0\n.*?^fi\n", schritt, re.S | re.M)
    assert treffer, ("kit-test.sh: Die Auswertung von Schritt 2 beginnt nicht "
                     "mehr mit 'SELBSTTEST_ROT=0' — dieser Test muss mitziehen.")
    return treffer.group(0)


LOGS = {
    "gruen": "\x1b[32m  ✓ Regressionstests grün (12 passed)\x1b[0m\n",
    "rot": ("      ..F.\n"
            "      FAILED team/tests/test_a.py::test_x - assert 1 == 2\n"
            "      ERROR team/tests/test_b.py - ImportError\n"
            "\x1b[33m  ! Regressionstests nicht vollständig grün — Log: /tmp/x\x1b[0m\n"),
    "rot_ohne_faelle": "  ! Regressionstests nicht vollständig grün — Log: /tmp/x\n",
    "uebersprungen": "  · pytest nicht gefunden — Regressionstests übersprungen\n",
}


def _fahre_block(tmp_path, log):
    """Als Datei, nicht ueber `bash -c`: Der Block traegt Umlaute und
    Zeichen wie „✗", und eine Befehlszeile unter Windows hat eine Codepage."""
    verlange_bash()
    (tmp_path / ".install.log").write_text(log, encoding="utf-8", newline="\n")
    skript = tmp_path / "schritt2.sh"
    skript.write_text("set -euo pipefail\n"
                      "rot() { printf '%s\\n' \"$*\"; }\n"
                      "gruen() { printf '%s\\n' \"$*\"; }\n"
                      f"ZIEL='{tmp_path.as_posix()}'\n"
                      + _block_bash() +
                      "echo \"WEITER SELBSTTEST_ROT=$SELBSTTEST_ROT\"\n",
                      encoding="utf-8", newline="\n")
    return subprocess.run([BASH, skript.as_posix()], capture_output=True,
                          text=True, encoding="utf-8", timeout=60)


def test_bash_gruen_bleibt_gruen(tmp_path):
    r = _fahre_block(tmp_path, LOGS["gruen"])
    assert r.returncode == 0 and "WEITER SELBSTTEST_ROT=0" in r.stdout, r
    assert "wirklich gefahren" in r.stdout


def test_bash_rot_heisst_gefahren_aber_rot_und_faehrt_weiter(tmp_path):
    r = _fahre_block(tmp_path, LOGS["rot"])
    assert r.returncode == 0, (r.stdout, r.stderr)
    assert "gefahren, aber rot" in r.stdout and "NICHT gefahren" not in r.stdout
    assert "FAILED team/tests/test_a.py::test_x" in r.stdout
    assert "ERROR team/tests/test_b.py" in r.stdout
    assert "WEITER SELBSTTEST_ROT=1" in r.stdout


def test_bash_rot_ohne_failed_zeilen_bricht_nicht_ab(tmp_path):
    """`set -euo pipefail`: Ein grep ohne Treffer darf den Lauf nicht
    beenden — sonst stirbt der Selbsttest an seinem eigenen Befund."""
    r = _fahre_block(tmp_path, LOGS["rot_ohne_faelle"])
    assert r.returncode == 0 and "WEITER SELBSTTEST_ROT=1" in r.stdout, (
        r.stdout, r.stderr)


def test_bash_uebersprungen_bleibt_nicht_gefahren(tmp_path):
    r = _fahre_block(tmp_path, LOGS["uebersprungen"])
    assert r.returncode == 1 and "NICHT gefahren" in r.stdout, (r.stdout, r.stderr)
    assert "WEITER" not in r.stdout
