"""Skizze H, Welle S8c2 (BL-385): Frank und Axel lesen Skripte in Bash.

DER ANLASS (2026-12-08)
    Nach S8c1 melden Harry und Marv Funde auch an src/*.sh. Frank nahm aber nur src/*.py als Dateien eines Funds,
    las Namen am Ort, in der Akte und um zitierten Code nur über ast und schrieb den Reproducer-Test „eines
    Python-Projekts“ mit import; Axel nannte ein Python-Projekt, zäunte jede Datei als python ein und meldete in
    einem Bash-Projekt jedes Attribut des Tests (r.stdout, r.returncode) als im Code fehlend.

WAS HIER GEPRUEFT WIRD
    (1) frank.pruefe nimmt src/*.sh; ort_namen nimmt keinen Teil eines Dateinamens .sh; akte_namen, zitat_namen und
        code_aus_erwartung lesen ein Skript nach seinen Teilen (bashteile); der Testschreiber für Bash ruft die
        Skripte als Prozess auf.
    (2) axel.anfrage nennt ein Bash-Projekt und zäunt .sh als bash ein; fehlende_namen liest die Wörter auch aus
        src/*.sh und kennt die Attribute eines subprocess-Ergebnisses.
"""
import axel
import frank
import wege

SKRIPT = ("#!/usr/bin/env bash\nset -euo pipefail\n\nQUELLE=\"${QUELLE:-/etc/os-release}\"\n\n"
          "version() {\n    grep -m1 '^VERSION_ID=' \"$QUELLE\" | cut -d= -f2\n}\n\n"
          "updates() {\n    echo 0\n}\n\nversion\nupdates\n")
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-3 — version liest die falsche Zeile\n- **Angreifer**: Marv (lokal)\n"
        f"- **Status**: {frank.OFFEN}\n- **Reproschritte**: `bash src/status.sh`\n"
        "- **Erwartung**: `status.version` gibt nur die Nummer aus; Zitat `grep -m1 '^VERSION_ID=' \"$QUELLE\"`\n"
        "- **Realität**: mit Anführungszeichen\n- **Ort des Fixes**: `src/status.sh` (`version`)\n"
        "- **Reproducer-Test**: `tests/test_hm3_status.py`\n")
AKTE = "# Akte HM-3\n\n## Schrittweiser Fix-Plan\n\n1. In `version` die Anführungszeichen entfernen; `updates` bleibt.\n"
TEST = ("import subprocess\nfrom pathlib import Path\n\nWURZEL = Path(__file__).resolve().parents[1]\n\n\n"
        "def test_version():\n    r = subprocess.run(['bash', str(WURZEL / 'src' / 'status.sh')], capture_output=True, "
        "text=True)\n    assert r.returncode == 0 and r.stdout.strip() == '13'\n")


def _projekt(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "status.sh").write_text(SKRIPT, encoding="utf-8")
    return tmp_path


def test_frank_liest_einen_fund_an_einem_skript(tmp_path):
    w = _projekt(tmp_path)
    f = frank.fund(BUCH, "HM-3")
    assert frank.pruefe(f, w) == (["src/status.sh"], [])
    assert frank.ort_namen("- **Ort des Fixes**: `src/status.sh` (`version`), `status.sh`\n") == ["version"]
    inhalte = {"src/status.sh": SKRIPT}
    assert frank.akte_namen(AKTE, inhalte) == ["version", "updates"]
    assert frank.zitat_namen(f["block"], inhalte) == ["version"]
    code = frank.code_aus_erwartung(w, f, [])
    assert "--- src/status.sh: version ---\n```bash\nversion() {" in code and "updates" not in code


def test_frank_schreibt_den_test_fuer_bash():
    assert frank.testschreiber(["src/status.sh"]) is frank.TESTSCHREIBER_BASH
    assert frank.testschreiber(["src/rechner.py"]) is frank.TESTSCHREIBER
    assert "eines Bash-Projekts" in frank.TESTSCHREIBER_BASH and "import bausteine" not in frank.TESTSCHREIBER_BASH
    assert "subprocess.run" in frank.TESTSCHREIBER_BASH


def test_axel_liest_ein_skript(tmp_path):
    w = _projekt(tmp_path)
    f = frank.fund(BUCH, "HM-3")
    text = axel.anfrage(f, "kein Versuch grün", "tests/test_hm3_status.py", TEST, [], {"src/status.sh": SKRIPT})
    assert "eines Bash-Projekts" in text and "Python-Projekts" not in text
    assert "```bash\n#!/usr/bin/env bash" in text
    assert axel.fehlende_namen(w, TEST) == []
    assert axel.fehlende_namen(w, TEST.replace("r.stdout.strip()", "r.versionsnummer")) == ["versionsnummer"]
    assert wege.sprache_aus_dateien(["src/status.sh", "src/a.sh (x)"]).name == "bash"
    assert wege.sprache_aus_dateien(["src/status.sh", "src/a.py"]).name == "python"
