"""Skizze H, Welle S13a (BL-410): Der Startblock eines neuen Skripts ist ein Platzhalter, wenn eine spätere Stufe ihn
ändert; einen Grund, den das Programm selbst erkennt, urteilt keine Runde.

DER ANLASS (2026-12-10)
    Im vierten Plan in Bash in `Feld J` (Kaskade 1, lokal) legte Stufe 1 das Skript neu an, nach den Regeln des Kits
    mit einem Startblock, der nur die Version ausgibt. Ihr Test startete das Skript als Prozess und verlangte genau
    diese eine Zeile; seit S12a durfte er das. Stufe 4 verdrahtet den Startblock mit vier Zeilen, wie der Auftrag es
    will, und gegen sie war der Test von Stufe 1 rot. Beide Runden urteilten „Vorlage“ und schrieben Stufe 4 neu statt
    den Test; der Lauf endete mit Exit 6. Der Owner, wörtlich: „Kit verbessern (S13), heute neu planen
    (Recommended)“.

WAS HIER GEPRUEFT WIRD
    (1) planer.ablauf_fehler: Legt eine Stufe ein Skript neu an und ändert eine spätere seinen Startblock, ist ihr
        Test rot, wenn er ein Skript als Prozess startet, mit dem Grund und der Nummer der späteren Stufe. Eine Stufe,
        die einen Startblock ändert, darf es weiter, auch wenn eine spätere ihn noch einmal ändert; ebenso eine neue
        Stufe, deren Startblock keine spätere ändert oder nur den eines anderen Skripts.
    (2) planer.ablauf_hinweis sagt es dem Testschreiber vorab, und plan gibt es ihm beim ersten Test der Stufe mit.
    (3) planer.selbst: Ist ein Test aus so einem Grund rot (ablauf_fehler), fragt keine Runde nach dem Urteil; der
        Test wird mit dem Grund neu geschrieben, und die Runde zählt. Das gilt für den eigenen Test einer Stufe und
        für den einer früheren.
    (4) Die Vorgaben an Testschreiber und Runde und die Karte „Tests mit pytest“ sagen es.
"""
import shutil
from types import SimpleNamespace

import pytest

import abnahmetest
import bauauftrag
import lmrest
import lmsteuerung
import planer
import wege
import wissen

MIT_BASH = pytest.mark.skipif(shutil.which("bash") is None, reason="bash fehlt")
S = chr(0x2014)
Z = "`" * 3
AUF, ZU = chr(0x201E), chr(0x201C)
BASH = wege.SPRACHEN["bash"]
ORT = "plans/team-kaskade-1-stand/auftrag.md"
PLAN = "plans/team-kaskade-1-stand.md"
WAECHTER = 'if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then\n'

SKRIPT = ("#!/usr/bin/env bash\nset -euo pipefail\n\n# Die Version.\nversion() {\n"
          '    echo "Debian-Version: 13"\n}\n\n' + WAECHTER + "    version\nfi\n")
EINS = f"**Umsetzung:** neu.\n\n{Z}bash\n{SKRIPT}{Z}"
ZWEI = f"**Umsetzung:** die Zahl.\n\n{Z}bash\n# Eine feste Zahl.\nzahl() {{\n    echo 7\n}}\n{Z}"
ABLAUF = f"**Umsetzung:** der Ablauf.\n\n{Z}bash\n{WAECHTER}    version\n    echo fertig\nfi\n{Z}"
SCHNITT = [{"nr": 1, "titel": "Version", "datei": "src/status.sh", "neu": True, "funktionen": [], "inhalt": "v."},
           {"nr": 2, "titel": "Zahl", "datei": "src/status.sh", "neu": False, "funktionen": ["zahl"], "inhalt": "z."},
           {"nr": 3, "titel": "Ablauf", "datei": "src/status.sh", "neu": False, "funktionen": ["start"],
            "inhalt": "a."}]
TEXTE = [EINS, ZWEI, ABLAUF]

KOPF = '''import subprocess
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[1]
SKRIPT = WURZEL / "src" / "status.sh"


'''
# der Fall aus `Feld J`: Stufe 1 legt das Skript neu an, ihr Test startet es als Prozess
TEST_ABLAUF = KOPF + '''def test_status():
    r = subprocess.run(["bash", str(SKRIPT)], capture_output=True, text=True, timeout=30)
    assert r.stdout == "Debian-Version: 13\\n"
'''
TEST_FUNKTION = KOPF + '''def test_version():
    r = subprocess.run(["bash", "-c", 'source "$1" && version', "_", str(SKRIPT)], capture_output=True, text=True,
                       timeout=30)
    assert (r.returncode, r.stdout) == (0, "Debian-Version: 13\\n"), r.stderr
'''
TEST_GANZ = KOPF + '''def test_status():
    r = subprocess.run(["bash", str(SKRIPT)], capture_output=True, text=True, timeout=30)
    assert (r.returncode, r.stdout) == (0, "Debian-Version: 13\\nfertig\\n"), r.stderr
'''
PLATZHALTER = ("Stufe 1 legt src/status.sh neu an, und Stufe 3 ändert danach seinen Startblock; bis dahin ist er ein "
               "Platzhalter.")


# --- (1) planer.ablauf_fehler ---------------------------------------------------------------------------------------

def test_der_startblock_einer_neuen_stufe_ist_ein_platzhalter_wenn_eine_spaetere_ihn_aendert():
    assert planer.ablauf_fehler(SCHNITT, TEXTE, 1, TEST_ABLAUF) == (
        PLATZHALTER + " Ihr Test startet aber ein Skript als Prozess (Zeile 9). Prüfe nur die Funktionen dieser "
        "Stufe: das Skript mit source laden und die Funktion rufen. Den Ablauf prüft der Test von Stufe 3.")
    assert planer.ablauf_fehler(SCHNITT, TEXTE, 1, TEST_FUNKTION) == ""
    assert planer.ablauf_fehler(SCHNITT, TEXTE, 3, TEST_GANZ) == "", "Stufe 3 verdrahtet den Ablauf."
    assert planer.ablauf_fehler(SCHNITT, TEXTE, 2, TEST_ABLAUF).startswith("Stufe 2 legt keinen Startblock an"), \
        "S12a bleibt."


def test_ohne_spaetere_aenderung_oder_mit_startblock_wie_bisher():
    assert planer.ablauf_fehler(SCHNITT[:2], TEXTE[:2], 1, TEST_ABLAUF) == "", "Keine spätere Stufe ändert ihn."
    anderes = [SCHNITT[0], dict(SCHNITT[2], nr=2, datei="src/einstieg.sh")]
    assert planer.ablauf_fehler(anderes, [EINS, ABLAUF], 1, TEST_ABLAUF) == "", "Der Startblock eines anderen Skripts."
    zweimal = [SCHNITT[0], dict(SCHNITT[2], nr=2), SCHNITT[2]]
    assert planer.ablauf_fehler(zweimal, [EINS, ABLAUF, ABLAUF], 2, TEST_GANZ) == "", \
        "Eine Stufe, die den Startblock ändert, prüft den Ablauf, auch wenn eine spätere ihn noch einmal ändert."
    py = [dict(SCHNITT[0], datei="src/status.py"), dict(SCHNITT[2], datei="src/status.py")]
    python = f"**Umsetzung:** x.\n\n{Z}python\nX = 1\n{Z}"
    assert planer.ablauf_fehler(py, [python, python], 1, TEST_ABLAUF) == ""


# --- (2) der Hinweis vorab ------------------------------------------------------------------------------------------

def test_der_hinweis_fuer_den_testschreiber():
    assert planer.ablauf_hinweis(SCHNITT, TEXTE, 1) == (
        PLATZHALTER + " Prüfe nur die Funktionen von Stufe 1 über source, starte kein Skript als Prozess; den Ablauf "
        "prüft der Test von Stufe 3.")
    assert planer.ablauf_hinweis(SCHNITT, TEXTE, 2) == ("Stufe 2 legt keinen Startblock an und ändert keinen: Prüfe "
                                                        "nur ihre Funktionen über source, starte kein Skript als "
                                                        "Prozess.")
    assert planer.ablauf_hinweis(SCHNITT, TEXTE, 3) == ""
    assert planer.ablauf_hinweis(SCHNITT[:2], TEXTE[:2], 1) == ""


class _Sitzung:
    def __init__(self, *a, **k):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, schluessel):
        return 0.0


def _wurzel(tmp_path):
    w = tmp_path / "projekt"
    (w / "src").mkdir(parents=True)
    (w / "werkbank.toml").write_text('[techstack]\nstack = "bash"\n', encoding="utf-8")
    (w / "pyproject.toml").write_text('[tool.pytest.ini_options]\ntestpaths = ["tests"]\n', encoding="utf-8")
    return w


@MIT_BASH
def test_plan_gibt_den_hinweis_beim_ersten_test_der_stufe_mit(tmp_path, monkeypatch):
    w = _wurzel(tmp_path)
    (w / ORT).parent.mkdir(parents=True)
    (w / ORT).write_text("**Plan:** Kaskade 1 " + S + " Stand\n**Typ:** Produkt\n**Auftrag:** zeigt den Stand.\n"
                         f"**Vorbild:** keins\n---\n\n## Schnittstelle\n\n- src/status.sh (neu) schreibt "
                         f"{AUF}Debian-Version: 13{ZU}, dann fertig.\n", encoding="utf-8")
    schnitt = (f"## Stufe 1 {S} Version\nneu: src/status.sh\nfunktion: version\ninhalt: die Version.\n\n"
               f"## Stufe 2 {S} Ablauf\naendern: src/status.sh\nfunktion: start\ninhalt: der Ablauf.\n")
    antworten = {"schnitt": [schnitt], "vorlage": [EINS, ABLAUF],
                 "fokus": [f"{Z}fokus\nnaht: status.version: gibt die Version aus.\n{Z}\n"]}
    vorgaben, anfragen, gesehen = planer.vorgaben(BASH, w), [], {}

    def auftrag(url, modell, text, max_tokens=0, denkstufe=""):
        was = next(was for was in ("runde", "vorlage", "schnitt", "fokus") if text.startswith(vorgaben[was]))
        anfragen.append(was)
        return SimpleNamespace(text=antworten[was].pop(0), prompt_token=1, ausgabe_token=1, denk_token=0,
                               einlesen_s=0.0, erzeugen_s=0.0)

    def abnahme_lokal(wurzel, plan, stufe, **weiter):
        gesehen[stufe] = weiter.get("zusatz", "")
        quelle = wurzel / bauauftrag.lies(wurzel, plan, stufe, "bash").abnahme[0].quelle
        quelle.parent.mkdir(parents=True, exist_ok=True)
        quelle.write_text({1: TEST_FUNKTION, 2: TEST_GANZ}[stufe], encoding="utf-8")
        return {"code": 0, "geschrieben": [str(quelle)], "uebersprungen": [], "fehler": []}

    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", abnahme_lokal)
    monkeypatch.delenv("WERKBANK_OPENROUTER", raising=False)
    code, meldung = planer.lauf(w, ORT)
    assert code == 0, meldung
    assert anfragen == ["schnitt", "vorlage", "vorlage", "fokus"], "Keine Runde."
    assert gesehen[1] == ("=== DER STARTBLOCK ===\nStufe 1 legt src/status.sh neu an, und Stufe 2 ändert danach "
                          "seinen Startblock; bis dahin ist er ein Platzhalter. Prüfe nur die Funktionen von Stufe 1 "
                          "über source, starte kein Skript als Prozess; den Ablauf prüft der Test von Stufe 2.\n\n")
    assert gesehen[2] == "", "Stufe 2 verdrahtet den Ablauf: kein Hinweis."


# --- (3) planer.selbst: kein Urteil für einen Grund, den das Programm erkennt ---------------------------------------

def _projekt(tmp_path, tests):
    w = _wurzel(tmp_path)
    (w / "plans").mkdir()
    a = {"pfad": ORT, "plan": PLAN, "n": 1, "sprache": BASH,
         "kopf": {"Plan": "Kaskade 1 " + S + " Stand", "Typ": "Produkt", "Auftrag": "Stand.", "Vorbild": "keins"},
         "rumpf": "## Lage\n\nNeu.", "text": "AUFTRAG\n", "dateien": []}
    (w / PLAN).write_text(planer.plan_text(a, SCHNITT, TEXTE, ["naht: status.zahl: gibt 7 aus."]), encoding="utf-8")
    for nr, test in tests.items():
        quelle = w / bauauftrag.lies(w, PLAN, nr, "bash").abnahme[0].quelle
        quelle.parent.mkdir(parents=True, exist_ok=True)
        quelle.write_text(test, encoding="utf-8")
    return w, a


def _ohne_urteil(monkeypatch, gesehen):
    def auftrag(url, modell, text, max_tokens=0, denkstufe=""):
        raise AssertionError("Eine Runde fragte nach dem Urteil.")

    def abnahme_lokal(wurzel, plan, stufe, **weiter):
        gesehen.append((stufe, weiter["zusatz"], weiter["pruefen"](TEST_ABLAUF), weiter["pruefen"](TEST_FUNKTION)))
        quelle = wurzel / bauauftrag.lies(wurzel, plan, stufe, "bash").abnahme[0].quelle
        quelle.write_text(TEST_FUNKTION, encoding="utf-8")
        return {"code": 0, "geschrieben": [str(quelle)], "uebersprungen": [], "fehler": []}

    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", abnahme_lokal)


@MIT_BASH
def test_der_eigene_test_wird_ohne_urteil_neu_geschrieben(tmp_path, monkeypatch):
    w, a = _projekt(tmp_path, {1: TEST_ABLAUF})
    gesehen, rest = [], {1: 2, 2: 2, 3: 2}
    _ohne_urteil(monkeypatch, gesehen)
    assert planer.selbst(w, a, "http://x", w / "notizen", SCHNITT, TEXTE, [], SCHNITT[0], rest) == (0, "")
    assert rest == {1: 1, 2: 2, 3: 2}, "Die Runde zählt."
    ((stufe, zusatz, rot, gruen),) = gesehen
    assert stufe == 1 and zusatz.startswith(f"=== DER ALTE TEST WAR FALSCH ===\nGrund: {PLATZHALTER}")
    assert rot[0].startswith(f"gegen die Vorlagen rot: {PLATZHALTER}") and gruen == []


@MIT_BASH
def test_der_fruehere_test_wird_ohne_urteil_neu_geschrieben(tmp_path, monkeypatch):
    w, a = _projekt(tmp_path, {1: TEST_ABLAUF, 3: TEST_GANZ})
    gesehen, rest = [], {1: 2, 2: 2, 3: 2}
    _ohne_urteil(monkeypatch, gesehen)
    assert planer.selbst(w, a, "http://x", w / "notizen", SCHNITT, TEXTE, [], SCHNITT[2], rest) == (0, "")
    assert rest == {1: 2, 2: 2, 3: 1}, "Die Runde zählt bei der Stufe, die prüft."
    ((stufe, zusatz, rot, gruen),) = gesehen
    assert stufe == 1 and zusatz.startswith("=== DER TEST IST GEGEN EINE SPÄTERE STUFE ROT ===\nGrund: "
                                            + PLATZHALTER)
    assert ("grün ist. " + PLATZHALTER + " Prüfe nur die Funktionen von Stufe 1 über source") in zusatz
    assert rot[0].startswith(f"gegen die Vorlagen bis Stufe 3 rot: {PLATZHALTER}") and gruen == []


# --- (4) die Vorgaben und die Karte ---------------------------------------------------------------------------------

def test_die_vorgaben_und_die_karte_sagen_es():
    schreiber = " ".join(abnahmetest.AUFTRAG_TEST_BASH.split())
    assert ("Sagt der Abschnitt DER STARTBLOCK, dass eine spätere Stufe ihn ändert, ist er bis dahin ein Platzhalter, "
            "und der Test prüft nur die Funktionen (Welle S13a).") in schreiber
    runde = " ".join(planer.RUNDE_FRUEHER_BASH.split())
    assert ("Verlangt der frühere Test die ganze Ausgabe des Ablaufs, und ändert diese Stufe den Startblock, wie der "
            "Auftrag es will, ist das Urteil Test.") in runde
    for vorgabe in (abnahmetest.AUFTRAG_TEST, planer.RUNDE_FRUEHER):
        assert "Platzhalter" not in vorgabe and "ganze Ausgabe des Ablaufs" not in vorgabe
    tests = wissen.lesen("bash", next(k for k in wissen.index("bash") if k.datei == "tests.md"))
    assert ("den Platzhalter eines neuen Skripts, den eine spätere Stufe verdrahtet, prüft erst deren Test"
            in " ".join(tests.split()))
