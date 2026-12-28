"""Skizze H, Welle S82 (Kit-BL-593 bis Kit-BL-599): was der zweite Anlauf von Kaskade 6 im ersten Projekt in
JavaScript zeigte.

DER ANLASS
    Der Owner am 2026-12-25: „Der Lauf lief an. Ich habe jetzt abgebrochen, es gab wieder Fehler, bitte analysieren und
    handeln und selbständig durchziehen bis zum Update, ich bin afk.“ Der Lauf von plan brauchte 66 Minuten und kam
    nicht über die Selbstprüfung von Stufe 3 hinaus: starte bestätigt das Passen per Klick.
    - starte begann immer beim Anfang. Für einen Test des Passens musste der Testschreiber die Klicks bis zu einem
      Passen finden, und er rechnete sie im Kopf nach, 12 000 bis 25 000 Token lang. Drei Antworten zu Stufe 3 blieben
      leer, der erste Test war gegen die Vorlagen rot, zwei Runden schrieben ihn neu (Kit-BL-593). Zufallspartien mit
      dem Code des Plans zeigen, warum das nicht geht: Ein Passen kommt in etwa jeder dritten Partie, erst um den 56.
      bis 59. Zug; stets den ersten legalen Zug zu nehmen, führt zu keinem.
    - Der Testschreiber sah von Stufe 3 nur spiel.js: nicht gitter.js (was legalZuege liefert), nicht ansicht.js (wie
      eine Zelle heißt und was die Anzeige beim Passen sagt) (Kit-BL-594).
    - Nach dem Strg+C sah der Berater in stand nur „abgebrochen (Strg+C)“ und sagte dem Menschen „kein Fehler“; vorher
      waren vier Antworten leer geblieben und der Testschreiber einmal mit Exit 6 gescheitert (Kit-BL-595).
    - Die Notiz zu einer leeren Antwort zeigte rund 20 Token vom Ende des Stroms; was das Modell dachte, war nicht zu
      sehen. Alle zwölf Notizen im Feld enden mitten im Wort, mit dem Endgrund stop (Kit-BL-596).
    - Die Vorlage von Stufe 3 nahm legalZuege in den import aus gitter.js auf; die Selbstprüfung hängte ihn als
      zweiten import an, und spiel.js lud nicht mehr (SyntaxError: Identifier 'spielAnfang' has already been
      declared). Jeder Test der Stufe war gegen die Vorlagen rot, wie gut er auch war (Kit-BL-597).
    - Eine Probe mit dem Modell nach der ersten Fassung dieser Welle: Der Planer schrieb starte weiter mit drei
      Argumenten, wie der Auftrag sie nannte; die Regel allein reichte nicht (Kit-BL-593). Die zweite Probe zeigte
      dazu den Testschreiber von Stufe 1: 28 000 Token Denken, Feld für Feld im Kopf geprüft, dann leer nach 572 s;
      die Wiederholung mit dem Satz, warum sie leer blieb, ist meist schnell (Kit-BL-598). Der dritte Versuch baute
      eine Stellung, nach der das Spiel endete statt zu passen; dabei trug test_k3_stufe3.py genau die gesuchte
      Stellung, vom Programm geprüft, und der Testschreiber sah ihn nicht (Kit-BL-599).

WAS HIER GEPRUEFT WIRD
    (1) Planer, Karten, Testschreiber, Wiederholung und Briefing kennen die Naht: starte nimmt den Zustand, mit dem es
        beginnt, als letztes Argument; eine Vorlage, die starte ohne sie schreibt, ist nicht in Form.
    (2) Der Testschreiber liest die Module, die die Datei der Stufe lädt, wie die Stufen davor sie hinterlassen, und
        die vorhandenen Tests derselben Funktionen; passt die Anfrage damit nicht ins Fenster, geht sie ohne sie.
        Außer in JavaScript bleibt die Anfrage, wie sie war.
    (3) stand sagt nach einem Strg+C, was im Lauf vorher schiefging.
    (4) Die Notiz zu einer unbrauchbaren Antwort trägt das Ende des Denkens.
    (5) Ein import { … } aus einem Modul, aus dem die Datei schon so lädt, ersetzt den alten, mit den Namen beider.
    (6) Der Testschreiber denkt höchstens DENKGRENZE Stücke lang; ein Abbruch dort zählt wie eine leere Antwort.
"""
import json
import shutil
import time
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import pytest
from attrappe_server import Attrappe, stueck
from test_bau import _commit, _schreibe
from test_bl395_s75a_stack_und_bau_in_js import _toml
from test_bl395_s75b_plan_in_js import JS, _Sitzung
from test_bl587_s79_ordner_in_src import _closed, _projekt
from test_bl28_schreiben import GUT
from test_bl589_s81_k6_lehren import _auftrag_2, _erg

import abnahmetest
import bauauftrag
import jsteile
import lmrest
import lmsteuerung
import openrouter
import planer
import stand
import wege
import wissen
from modellwahl import MODELL_TURBO

KIT = Path(abnahmetest.__file__).resolve().parents[2]
Z = "`" * 3
PLAN = "plans/team-kaskade-1-klick.md"
SPIEL = ('import { spielAnfang } from "../logik/gitter.js";\n\n'
         "export function starte(wurzel) {\n  return spielAnfang();\n}\n")
PLANTEXT = ("# Kaskade 1 \u2014 Klick\n\n**Plan:** Kaskade 1 \u2014 Klick\n\n---\n\n"
            "## Stufe 1 \u2014 Klick bestätigt\n\n"
            f"Der Klick bestätigt das Passen.\n\n{Z}javascript\n"
            'import { spielAnfang, legalZuege } from "../logik/gitter.js";\n'
            'import { zeigeStand } from "./ansicht.js";\n\n'
            "export function starte(wurzel, anzeige, dok, zustand = spielAnfang()) {\n"
            "  zeigeStand(zustand, anzeige);\n  return zustand;\n}\n"
            f"{Z}\n\n{Z}bauauftrag\naendern: src/oberflaeche/spiel.js\nfunktion: starte\n"
            f"abnahme: tests/test_k1_stufe1.py\n{Z}\n")


# --- (1) die Naht ----------------------------------------------------------------------------------------------------

def test_der_planer_gibt_starte_den_anfangszustand():
    vorlage = planer.vorgaben(JS)["vorlage"]
    assert "export function starte(wurzel, anzeige, dok, zustand = anfang())" in vorlage
    assert "src/main.js ruft sie ohne" in vorlage and "(Kit-BL-593)" in vorlage
    for sprache in ("python", "bash"):
        assert "(Kit-BL-593)" not in planer.vorgaben(wege.SPRACHEN[sprache])["vorlage"]


def test_die_karten_zeigen_die_naht():
    geruest = wissen.lesen("js", wissen.karte("js", "geruest")[0])
    assert "export function starte(wurzel, anzeige, dok, zustand = anfang()) {" in geruest
    assert "`main.js` ruft es ohne" in geruest and "(Kit-BL-593)" in geruest
    tests = wissen.lesen("js", wissen.karte("js", "tests")[0])
    assert "def test_starte_beginnt_mit_dem_zustand_aus_dem_test():" in tests
    assert "DOKUMENT, zustand)" in tests and "klickt er nicht\n  nach (Kit-BL-593)" in tests
    assert "- Braucht ein Test einen Zustand mitten im Ablauf, gibt er ihn `starte` als letztes Argument mit" in tests


def _vorlage(code):
    return f"**Umsetzung:** starte.\n\n{Z}javascript\n{code}{Z}\n"


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js fehlt")
def test_eine_vorlage_ohne_naht_ist_nicht_in_form():
    ohne = ('import { anfang } from "../logik/regeln.js";\n\n'
            "export function starte(wurzel, anzeige, dok) {\n  return 1;\n}\n")
    with pytest.raises(planer.NichtInForm, match=r"starte nimmt den Zustand, mit dem es beginnt.*\(Kit-BL-593\)"):
        planer.vorlage_lesen(_vorlage(ohne), False, JS)
    mit = ohne.replace("dok) {", "dok, zustand = anfang()) {")
    assert planer.vorlage_lesen(_vorlage(mit), False, JS).startswith("**Umsetzung:**")
    mehrzeilig = "export async function starte(\n  wurzel,\n  zustand = anfang({ a: [1, 2] }),\n) {\n}\n"
    assert planer.naht_fehler(mehrzeilig) == ""
    assert planer.naht_fehler("function starte(a, b = 1, c) {\n}\n") == planer.NAHT_SATZ
    assert planer.naht_fehler("export function starteSpiel(a) {\n}\n") == "", "nur starte"


def test_der_testschreiber_beginnt_mitten_im_ablauf(tmp_path):
    satz = "- Nimmt die Funktion am DOM den Zustand, mit dem sie beginnt"
    assert satz in abnahmetest.REGELN_BRUECKE and satz in abnahmetest.AUFTRAG_TEST_JS
    assert "Den Weg vom Anfang dorthin klickt er nicht nach (Kit-BL-593)." in abnahmetest.REGELN_BRUECKE
    _toml(tmp_path, "js")
    _schreibe(tmp_path, "src/spiel.js", "x\n")
    regeln = abnahmetest.regeln_bruecke(tmp_path)
    assert 'im_dom("src/<name>.js", "starte", wurzel, anzeige, DOKUMENT, zustand' in regeln, "flach auch hier"


def test_die_wiederholung_nach_einer_leeren_antwort_nennt_die_naht():
    assert "gib ihn ihr, statt den Weg dahin zu spielen (Kit-BL-593)" in abnahmetest.LEER_SATZ
    assert abnahmetest.LEER_SATZ.endswith("Schreib jetzt den Test (Kit-BL-591)")


def test_das_briefing_sagt_es():
    briefing = KIT / "bootstrap" / "consultant.md"
    if not briefing.is_file():
        pytest.skip("Das Briefing liegt hier nicht (Installation des Projekts)")
    text = " ".join(briefing.read_text(encoding="utf-8").split())
    assert ("nimmt sie in der Schnittstelle den Zustand, mit dem sie beginnt, als letztes Argument, mit dem Anfang als "
            "Vorgabe") in text and "(Kit-BL-593)" in text


# --- (2) was der Testschreiber liest ----------------------------------------------------------------------------------

def _projekt_js(tmp_path):
    w = tmp_path / "w"
    w.mkdir()
    _toml(w, "js")
    _schreibe(w, "src/logik/gitter.js", "export function spielAnfang() {\n  return 0;\n}\n")
    _schreibe(w, "src/oberflaeche/ansicht.js", "export function zeigeStand(z, a) {\n  a.textContent = String(z);\n}\n")
    _schreibe(w, "src/oberflaeche/spiel.js", SPIEL)
    _schreibe(w, PLAN, PLANTEXT)
    return w


def test_die_module_der_stufe_zum_nachlesen(tmp_path):
    w = _projekt_js(tmp_path)
    auftrag = bauauftrag.lies(w, PLAN, 1)
    assert abnahmetest.gelesene_js(w, auftrag) == ["src/logik/gitter.js", "src/oberflaeche/ansicht.js"]
    stand_ = {"src/logik/gitter.js": "// wie nach Stufe 1\n"}  # wie die Stufen davor sie hinterlassen
    anfrage = abnahmetest.anfrage_test(w, auftrag, "tests/test_k1_stufe1.py", stand=stand_,
                                       lesen=abnahmetest.gelesene_js(w, auftrag, stand_))
    a = anfrage.index("--- src/logik/gitter.js (nur lesen) ---")
    b = anfrage.index("--- src/oberflaeche/ansicht.js (nur lesen) ---")
    c = anfrage.index("--- src/oberflaeche/spiel.js ---")
    assert a < b < c and "// wie nach Stufe 1" in anfrage[a:b]
    assert "export function zeigeStand" in anfrage[b:c]


def test_nur_module_des_projekts(tmp_path):
    w = _projekt_js(tmp_path)
    dazu = ('import { zeigeStand } from "./ansicht.js";\nimport { fehlt } from "./fehlt.js";\n'
            'import { weit } from "../../../weit.js";\nimport { selbst } from "./spiel.js";\n'
            'import {\n  mehr,\n} from "./ansicht.js";\n')
    _schreibe(w, PLAN, PLANTEXT.replace('import { zeigeStand } from "./ansicht.js";\n', dazu))
    auftrag = bauauftrag.lies(w, PLAN, 1)
    assert abnahmetest.gelesene_js(w, auftrag) == ["src/logik/gitter.js", "src/oberflaeche/ansicht.js"]
    assert abnahmetest.gelesene_js(w, auftrag, hoechstens=1) == ["src/logik/gitter.js"]
    assert abnahmetest.gelesene_js(w, auftrag, {"src/oberflaeche/fehlt.js": "x"})[-1] == "src/oberflaeche/fehlt.js"


def test_die_vorhandenen_tests_derselben_funktionen(tmp_path):
    _schreibe(tmp_path, "tests/test_a.py", 'rufe("src/x.js", "starte")\nim_dom("src/x.js", "starte")\n')
    _schreibe(tmp_path, "tests/test_b.py", "im_dom('src/x.js', 'starte')\n")
    _schreibe(tmp_path, "tests/test_c.py", 'rufe("src/x.js", "starteNicht")\n')
    _schreibe(tmp_path, "tests/test_gross.py", '"starte"\n' + "#" * 9000 + "\n")
    _schreibe(tmp_path, "tests/test_k1_stufe1.py", '"starte"\n')
    auftrag = SimpleNamespace(funktionen=["starte"], bestand=[],
                              abnahme=[SimpleNamespace(ziel="tests/test_k1_stufe1.py")])
    assert abnahmetest.vorhandene_tests_js(tmp_path, auftrag, hoechstens=9) == ["tests/test_a.py", "tests/test_b.py"]
    assert abnahmetest.vorhandene_tests_js(tmp_path, auftrag, hoechstens=9, groesse=99999)[-1] == "tests/test_gross.py"
    auftrag.bestand = ["tests/test_b.py"]
    assert abnahmetest.vorhandene_tests_js(tmp_path, auftrag, hoechstens=1) == ["tests/test_b.py"], "bestand zuerst"
    assert abnahmetest.vorhandene_tests_js(tmp_path, SimpleNamespace(funktionen=[], bestand=[], abnahme=[])) == []


def test_der_testschreiber_nimmt_zustaende_aus_vorhandenen_tests():
    satz = "- Steht unter DATEIEN ein vorhandener Test (nur lesen), hat das Programm seine Zustände schon geprüft."
    assert satz in abnahmetest.REGELN_BRUECKE and "(Kit-BL-599)" in abnahmetest.REGELN_BRUECKE
    assert "nimm ihn von dort (Kit-BL-599)" in abnahmetest.LEER_SATZ


def _schreiber(monkeypatch, tmp_path):
    anfragen = []

    def test_schreiben(url, modell, anfrage, **_):
        anfragen.append(anfrage)
        return {"text": None, "fehler": ["Antwort unbrauchbar"], "versuche": 1, "prompt_token": 0,
                "ausgabe_token": 0, "denk_token": 0, "einlesen_s": 0.0, "erzeugen_s": 0.0}
    monkeypatch.setattr(abnahmetest, "test_schreiben", test_schreiben)
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.delenv("WERKBANK_OPENROUTER", raising=False)
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path / "notizen"))
    return anfragen


def test_abnahme_lokal_gibt_dem_testschreiber_die_module(tmp_path, monkeypatch):
    w = _projekt_js(tmp_path)
    anfragen = _schreiber(monkeypatch, tmp_path)
    erg = abnahmetest.abnahme_lokal(w, PLAN, 1, modell=MODELL_TURBO)
    assert erg["code"] == 6 and len(anfragen) == 1
    assert "--- src/logik/gitter.js (nur lesen) ---" in anfragen[0]
    assert "--- src/oberflaeche/ansicht.js (nur lesen) ---" in anfragen[0]


def test_abnahme_lokal_gibt_ihm_die_vorhandenen_tests(tmp_path, monkeypatch):
    w = _projekt_js(tmp_path)
    _schreibe(w, "tests/test_k4_stufe2.py", 'im_dom("src/oberflaeche/spiel.js", "starte", wurzel)\n')
    anfragen = _schreiber(monkeypatch, tmp_path)
    abnahmetest.abnahme_lokal(w, PLAN, 1, modell=MODELL_TURBO)
    a, b = anfragen[0].index("--- tests/test_k4_stufe2.py (nur lesen) ---"), anfragen[0].index("=== TESTDATEI ===")
    assert a < b and anfragen[0].count("(nur lesen) ---") == 3


def test_zu_gross_mit_den_modulen_geht_sie_ohne(tmp_path, monkeypatch):
    w = _projekt_js(tmp_path)
    anfragen = _schreiber(monkeypatch, tmp_path)
    monkeypatch.setattr(bauauftrag, "passt", lambda text, modell=None: "(nur lesen) ---" not in text)
    abnahmetest.abnahme_lokal(w, PLAN, 1, modell=MODELL_TURBO)
    assert "(nur lesen) ---" not in anfragen[0] and "--- src/oberflaeche/spiel.js ---" in anfragen[0]


def test_ausser_in_javascript_bleibt_die_anfrage(tmp_path, monkeypatch):
    w = _projekt_js(tmp_path)
    _toml(w, "python")
    anfragen = _schreiber(monkeypatch, tmp_path)
    abnahmetest.abnahme_lokal(w, PLAN, 1, modell=MODELL_TURBO)
    assert "(nur lesen) ---" not in anfragen[0]


# --- (3) stand nach einem Strg+C -----------------------------------------------------------------------------------

def _zeit(t):
    return datetime.fromtimestamp(t).astimezone().isoformat(timespec="seconds")


def _lauf_mit_strg_c(notizen, ende, sekunden=3937.1):
    """Ein Lauf von plan, der nach sekunden mit Strg+C endete: vorher ein Halt mit Exit 6 und zwei leere Antworten,
    dazu eine Notiz vor dem Lauf und eine danach. Liefert den letzten Eintrag."""
    (notizen / "strom").mkdir(parents=True)
    eintraege = [
        {"zeit": _zeit(ende - 4000), "quelle": "plans/p.md#stufe-1", "art": "aushaertung", "ergebnis": "fehler",
         "exit": 6, "grund": "aus einem Lauf davor"},
        {"zeit": _zeit(ende - 3000), "quelle": "plans/p.md#stufe-1", "art": "aushaertung", "ergebnis": "ok", "exit": 0},
        {"zeit": _zeit(ende - 700), "quelle": "plans/p.md#stufe-3", "art": "aushaertung", "ergebnis": "fehler",
         "exit": 6, "grund": "Antwort unbrauchbar"},
        {"zeit": _zeit(ende), "quelle": "plans/p.md#stufe-3", "art": "aushaertung", "ergebnis": "fehler", "exit": 130,
         "grund": "abgebrochen (Strg+C)"},
        {"zeit": _zeit(ende), "quelle": "plans/p.md", "art": "plan", "ergebnis": "fehler", "exit": 130,
         "sekunden": sekunden, "grund": "Plan geschrieben: plans/p.md; Selbstprüfung Stufe 3: Testschreiber Code 130: "
                                        "abgebrochen (Strg+C)"},
    ]
    (notizen / "protokoll.jsonl").write_text("".join(json.dumps(e) + "\n" for e in eintraege), encoding="utf-8")
    for t, dauer in ((ende - 4100, 99.0), (ende - 3500, 162.4), (ende - 2400, 493.4), (ende + 600, 10.0)):
        name = time.strftime("%Y%m%d-%H%M%S", time.localtime(t)) + "-1.md"
        (notizen / "strom" / name).write_text(f"# Unbrauchbare Antwort: leere Antwort\n\n- Dauer: {dauer} s\n",
                                              encoding="utf-8")
    return eintraege[-1]


def test_nach_strg_c_sagt_stand_was_vorher_schiefging(tmp_path, monkeypatch):
    monkeypatch.delenv("WERKBANK_NOTIZEN", raising=False)
    e = _lauf_mit_strg_c(tmp_path / "notizen", time.time())
    satz = stand.vor_dem_abbruch(tmp_path, e)
    assert satz == ("Vor dem Strg+C ging im selben Lauf (66 min) schief: aushaertung stufe-3: Exit 6 (Antwort "
                    "unbrauchbar); 2× leere Antwort, zusammen 11 min. Sag dem Menschen das so; „kein Fehler“ stimmt "
                    "nicht (Kit-BL-595).")


def test_ohne_strg_c_oder_ohne_fehler_davor_kein_satz(tmp_path, monkeypatch):
    monkeypatch.delenv("WERKBANK_NOTIZEN", raising=False)
    e = _lauf_mit_strg_c(tmp_path / "notizen", time.time())
    assert stand.vor_dem_abbruch(tmp_path, dict(e, exit=6)) == ""
    assert stand.vor_dem_abbruch(tmp_path, {k: v for k, v in e.items() if k != "sekunden"}) == ""
    assert stand.vor_dem_abbruch(tmp_path, dict(e, zeit="gestern")) == ""
    assert stand.vor_dem_abbruch(tmp_path, None) == ""
    assert stand.vor_dem_abbruch(tmp_path, dict(e, sekunden=5.0)) == "", "ein kurzer Lauf ohne Fehler davor"


def test_stand_zeigt_den_satz(git_repo, capsys, monkeypatch):
    _projekt(git_repo)
    _commit(git_repo, "flach")
    _closed(git_repo)
    _auftrag_2(git_repo)
    notizen = git_repo.parent / "notizen-s82"
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(notizen))
    _lauf_mit_strg_c(notizen, time.time())
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    zeile = next(z for z in aus.split("\n") if z.startswith("Letzter Eintrag im Protokoll:"))
    danach = aus.split(zeile + "\n", 1)[1]
    assert danach.startswith("Vor dem Strg+C ging im selben Lauf (66 min) schief: aushaertung stufe-3: Exit 6")


# --- (4) das Ende des Denkens in der Notiz -------------------------------------------------------------------------

def test_die_notiz_traegt_das_ende_des_denkens():
    denken = "Zeile eins\n" + "x" * 2000 + "\n- Call schritt\n- Verify: vorbe"
    usage = {"completion_tokens_details": {"reasoning_tokens": 8723}}
    text = lmrest.strom_notiz("m", "leere Antwort", "stop", usage, ["data: a"], 1.0, True,
                              denken=denken).read_text(encoding="utf-8")
    assert "- Token: prompt -, ausgabe -, denken 8723\n" in text, "die Zahl der Denk-Token bleibt"
    assert lmrest.DENKEN_NOTIZ == 1500
    assert "## Ende des Denkens (die letzten 1500 Zeichen)\n\n    x" in text and "Zeile eins" not in text
    assert text.endswith("    - Call schritt\n    - Verify: vorbe\n")
    ohne = lmrest.strom_notiz("m", "g", "stop", {}, [], 0.0, True).read_text(encoding="utf-8")
    assert "Ende des Denkens" not in ohne


def test_eine_leere_antwort_legt_das_denken_in_die_notiz(tmp_path, monkeypatch):
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path))
    strom = [stueck({"reasoning_content": "Ich rechne "}), stueck({"reasoning_content": "die Stellung (3,1) nach"}),
             stueck({}, finish="stop"),
             stueck(usage={"prompt_tokens": 10, "completion_tokens": 5,
                           "completion_tokens_details": {"reasoning_tokens": 5}}),
             b"data: [DONE]\n\n"]
    with Attrappe("drehbuch", drehbuch=[strom]) as a, pytest.raises(lmrest.AntwortUnbrauchbar, match="leere Antwort"):
        lmrest.auftrag(a.url, "m", "Schreib den Test.", max_tokens=100)
    (notiz,) = (tmp_path / "strom").glob("*.md")
    assert notiz.read_text(encoding="utf-8").endswith("## Ende des Denkens (die letzten 34 Zeichen)\n\n"
                                                       "    Ich rechne die Stellung (3,1) nach\n")


# --- (5) ein import aus demselben Modul -------------------------------------------------------------------------------

ALT_SPIEL = ('// spiel.js: verbindet Regeln und Ansicht\nimport { spielAnfang, schritt } from "../logik/gitter.js";\n'
             'import { zeichne } from "./ansicht.js";\n\n'
             "export function starte(wurzel) {\n  return spielAnfang();\n}\n")
NEU_SPIEL = ('// spiel.js: verbindet Regeln und Ansicht\n'
             'import { spielAnfang, schritt, legalZuege } from "../logik/gitter.js";\n'
             'import { zeichne } from "./ansicht.js";\n'
             '\nexport function starte(wurzel, zustand = spielAnfang()) {\n  return legalZuege(zustand);\n}\n')


def test_ein_import_aus_demselben_modul_ersetzt_den_alten():
    neu = jsteile.einsetzen(ALT_SPIEL, NEU_SPIEL, False)
    assert neu.count("../logik/gitter.js") == 1 and neu.count("// spiel.js") == 1
    assert neu.startswith('// spiel.js: verbindet Regeln und Ansicht\nimport { spielAnfang, schritt, legalZuege } from '
                          '"../logik/gitter.js";\nimport { zeichne } from "./ansicht.js";\n'), "an seiner Stelle"
    assert "export function starte(wurzel, zustand = spielAnfang()) {" in neu


def test_nur_die_neuen_namen_kommen_dazu_und_andere_formen_wie_bisher():
    neu = jsteile.einsetzen(ALT_SPIEL, "import { legalZuege } from '../logik/gitter.js';\n", False)
    assert "import { spielAnfang, schritt, legalZuege } from '../logik/gitter.js';\n" in neu
    neu = jsteile.einsetzen(ALT_SPIEL, 'import { zeigeStand } from "./neu.js";\n', False)
    assert neu.count("import {") == 3, "ein anderes Modul kommt dazu wie bisher"
    neu = jsteile.einsetzen(ALT_SPIEL, 'import * as g from "../logik/gitter.js";\n', False)
    assert 'import * as g from "../logik/gitter.js";\n' in neu and "{ spielAnfang, schritt }" in neu


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js fehlt")
def test_das_modul_besteht_danach_node_check():
    assert jsteile.syntaxfehler(jsteile.einsetzen(ALT_SPIEL, NEU_SPIEL, False)) is None


# --- (6) die Grenze des Denkens -------------------------------------------------------------------------------------

def _strom(denken, antwort="OK"):
    return ([stueck({"reasoning_content": "x"}) for _ in range(denken)] + [stueck({"content": antwort})]
            + [stueck({}, finish="stop"), stueck(usage={"prompt_tokens": 10, "completion_tokens": denken + 1}),
               b"data: [DONE]\n\n"])


def test_ueber_der_grenze_bricht_die_antwort_ab(tmp_path, monkeypatch):
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path))
    with Attrappe("drehbuch", drehbuch=[_strom(5), _strom(5)]) as a:
        with lmrest.denkgrenze(3), pytest.raises(lmrest.AntwortUnbrauchbar) as fehler:
            lmrest.auftrag(a.url, "m", "Schreib den Test.", max_tokens=100)
        assert lmrest._GRENZE["denken"] is None, "nach dem Block wieder ohne Grenze"
        assert lmrest.auftrag(a.url, "m", "Schreib den Test.", max_tokens=100).text == "OK", "ohne Grenze wie bisher"
    assert str(fehler.value) == "Denken über 3 Token, abgebrochen"
    assert (fehler.value.ergebnis.denk_token, fehler.value.ergebnis.text) == (4, "")
    (notiz,) = (tmp_path / "strom").glob("*.md")
    assert notiz.read_text(encoding="utf-8").startswith("# Unbrauchbare Antwort: Denken über 3 Token, abgebrochen")


def test_der_testschreiber_denkt_mit_grenze_der_gegenleser_ohne(monkeypatch):
    gesehen = []
    antworten = [lmrest.AntwortUnbrauchbar("Denken über 14000 Token, abgebrochen", ergebnis=_erg("")), _erg(GUT),
                 _erg("OK")]

    def auftrag(url, modell, inhalt, max_tokens=None, denkstufe=None, **_):
        gesehen.append((inhalt, denkstufe, lmrest._GRENZE["denken"]))
        antwort = antworten[len(gesehen) - 1]
        if isinstance(antwort, BaseException):
            raise antwort
        return antwort
    monkeypatch.setattr(openrouter, "auftrag", auftrag)
    erg = abnahmetest.test_schreiben("http://x", MODELL_TURBO, "Schreib den Abnahmetest.\n",
                                     aufgabe="f() liefert 1.")
    assert (erg["text"], erg["versuche"]) == (GUT, 2)
    assert [g[2] for g in gesehen] == [abnahmetest.DENKGRENZE, abnahmetest.DENKGRENZE, None]
    assert abnahmetest.LEER_SATZ in gesehen[1][0] and gesehen[1][1] == "low"
    assert abnahmetest.DENKGRENZE == 14000
