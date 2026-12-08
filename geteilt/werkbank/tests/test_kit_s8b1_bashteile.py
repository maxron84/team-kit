"""Skizze H, Welle S8b1 (BL-385): die Teile eines Bash-Skripts — für Schnitt, Vorlage, Einsetzen und Wortlaut.

DER ANLASS (2026-12-08)
    `plan` setzt die Vorlagen einer Kaskade in einer Wegwerf-Kopie ein und fährt die Abnahmetests dagegen; das
    Einsetzen ging über den Syntaxbaum von Python. In `Feld J` ist das Produkt Bash, und sein Einstieg trägt das case
    oben im Skript, nicht in einer Funktion — Kaskade 1 muss genau dort den Befehl status ergänzen.

WAS HIER GEPRUEFT WIRD
    (1) teile/namen: Funktionen (name() {, name() mit { in der nächsten Zeile, function name, eine Zeile),
        Zuweisungen oberster Ebene, der Startblock nach der letzten Funktion (START), der Kopf bleibt außen vor;
        Kommentare direkt über einer Funktion gehören zu ihr.
    (2) einsetzen: neu ist der Code allein; sonst ersetzt jeder Teil des Codes den gleichnamigen der Datei, eine neue
        Funktion kommt hinter die letzte, eine neue Zuweisung vor die erste Funktion, ein Startblock ersetzt den der
        Datei; Code oberster Ebene vor der letzten Funktion des Codes ist ein Fehler.
    (3) zeichenketten: Texte in "…" und '…' und der Rumpf eines Heredocs.
    (4) syntaxfehler: bash -n über den Code.
"""
import shutil

import pytest

import bashteile

GERUEST = """#!/usr/bin/env bash
# debian-assistent — Setup-Assistent
#
# Gerüst.
set -euo pipefail

hilfe() {
    cat <<'EOF'
debian-assistent — Setup-Assistent und Berater für Debian, im Terminal.

Aufruf: debian-assistent.sh [--hilfe]
EOF
}

case "${1:-}" in
    "" | --hilfe | -h) hilfe ;;
    *) echo "debian-assistent: unbekannte Angabe: $1" >&2; hilfe >&2; exit 2 ;;
esac
"""


def test_die_teile_des_geruests():
    assert bashteile.namen(GERUEST) == ["hilfe", bashteile.START]
    arten = [(t.art, t.name) for t in bashteile.teile(GERUEST) if t.art != "leer"]
    assert arten == [("kopf", None), ("funktion", "hilfe"), ("start", bashteile.START)]
    start = [t for t in bashteile.teile(GERUEST) if t.art == "start"][0]
    assert start.zeilen[0] == 'case "${1:-}" in' and start.zeilen[-1] == "esac"


def test_formen_einer_funktion_zuweisungen_und_kommentare():
    text = ("#!/usr/bin/env bash\nset -eu\nQUELLE=\"${QUELLE:-/etc/os-release}\"\nLISTE=(\n    a\n    b\n)\n\n"
            "# zeigt die Version\nversion() {\n    echo 1\n}\n\nfunction zeige\n{\n    :\n}\n"
            "kurz() { echo k; }\nfunction lang() {\n    :\n}\n\nversion\n")
    assert bashteile.namen(text) == ["QUELLE", "LISTE", "version", "zeige", "kurz", "lang", bashteile.START]
    version = [t for t in bashteile.teile(text) if t.name == "version"][0]
    assert version.zeilen[0] == "# zeigt die Version", version.zeilen
    liste = [t for t in bashteile.teile(text) if t.name == "LISTE"][0]
    assert liste.zeilen == ["LISTE=(", "    a", "    b", ")"]


def test_ohne_funktion_ist_alles_nach_dem_kopf_der_startblock():
    text = "#!/usr/bin/env bash\n# nur ein Aufruf\nset -e\n\necho hallo\nX=1\n"
    assert bashteile.namen(text) == [bashteile.START]


def test_eine_offene_funktion_ist_ein_fehler():
    with pytest.raises(bashteile.TeilFalsch, match="zeige"):
        bashteile.teile("zeige() {\n    echo x\n")


def test_einsetzen_neu_ist_der_code_allein():
    assert bashteile.einsetzen("egal\n", "\n#!/usr/bin/env bash\necho x\n\n", neu=True) == "#!/usr/bin/env bash\necho x\n"


def test_einsetzen_ersetzt_fuegt_ein_und_tauscht_den_startblock():
    code = ('STATUS_QUELLE="${STATUS_QUELLE:-/etc/os-release}"\n\n'
            "hilfe() {\n    echo neu\n}\n\nstatus() {\n    echo status\n}\n\n"
            'case "${1:-}" in\n    status) status ;;\n    *) hilfe ;;\nesac\n')
    neu = bashteile.einsetzen(GERUEST, code, neu=False)
    assert neu.startswith("#!/usr/bin/env bash\n# debian-assistent — Setup-Assistent\n")
    assert neu.count("hilfe() {") == 1 and "    echo neu\n" in neu and "cat <<'EOF'" not in neu
    assert neu.index('STATUS_QUELLE="') < neu.index("hilfe() {") < neu.index("status() {") < neu.index('case "${1:-}"')
    assert "status) status ;;" in neu and "unbekannte Angabe" not in neu
    assert bashteile.namen(neu) == ["STATUS_QUELLE", "hilfe", "status", bashteile.START]


def test_einsetzen_ohne_startblock_im_code_laesst_ihn_stehen():
    code = "status() {\n    echo status\n}\n"
    neu = bashteile.einsetzen(GERUEST, code, neu=False)
    assert neu.index("hilfe() {") < neu.index("status() {") < neu.index('case "${1:-}"')
    assert "unbekannte Angabe" in neu


def test_code_oberster_ebene_vor_der_letzten_funktion_des_codes_ist_ein_fehler():
    with pytest.raises(bashteile.TeilFalsch, match="Zeile 1 des Codes"):
        bashteile.einsetzen(GERUEST, "echo los\nstatus() {\n    :\n}\n", neu=False)


def test_zeichenketten():
    code = ("hilfe() {\n    cat <<'EOF'\nAufruf: x [--hilfe]\nZweite Zeile\nEOF\n}\n"
            "echo \"debian-assistent: unbekannte Angabe: $1\" >&2\nprintf '%s\\n' 'Version:'\n")
    ketten = bashteile.zeichenketten(code)
    assert "Aufruf: x [--hilfe]\nZweite Zeile" in ketten
    assert "debian-assistent: unbekannte Angabe: $1" in ketten and "Version:" in ketten


@pytest.mark.skipif(shutil.which("bash") is None, reason="bash fehlt")
def test_syntaxfehler():
    assert bashteile.syntaxfehler(GERUEST) == ""
    assert "syntax error" in bashteile.syntaxfehler("if then\n")
