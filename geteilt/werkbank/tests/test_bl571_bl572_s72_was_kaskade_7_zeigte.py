"""Skizze H, Welle S72 (Kit-BL-571, Kit-BL-572): Was Kaskade 7 in `Feld L` zeigte.

DER ANLASS (2026-12-22)
    Der Owner während Kaskade 7: „Lauf läuft, Notiz, der Plan scheiterte mal wieder, dann werde ich ein weiteres mal
    gefragt ob ich den Lauf starten möchte, das reicht wenn ich einmal A wähle für JA.“
    (1) BL-571: Um 19:54 gab er A („die Kaskade weiter bis zum Ende“). plan hielt um 20:02 und um 20:15 an; beide Male
        legte der Berater ihm Ursache und Vorschlag vor, weil das Kit denselben Befehl nach einem Halt erst nach einer
        neuen Antwort fuhr (Kit-BL-479), und er antwortete zweimal A. Jetzt gilt A nach einem Halt weiter: Der Berater
        richtet, was er belegen kann, sagt es in einem Satz und fährt denselben Befehl ohne neue Frage, bis derselbe
        Befehl dreimal hintereinander anhielt.
    (2) BL-572: Beide Halte waren der Wortlaut-Abgleich. Der Auftrag zitierte „Rang {i}. {name}: {punkte} Punkte“ und
        drei weitere Zeilen mit Platzhaltern in {…}; der Code schrieb f"Rang {i}. {zeile[0]}: {zeile[1]} Punkte". Den
        Platzhalter kannte plan nur als <…> (Welle S69), und nur im unberührten Code. Jetzt steht {…} wie <…> für einen
        Wert, auch in den Vorlagen. Der dritte Lauf ging nur durch, weil das Modell die Zeilen in einen Docstring
        schrieb.
"""
import sys
from pathlib import Path

import pytest
from test_bl479_s40_exit_und_halt import _Halter, _lage, _mensch

import aushaertung
import consultant
import planer
import selbstpruefung
import stand

NUR_LINUX = pytest.mark.skipif(sys.platform == "win32", reason="fahren gibt es nur unter Linux (Kit-BL-387)")
KIT = Path(consultant.__file__).resolve().parents[2]


# --- (1) BL-571: Ein A reicht -----------------------------------------------------------------------------------------

def _fahrer(git_repo, monkeypatch, zeile):
    fahrer = consultant.Fahrer(git_repo)
    monkeypatch.setattr(fahrer, "lage", lambda: _lage(zeile))
    return fahrer


@NUR_LINUX
def test_mit_a_faehrt_derselbe_befehl_nach_einem_halt_weiter(git_repo, monkeypatch):
    zeile = "exit 6" + aushaertung.ENDE["bash"]
    fahrer = _fahrer(git_repo, monkeypatch, zeile)
    fahrer.eingabe_merken(_mensch("A"))
    for halte in (1, 2, 3):
        ok, text = fahrer.annehmen()
        assert ok and "Freigabe A, bis Kaskade 7 durch ist" in text, (halte, text)
        assert fahrer.ein_lauf(_Halter(), fahrer.naechster()) == 6
        assert fahrer.letzter["halte"] == halte
        hinweis = fahrer.hinweise_abholen()[-1]
        if halte <= consultant.WIEDER_NACH_HALT:
            assert "Die Freigabe A gilt weiter, bis Kaskade 7 durch ist (Kit-BL-571)" in hinweis, hinweis
            assert "fährst denselben Befehl ohne neue Frage mit werkbank.py fahren" in hinweis, hinweis
        else:
            assert "Derselbe Befehl hielt jetzt 3-mal hintereinander an." in hinweis, hinweis
            assert "gilt weiter" not in hinweis, hinweis
    ok, text = fahrer.annehmen()
    assert not ok and text.startswith("Derselbe Befehl hielt eben an (Exit 6), zum 3. Mal hintereinander."), text
    assert "Kit-BL-571" in text, text
    fahrer.eingabe_merken(_mensch("A", "A"))  # seine neue Antwort
    assert fahrer.annehmen()[0] is True, "nach seiner neuen Antwort zählt es von vorn"
    assert fahrer.ein_lauf(_Halter(), fahrer.naechster()) == 6 and fahrer.letzter["halte"] == 1
    assert fahrer.annehmen()[0] is True


@NUR_LINUX
def test_ein_lauf_ohne_halt_zaehlt_von_vorn(git_repo, monkeypatch, tmp_path):
    code = tmp_path / "code"
    zeile = f"exit $(cat {code})" + aushaertung.ENDE["bash"]
    fahrer = _fahrer(git_repo, monkeypatch, zeile)
    fahrer.eingabe_merken(_mensch("A"))
    for wert, halte in (("6", 1), ("6", 2), ("0", 0), ("6", 1)):
        code.write_text(wert, encoding="utf-8")
        assert fahrer.annehmen()[0] is True, (wert, halte)
        fahrer.ein_lauf(_Halter(), fahrer.naechster())
        assert fahrer.letzter["halte"] == halte, (wert, fahrer.letzter)


@NUR_LINUX
def test_ein_anderer_befehl_zaehlt_von_vorn(git_repo, monkeypatch):
    zeile, andere = "exit 6" + aushaertung.ENDE["bash"], "exit 1" + aushaertung.ENDE["bash"]
    fahrer = _fahrer(git_repo, monkeypatch, zeile)
    fahrer.eingabe_merken(_mensch("A"))
    for z, halte in ((zeile, 1), (zeile, 2), (andere, 1), (zeile, 1)):
        monkeypatch.setattr(fahrer, "lage", lambda z=z: _lage(z))
        assert fahrer.annehmen()[0] is True
        fahrer.ein_lauf(_Halter(), fahrer.naechster())
        assert fahrer.letzter["halte"] == halte


@NUR_LINUX
def test_mit_b_wie_bisher(git_repo, monkeypatch):
    zeile = "exit 6" + aushaertung.ENDE["bash"]
    fahrer = _fahrer(git_repo, monkeypatch, zeile)
    fahrer.eingabe_merken(_mensch("B"))
    assert fahrer.annehmen()[0] is True
    assert fahrer.ein_lauf(_Halter(), fahrer.naechster()) == 6
    hinweis = fahrer.hinweise_abholen()[-1]
    assert ("Das ist ein Halt, kein normaler Gang: Leg dem Menschen Ursache und Vorschlag vor; denselben Befehl fährt "
            "das Kit erst nach seiner neuen Antwort (Kit-BL-479).") in hinweis and "gilt weiter" not in hinweis
    ok, text = fahrer.annehmen()
    assert not ok and text.startswith("Die Freigabe B galt für einen Lauf, und der lief schon."), text


@NUR_LINUX
def test_der_frank_fix_wie_bisher(git_repo, monkeypatch):
    zeile = "exit 6  # python3 team/werkbank/werkbank.py frankfix" + aushaertung.ENDE["bash"]
    fahrer = _fahrer(git_repo, monkeypatch, zeile)
    # seit Welle S91 (Kit-BL-637) mit seiner eigenen Frage: Die der Kaskade gibt ihn nicht frei
    fahrer.eingabe_merken([{"role": "assistant", "content": stand.FRAGE_BLOCK_FRANKFIX}, _mensch("A")[-1]])
    assert fahrer.annehmen()[0] is True
    assert fahrer.ein_lauf(_Halter(), fahrer.naechster()) == 6
    ok, text = fahrer.annehmen()
    assert not ok and text.startswith("Derselbe Befehl hielt eben an (Exit 6). Leg dem Menschen"), text


def test_hinweis_und_erinnerung_nach_einem_halt():
    auftrag = {"zeile": "x", "freigabe": "A", "kaskade": 7, "eingabe": (3, "A"), "art": "plan"}
    for a in (auftrag, dict(auftrag, halte=1), dict(auftrag, halte=2)):  # ohne halte: wie der erste
        text = consultant.Fahrer.hinweis(a, "bash p.sh", 6, 470, False, [], _lage("plan …"))
        assert ("Das ist ein Halt, kein normaler Gang. Die Freigabe A gilt weiter, bis Kaskade 7 durch ist "
                "(Kit-BL-571): Such die Ursache in der Meldung im Terminal, im Protokoll und, hielt plan an, im "
                "Entwurf unter notizen/plan/.") in text, text
        assert "Hält derselbe Befehl 3-mal hintereinander an, fährt ihn das Kit erst nach seiner neuen Antwort." in text
        erinnerung = consultant.Fahrer.erinnern(a, "bash p.sh", 6, False, "20:15")
        assert ("Das war ein Halt; die Freigabe A des Menschen gilt weiter, bis Kaskade 7 durch ist (Kit-BL-571): "
                "Richte, was du belegen kannst, sag ihm in einem Satz, was hielt, und fahr denselben Befehl ohne neue "
                "Frage mit werkbank.py fahren") in erinnerung, erinnerung
    dritter = dict(auftrag, halte=3)
    text = consultant.Fahrer.hinweis(dritter, "bash p.sh", 6, 470, False, [], _lage("plan …"))
    assert ("Leg dem Menschen Ursache und Vorschlag vor, auch mit Freigabe A: Derselbe Befehl hielt jetzt 3-mal "
            "hintereinander an. Noch einmal fährt ihn das Kit erst nach seiner neuen Antwort (Kit-BL-479, "
            "Kit-BL-571).") in text and "gilt weiter" not in text, text
    erinnerung = consultant.Fahrer.erinnern(dritter, "bash p.sh", 6, False, "20:30")
    assert "Das war ein Halt: Leg dem Menschen Ursache und Vorschlag vor" in erinnerung
    assert "gilt weiter" not in erinnerung
    strg_c = consultant.Fahrer.hinweis(dict(auftrag, halte=1), "bash p.sh", 130, 9, True, [], _lage("plan …"))
    assert "Damit ist die Freigabe zu Ende" in strg_c and "gilt weiter" not in strg_c, "Strg+C wie bisher"


def test_die_grenze_bleibt_bei_drei_laeufen():
    assert consultant.WIEDER_NACH_HALT == 2, "am 2026-12-15 lief plan an einem Tag fünfmal (Kit-BL-479)"


# --- (2) BL-572: Platzhalter in {…} -----------------------------------------------------------------------------------

LIGA = '''"""liga: die Liga."""
import sys


def _cmd_spieltag(db_path, rng=None):
    spieltag_nr, gesamt_runden, spiele, tabelle = 1, 34, [("A", "B", 1, 0)], [("A", 3), ("B", 0)]
    print(f"Spieltag {spieltag_nr} von {gesamt_runden}")
    for heim, gast, heim_tore, gast_tore in spiele:
        print(f"{heim} - {gast}: {heim_tore}:{gast_tore}")
    print(f"Mannschaften: {len(tabelle)}")
    for i, zeile in enumerate(tabelle, 1):
        print(f"Rang {i}. {zeile[0]}: {zeile[1]} Punkte")
    return 0


def _cmd_reset(db_path):
    print("Simulation zurückgesetzt.")
    print("Nutzung: liga.py <befehl>", file=sys.stderr)
    return 0


def main(argv=None):
    return 0
'''
# Der Auftrag von Kaskade 7, wie er um 19:54 committet war, gekürzt auf die Zeilen der Schnittstelle mit Texten
RUMPF = ("## Lage\n\n- spieltag gibt es.\n\n## Schnittstelle\n\n"
         "- Bei Erfolg meldet saison auf stdout je Spieltag die Zeile f\\\"Spieltag {n} von {gesamt}\\\"; nach dem "
         "letzten Spieltag meldet sie die Zeile „Endtabelle:“.\n"
         "- Die vorhandenen Texte „Spieltag {n} von {gesamt}“, „{heim} - {gast}: {heimtore}:{gasttore}“, "
         "„Mannschaften: {n}“, „Rang {i}. {name}: {punkte} Punkte“ und „Simulation zurückgesetzt.“ bleiben, wie sie "
         "sind; neu ist allein die Zeile „Endtabelle:“.\n")
SCHNITT = [{"nr": 1, "datei": ["src/liga.py"], "neu": False, "funktionen": ["_simuliere_saison"]},
           {"nr": 2, "datei": ["src/liga.py"], "neu": False, "funktionen": ["_cmd_saison"]}]
# Die Vorlage von Stufe 2 aus dem ersten Lauf, gekürzt: richtig, mit anderen Namen als im Auftrag
SAISON = '''def _cmd_saison(db_path, rng=None):
    for spieltag_nr, gesamt, spiele, tabelle in _simuliere_saison(db_path, rng):
        print(f"Spieltag {spieltag_nr} von {gesamt}")
        for heim, gast, ht, gt in spiele:
            print(f"{heim} - {gast}: {ht}:{gt}")
    print("Endtabelle:")
    print(f"Mannschaften: {len(tabelle)}")
    for i, zeile in enumerate(tabelle, 1):
        print(f"Rang {i}. {zeile[0]}: {zeile[1]} Punkte")
    return 0
'''


def _projekt(tmp_path):
    w = tmp_path / "w"
    (w / "src").mkdir(parents=True)
    (w / "src" / "liga.py").write_text(LIGA, encoding="utf-8")
    return w


def test_ein_platzhalter_in_geschweiften_klammern():
    assert selbstpruefung.mit_platz("Rang {i}. {name}: {punkte} Punkte") == "Rang <>. <>: <> Punkte"
    assert selbstpruefung.mit_platz("Rang <i>. <name>:  <p> Punkte") == "Rang <>. <>: <> Punkte", "wie in S69"
    assert selbstpruefung.mit_platz("{heim} - {gast}: {heimtore}:{gasttore}") == "<> - <>: <>:<>"
    assert selbstpruefung.mit_platz("Wert {zeile[0]} und {x:.2f}") == "Wert <> und <>"
    for kein in ('Antwort {"ok": true}', "Menge { a }", "Zitat {„x“}"):
        assert selbstpruefung.mit_platz(kein) == kein, "JSON, Leerraum oder Anführungszeichen: kein Platzhalter"


def test_die_vorlage_mit_anderen_namen_hat_den_text():
    stuecke = [("zitat", "Spieltag {n} von {gesamt}"), ("zitat", "{heim} - {gast}: {heimtore}:{gasttore}"),
               ("zitat", "Mannschaften: {n}"), ("zitat", "Rang {i}. {name}: {punkte} Punkte"),
               ("zitat", "Rang <i>. <name>: <punkte> Punkte"), ("zitat", "Endtabelle:")]
    stufe_1 = "def _simuliere_saison(db_path, rng=None):\n    return []\n"
    assert selbstpruefung.fehlende(stuecke, [stufe_1, SAISON]) == []


def test_der_text_um_den_platzhalter_zaehlt_weiter():
    stuecke = [("zitat", "Platz {i}. {name}: {punkte} Punkte"), ("zitat", "Rang {i} {name}"),
               ("zitat", "Spieltag {n} aus {gesamt}"), ("zeile", "Rang {i}. {name}")]
    assert [s for _, s, _ in selbstpruefung.fehlende(stuecke, [SAISON])] == [s for _, s in stuecke], (
        "ein anderes Wort, ein fehlender Punkt, eine Zeile aus einem Zaun: Der Platzhalter deckt nur den Wert")


def test_der_unberuehrte_code_mit_geschweiften_platzhaltern(tmp_path):
    w = _projekt(tmp_path)
    stuecke = selbstpruefung.wortlaut(RUMPF)
    assert [t for _, t in stuecke] == ["Endtabelle:", "Spieltag {n} von {gesamt}",
                                       "{heim} - {gast}: {heimtore}:{gasttore}", "Mannschaften: {n}",
                                       "Rang {i}. {name}: {punkte} Punkte", "Simulation zurückgesetzt."]
    assert planer.offene_stuecke(stuecke, w, SCHNITT) == [("zitat", "Endtabelle:")]
    ersetzt = SCHNITT + [{"nr": 3, "datei": ["src/liga.py"], "neu": False, "funktionen": ["_cmd_spieltag"]}]
    assert len(planer.offene_stuecke(stuecke, w, ersetzt)) == 5, "ersetzt eine Stufe die Funktion, wie bisher"


def test_ein_text_mit_spitzen_klammern_auch_woertlich(tmp_path):
    w = _projekt(tmp_path)
    stuecke = [("zitat", "Nutzung: liga.py <befehl>")]
    assert planer.offene_stuecke(stuecke, w, SCHNITT) == [], "ein Text mit <…> steht auch wörtlich im Code"


def test_der_wortlaut_abgleich_von_kaskade_7_haelt_nicht_mehr(tmp_path):
    w = _projekt(tmp_path)
    a = {"rumpf": RUMPF, "plan": "plans/team-kaskade-7-saison.md"}
    texte = ["```python\ndef _simuliere_saison(db_path, rng=None):\n    return []\n```\n",
             f"```python\n{SAISON}```\n"]
    rest = {1: 0, 2: 0}  # ohne Runde: Was fehlt, bleibt; kein Modell
    assert planer.wortlaut_runden("http://127.0.0.1:9", a, w, tmp_path / "n", SCHNITT, texte, rest) == []
    ohne = [texte[0], texte[1].replace('    print("Endtabelle:")\n', "")]
    assert planer.wortlaut_runden("http://127.0.0.1:9", a, w, tmp_path / "n", SCHNITT, ohne, rest) == [
        "Stufe 2: „Endtabelle:“"], "was neu ist, verlangt der Abgleich weiter"


def test_eine_zeile_im_zaun_mit_geschweiften_platzhaltern():
    rumpf = "## Schnittstelle\n\n```text\nRang {i}. {name}: {punkte} Punkte\nAntwort {\"ok\": true}\n```\n"
    assert selbstpruefung.wortlaut(rumpf) == [("zeile", "Rang"), ("zeile", "Punkte"),
                                              ("zeile", "Antwort {\"ok\": true}")]


def test_der_fehler_sagt_was_ein_platzhalter_ist():
    text = planer.wortlaut_fehler("Rang {i}. {name}: {punkte} Punkte", "def f():\n    return 'Rang'\n")
    assert text.endswith("nicht aus Teilen zusammengesetzt. Jeder Platzhalter darin, {…} oder <…>, steht für einen "
                         "Wert, etwa in einer f-Zeichenkette; der Text drumherum steht Zeichen für Zeichen da."), text
    ohne = planer.wortlaut_fehler("Liga bereit.", "def f():\n    return 'Liga'\n")
    assert ohne.endswith("nicht aus Teilen zusammengesetzt."), ohne


def test_planer_nimmt_die_muster_aus_der_selbstpruefung():
    assert planer._PLATZ is selbstpruefung.PLATZHALTER
    assert planer._muster(LIGA) == selbstpruefung.muster(LIGA)
    assert "Rang <>. <>: <> Punkte" in planer._muster(LIGA)


# --- Briefing und Howto ---------------------------------------------------------------------------------------------

def test_briefing_und_howto_sagen_es():
    briefing, howto = KIT / "bootstrap" / "consultant.md", KIT / "doku" / "howto-lokal-mit-cline.md"
    if not briefing.is_file() or not howto.is_file():
        pytest.skip("Briefing und Howto liegen hier nicht (Installation des Projekts)")
    text = " ".join(briefing.read_text(encoding="utf-8").split())
    assert ("Mit Freigabe A richtest du, was du belegen kannst und richten darfst, sagst dem Menschen in einem Satz, "
            "was hielt und was du getan hast, und fährst denselben Befehl ohne neue Frage wieder: Sein A gilt weiter "
            "(Kit-BL-571).") in text
    assert ("Steht ein Wert in einem Text, schreibst du ihn als Platzhalter, etwa „Rang {i}. {name}: {punkte} "
            "Punkte“ oder „Rang <i>. <name>: <punkte> Punkte“") in text and "(Kit-BL-572)" in text
    how = " ".join(howto.read_text(encoding="utf-8").split())
    assert "Hält derselbe Befehl dreimal hintereinander an, oder braucht der Berater eine Entscheidung von dir" in how
    assert "Der Code `print(f\"Rang {i}. {zeile[0]}: {zeile[1]} Punkte\")` passt also." in how
    assert "„Wortlaut nach 2 Runden nicht in den Vorlagen“" in how
