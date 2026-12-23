"""Skizze H, Welle S9c (BL-397): die Mindestqualität im Bau — shellcheck für Bash, ruff für Python.

DER ANLASS (2026-12-08, vor S9; 2026-12-09, vor S9c)
    Der Owner, wörtlich: „Mindestens eine gute bis sehr gute Programmierqualität gewährleisten können.“ Die Karten
    sagen dem Modell, wie das Projekt programmiert; eine Prüfung im Bau hält die Untergrenze. Vor S9c hat der Owner
    beide Werkzeuge installiert, wörtlich: „Ja, mit apt (Recommended)“ und „Ja, mit pipx (Recommended)“.

WAS HIER GEPRUEFT WIRD
    (1) Die Tabelle der Sprachen trägt je Sprache die Prüfung mit festen Regeln: shellcheck ab der Stufe info, ruff
        --isolated mit E4, E7, E9, F und B ohne B905, für Python 3.11; das Programm nennt WERKBANK_<PROGRAMM>.
    (2) guete.befunde liest beide Formate; guete.neue zählt nur, was die Änderung neu hineinbringt, auch wenn ein alter
        Befund weiterrutscht; fehlt das Werkzeug oder endet es mit eigenem Fehler, gibt es einen Hinweis und keinen
        Befund.
    (3) bau: Ein neuer Befund ist ein gescheiterter Versuch, und der nächste Versuch bekommt ihn; ein alter Befund
        hält nichts auf; ohne Werkzeug baut bau wie bisher, und das Log sagt es.
    (4) Mit den echten Werkzeugen, nur wo sie liegen: die Formate stimmen, und jedes Beispiel der Karten besteht die
        Mindestqualität seiner Sprache.
    (5) Die Tests der Werkbank fahren die Werkzeuge der Maschine nicht, außer ein Test setzt sie.
"""
import os
import shutil
from pathlib import Path
from types import SimpleNamespace

import pytest

import bau
import guete
import wege
import wissen
from attrappe_server import Attrappe
from test_bau import Umg, antwort_strom, eigen, _commit, _schreibe  # noqa: F401
from test_kit_s8a_bash import (ALT_SH, BASH, GUT_SH, PLAN, PLAN_SH, QUELLE_SH, SKRIPT, TEST_ALT, TEST_NEU,  # noqa: F401
                               bash_projekt, _toml)

SH, PY = wege.SPRACHEN["bash"], wege.SPRACHEN["python"]
ATTRAPPE = """#!/usr/bin/env bash
# Eine Attrappe von shellcheck: je Zeile mit BOESE ein Befund im Format gcc.
datei="${!#}"
nr=0
rc=0
while IFS= read -r zeile || [[ -n "$zeile" ]]; do
    nr=$((nr + 1))
    if [[ "$zeile" == *BOESE* ]]; then
        printf '%s:%s:1: warning: Hier ist es boese. [SC9999]\\n' "$datei" "$nr"
        rc=1
    fi
done < "$datei"
exit "$rc"
"""
BOESE_SH = ("datei: src/status.sh\n<<<<<<< SEARCH\n    echo alt\n=======\n    echo neu\n    : BOESE\n"
            ">>>>>>> REPLACE\n")
ECHT_SHELLCHECK, ECHT_RUFF = shutil.which("shellcheck"), shutil.which("ruff")
MIT_ATTRAPPE = pytest.mark.skipif(os.name == "nt", reason="Die Attrappe ist ein Skript mit Shebang; Windows "
                                  "startet es nicht direkt.")


def _attrappe(tmp_path, inhalt=ATTRAPPE, code=None):
    datei = tmp_path / "attrappe" / "shellcheck"
    datei.parent.mkdir(parents=True, exist_ok=True)
    datei.write_text(inhalt if code is None else f"#!/usr/bin/env bash\necho kaputt >&2\nexit {code}\n",
                     encoding="utf-8")
    datei.chmod(0o755)
    return datei


# --- (1) die Tabelle ------------------------------------------------------------------------------------------------

def test_die_tabelle_traegt_je_sprache_die_pruefung_mit_festen_regeln():
    assert SH.guete == ("shellcheck", "--shell=bash", "--severity=info", "--format=gcc")
    assert PY.guete == ("ruff", "check", "--isolated", "--no-cache", "--output-format=concise",
                        "--select=E4,E7,E9,F,B", "--ignore=B905", "--target-version=py311")


# --- (2) befunde und neue -------------------------------------------------------------------------------------------

def test_befunde_liest_shellcheck_und_ruff():
    aus = ("src/a.sh:4:8: note: Double quote to prevent globbing and word splitting. [SC2086]\n"
           "src/b.py:1:8: F401 [*] `os` imported but unused\n"
           "src/c.py:1:7: invalid-syntax: Expected a parameter\nFound 3 errors.\n")
    assert [(b.zeile, b.code, b.meldung) for b in guete.befunde(aus)] == [
        (4, "SC2086", "Double quote to prevent globbing and word splitting."),
        (1, "F401", "`os` imported but unused"), (1, "invalid-syntax", "Expected a parameter")]


@MIT_ATTRAPPE
def test_neue_zaehlt_nur_was_die_aenderung_bringt(tmp_path, monkeypatch):
    monkeypatch.setenv("WERKBANK_SHELLCHECK", str(_attrappe(tmp_path)))
    (tmp_path / "src").mkdir()
    vorher = b"#!/usr/bin/env bash\n: BOESE alt\n"
    (tmp_path / "src" / "a.sh").write_text("#!/usr/bin/env bash\n# neu davor\n: BOESE alt\n: BOESE neu\n",
                                           encoding="utf-8")
    neu, hinweis = guete.neue(SH, tmp_path, "src/a.sh", vorher)
    assert (hinweis, [b.text() for b in neu]) == ("", ["Zeile 4: SC9999 Hier ist es boese."])
    assert len(guete.neue(SH, tmp_path, "src/a.sh")[0]) == 2, "Eine neue Datei: jeder Befund ist neu."


@MIT_ATTRAPPE
def test_ohne_werkzeug_oder_mit_eigenem_fehler_ein_hinweis(tmp_path, monkeypatch):
    (tmp_path / "a.sh").write_text(": BOESE\n", encoding="utf-8")
    assert guete.neue(SH, tmp_path, "a.sh") == ([], "shellcheck fehlt")
    monkeypatch.setenv("WERKBANK_SHELLCHECK", str(_attrappe(tmp_path, code=3)))
    assert guete.neue(SH, tmp_path, "a.sh") == ([], "shellcheck Code 3: kaputt")


# --- (3) bau --------------------------------------------------------------------------------------------------------

@BASH
@MIT_ATTRAPPE
def test_ein_neuer_befund_scheitert_und_der_naechste_versuch_bekommt_ihn(tmp_path, bash_projekt):
    umg = Umg(tmp_path, bash_projekt)
    with Attrappe("drehbuch", drehbuch=[antwort_strom(BOESE_SH), antwort_strom(GUT_SH)]) as a:
        r = umg.starte(a.url, PLAN, 1, WERKBANK_SHELLCHECK=str(_attrappe(tmp_path)))
        anfragen = [x["koerper"]["messages"][0]["content"][0]["text"] for x in a.anfragen]
    assert r.returncode == 0, r.stderr[-1500:]
    assert len(anfragen) == 2
    assert "Mindestqualität, neu durch diese Änderung: shellcheck src/status.sh: Zeile 5: SC9999" in anfragen[1]
    assert "BOESE" not in (Path(bash_projekt) / SKRIPT).read_text(encoding="utf-8")


@BASH
@MIT_ATTRAPPE
def test_ein_alter_befund_haelt_nichts_auf(tmp_path, bash_projekt):
    alt = ALT_SH.replace("zeige\n", ": BOESE seit jeher\nzeige\n")
    _schreibe(bash_projekt, SKRIPT, alt)
    _commit(bash_projekt, "ein alter Befund")
    umg = Umg(tmp_path, bash_projekt)
    with eigen(GUT_SH) as a:
        r = umg.starte(a.url, PLAN, 1, WERKBANK_SHELLCHECK=str(_attrappe(tmp_path)))
    assert r.returncode == 0, r.stderr[-1500:]


@BASH
def test_ohne_werkzeug_baut_bau_wie_bisher_und_das_log_sagt_es(tmp_path, bash_projekt):
    umg = Umg(tmp_path, bash_projekt)
    with eigen(GUT_SH) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stderr[-1500:]
    assert "[bau] guete uebersprungen: shellcheck fehlt" in r.stderr


# --- (4) die echten Werkzeuge ---------------------------------------------------------------------------------------

@pytest.mark.skipif(ECHT_SHELLCHECK is None, reason="shellcheck fehlt auf dieser Maschine")
def test_shellcheck_findet_ein_fehlendes_quoting(tmp_path, monkeypatch):
    monkeypatch.setenv("WERKBANK_SHELLCHECK", ECHT_SHELLCHECK)
    (tmp_path / "a.sh").write_text('#!/usr/bin/env bash\nrm -rf $1/alt\n', encoding="utf-8")
    neu, hinweis = guete.neue(SH, tmp_path, "a.sh")
    assert hinweis == "" and [b.code for b in neu] == ["SC2086"], neu


@pytest.mark.skipif(ECHT_RUFF is None, reason="ruff fehlt auf dieser Maschine")
def test_ruff_findet_einen_ungenutzten_import(tmp_path, monkeypatch):
    monkeypatch.setenv("WERKBANK_RUFF", ECHT_RUFF)
    (tmp_path / "a.py").write_text("import os\n\n\ndef f(x=[]):\n    return x\n", encoding="utf-8")
    neu, hinweis = guete.neue(PY, tmp_path, "a.py")
    assert hinweis == "" and [b.code for b in neu] == ["F401", "B006"], neu


@pytest.mark.parametrize("sprache, karte", [(s, k) for s in wissen.sprachen() for k in wissen.index(s)],
                         ids=lambda x: getattr(x, "datei", x))
def test_jedes_beispiel_der_karten_besteht_die_mindestqualitaet(tmp_path, monkeypatch, sprache, karte):
    for zaun, code in wissen.codebloecke(wissen.lesen(sprache, karte)):
        if zaun not in ("bash", "python"):
            continue  # Welle S75d: javascript prüft test_bl395_s75e mit jsguete; html und css haben keine Prüfung
        echt, ziel = (ECHT_SHELLCHECK, SH) if zaun == "bash" else (ECHT_RUFF, PY)
        if echt is None:
            pytest.skip(f"{ziel.guete[0]} fehlt auf dieser Maschine")
        monkeypatch.setenv(f"WERKBANK_{ziel.guete[0].upper()}", echt)
        datei = tmp_path / f"beispiel{ziel.endung}"
        datei.write_text(code, encoding="utf-8")
        neu, hinweis = guete.neue(ziel, tmp_path, datei.name)
        assert (hinweis, [b.text() for b in neu]) == ("", []), f"{sprache}/{karte.datei}"


# --- (5) die Werkzeuge der Maschine ---------------------------------------------------------------------------------

def test_die_tests_der_werkbank_fahren_die_werkzeuge_der_maschine_nicht():
    assert guete.programm(SH) is None and guete.programm(PY) is None
    assert guete.programm(SimpleNamespace(guete=())) is None
    assert bau.guete is guete
