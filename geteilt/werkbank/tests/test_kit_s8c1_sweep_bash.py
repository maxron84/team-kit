"""Skizze H, Welle S8c1 (BL-385): Harry und Marv lesen Skripte in Bash.

DER ANLASS (2026-12-08)
    Nach S8b baut und plant die Werkbank in Bash. Aber die Sweeps von Harry und Marv nahmen nur geänderte src/*.py,
    sagten dem Modell „in einem Python-Projekt“, zäunten jede Datei als python ein, zerlegten nur über ast und
    erkannten Doppel und Orte nur an .py. In einem Projekt wie `Feld J` hätten sie jeden Punkt als „nicht geprüft“
    gemeldet — still, ohne Fund.

WAS HIER GEPRUEFT WIRD
    (1) dateien nimmt auch geänderte src/*.sh, deren Stamm im Punkt steht, auch mit -.
    (2) anfrage nennt ein Bash-Projekt und zäunt .sh als bash ein; bei .py bleibt es Python.
    (3) teiltexte zerlegt ein Skript nach seinen Funktionen (bashteile).
    (4) doppel erkennt einen Ort in .sh, ziel macht aus - im Stamm _, ort_namen nimmt die Funktionen eines Skripts.
"""
import sweep

SKRIPT = ("#!/usr/bin/env bash\nset -euo pipefail\n\nversion() {\n    echo 13\n}\n\nupdates() {\n    echo 0\n}\n\n"
          "version\nupdates\n")
PUNKT = "debian-assistent.start: status ruft status.sh; version und updates geben je eine Zeile aus."


def test_dateien_nimmt_skripte():
    geaendert = ["src/debian-assistent.sh", "src/status.sh", "src/fremd.sh", "src/x.py"]
    assert sweep.dateien(PUNKT, geaendert) == ["src/debian-assistent.sh", "src/status.sh"]


def test_anfrage_nennt_die_sprache_der_dateien():
    text = sweep.anfrage("harry", PUNKT, [], [], "", {"src/status.sh": SKRIPT})
    assert "in einem Bash-Projekt" in text and "Python-Projekt" not in text
    assert "```bash\n#!/usr/bin/env bash" in text
    text = sweep.anfrage("marv", "x", [], [], "", {"src/x.py": "def f():\n    pass\n"})
    assert "in einem Python-Projekt" in text and "```python\ndef f():" in text


def test_teiltexte_zerlegt_ein_skript_nach_funktionen():
    texte = sweep.teiltexte("harry", PUNKT, ([], []), "", {"src/status.sh": SKRIPT})
    assert len(texte) == 2
    assert "src/status.sh (version)" in texte[0] and "echo 13" in texte[0] and "echo 0" not in texte[0]
    assert "src/status.sh (updates)" in texte[1] and "echo 0" in texte[1]


def test_doppel_ziel_und_ort_namen_in_bash():
    buch = ("# Beutebuch\n\n## Funde\n\n### HM-5 — alt\n- **Status**: an Frank übergeben\n"
            "- **Erwartung**: Zusicherung \"version zeigt 13\": 13\n- **Ort des Fixes**: `src/status.sh`\n"
            "- **Reproducer-Test**: `tests/test_hm5_status.py`\n")
    fund = {"Erwartung": ['Zusicherung "version zeigt 13": 13']}
    assert sweep.doppel(buch, fund, ["src/status.sh"]) == "HM-5"
    assert sweep.ziel("HM-7", ["src/debian-assistent.sh"]) == "tests/test_hm7_debian_assistent.py"
    fund = {"Reproschritte": ["1. `bash src/status.sh`"], "Erwartung": ["`version` gibt 13 aus"],
            "Realität": ["`updates` fehlt"]}
    assert sweep.ort_namen(fund, {"src/status.sh": SKRIPT}) == ["version", "updates"]
