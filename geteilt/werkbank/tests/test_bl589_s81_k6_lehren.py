"""Skizze H, Welle S81 (Kit-BL-589 bis Kit-BL-592): die Lehren aus Kaskade 6 im ersten Projekt in JavaScript.

DER ANLASS
    Der Owner am 2026-12-24 abends: „Es gab Probleme mit K6, bitte analysieren und handeln.“ Kaskade 6 kam in zehn
    Stunden nicht über den Plan hinaus; vier Läufe von plan hielten:
    - ordnen lief nie. Der Berater schrieb den Auftrag gleich nach der Handabnahme, ohne stand dazwischen, und ordnen
      wartete danach bis nach Kaskade 6 (Kit-BL-589).
    - Der Testschreiber nahm aus den Regeln der Brücke src/logik/gitter.js; das Modul lag noch unter src/gitter.js, und
      der Gegenleser verwarf den Test (Kit-BL-590).
    - Sieben leere Antworten: Das Modell rechnete Stellungen auf dem großen Brett im Kopf nach, 14 000 bis 22 000 Token
      lang, auch mit Denkstufe low, und hörte mitten im Denken auf (Kit-BL-591).
    - stand zeigte vom Grund des Halts 80 Zeichen („Plan geschrieben: …; Abnahmetest St“); der Berater hielt den Halt
      für einen zufälligen Formfehler und riet, denselben Lauf noch einmal zu fahren (Kit-BL-592).

WAS HIER GEPRUEFT WIRD
    (1) ordnen ordnet, wenn der Auftrag der nächsten Kaskade liegt und ihr Plan noch nicht, und passt dessen Pfade an;
        mit offener Handabnahme der vorigen wartet es weiter (mit einem Plan: test_bl587_s79_ordner_in_src).
    (2) stand nennt ordnen dann vor dem Plan.
    (3) Die Regeln der Brücke tragen die Pfade des Projekts: flach die Beispiele src/<name>.js, in Ordnern die Ordner,
        dazu die Liste; ohne Dateien bleibt alles beim Alten.
    (4) Die Regel gegen das Kopfrechnen; nach einer leeren Antwort sagt die Wiederholung, warum sie leer blieb.
    (5) stand zeigt den Grund eines Halts ganz.
"""
from test_bau import _commit, _git, _schreibe
from test_bl28_schreiben import GUT
from test_bl395_s75a_stack_und_bau_in_js import _toml
from test_bl487_s43_handabnahme import _kaskade
from test_bl587_s79_ordner_in_src import NODE, _closed, _projekt

import abnahmetest
import lmrest
import openrouter
import ordnen
import stand
from modellwahl import MODELL_TURBO

AUFTRAG_2 = ("# Auftrag — team-kaskade-2-mehr\n\nPlan: Kaskade 2 — Mehr\nTyp: Produktvermögen\n"
             "Auftrag: Der Stand zählt weiter.\nVorbild: Kaskade 1 legt den Stand an.\n---\n\n"
             "## Lage\n\n- `anfang` in `src/regeln.js` (Kaskade 1), dazu die Daten in src/regeln.json.\n\n"
             "## Entscheide\n\n- Der Stil `src/style.css` bleibt.\n\n"
             "## Schnittstelle\n\n- Die Abnahmetests rufen `rufe(\"src/regeln.js\", ...)`.\n")


def _auftrag_2(repo):
    _schreibe(repo, "plans/team-kaskade-2-mehr/auftrag.md", AUFTRAG_2)
    _commit(repo, "docs(plan): Auftrag Kaskade 2 angelegt")


# --- (1) ordnen vor dem Plan der nächsten Kaskade ----------------------------------------------------------------------

@NODE
def test_ordnen_vor_dem_plan_der_naechsten_kaskade(git_repo, capsys):
    _projekt(git_repo)
    _commit(git_repo, "flach")
    _closed(git_repo)
    _auftrag_2(git_repo)
    assert ordnen.zwischen(git_repo) == ""
    assert ordnen.main([], git_repo) == 0, capsys.readouterr()
    assert "plans/team-kaskade-2-mehr/auftrag.md" in capsys.readouterr().out
    text = (git_repo / "plans/team-kaskade-2-mehr/auftrag.md").read_text(encoding="utf-8")
    assert "`src/logik/regeln.js`" in text and 'rufe("src/logik/regeln.js", ...)' in text
    assert "src/regeln.json" in text, "ein anderer Pfad mit demselben Anfang bleibt"
    assert "`src/stil/style.css`" in text
    assert _git(git_repo, "status", "--porcelain").strip() == ""
    geaendert = _git(git_repo, "show", "--name-only", "--format=", "HEAD").split()
    assert "plans/team-kaskade-2-mehr/auftrag.md" in geaendert and "src/logik/regeln.js" in geaendert


def test_mit_offener_handabnahme_der_vorigen_wartet_es(git_repo, capsys):
    _projekt(git_repo)
    _commit(git_repo, "flach")
    _kaskade(git_repo, 1)
    _auftrag_2(git_repo)
    assert ordnen.main([], git_repo) == 3
    assert "die Handabnahme nach Kaskade 1 ist offen" in capsys.readouterr().err
    assert (git_repo / "src" / "regeln.js").is_file()


def test_der_auftrag_der_ersten_kaskade_wartet_nicht(git_repo):
    _projekt(git_repo)
    _commit(git_repo, "flach")
    _schreibe(git_repo, "plans/team-kaskade-1-anfang/auftrag.md", "# Auftrag\n\n- `src/regeln.js`\n")
    _commit(git_repo, "Auftrag 1")
    assert ordnen.zwischen(git_repo) == ""
    assert ordnen.offener_auftrag(git_repo) == "plans/team-kaskade-1-anfang/auftrag.md"


def test_im_auftrag_nur_ganze_pfade():
    zug = [("src/gitter.js", "src/logik/gitter.js")]
    text = ("`src/gitter.js`, src/gitter.json, src/logik/gitter.js, tests/src/gitter.js, src/gitter.js.\n"
            'rufe("src/gitter.js", ...)')
    assert ordnen.im_auftrag(text, zug) == ("`src/logik/gitter.js`, src/gitter.json, src/logik/gitter.js, "
                                            "tests/src/gitter.js, src/logik/gitter.js.\n"
                                            'rufe("src/logik/gitter.js", ...)')


def test_mit_plan_gibt_es_keinen_offenen_auftrag(git_repo):
    _projekt(git_repo)
    _commit(git_repo, "flach")
    _closed(git_repo)
    _auftrag_2(git_repo)
    _schreibe(git_repo, "plans/team-kaskade-2-mehr.md", "# Kaskade 2\n")
    assert ordnen.offener_auftrag(git_repo) == ""
    assert "Kaskade 2 läuft noch" in ordnen.zwischen(git_repo)


# --- (2) stand -----------------------------------------------------------------------------------------------------------

def test_stand_nennt_ordnen_vor_dem_plan(git_repo, capsys):
    _projekt(git_repo)
    _commit(git_repo, "flach")
    _closed(git_repo)
    _auftrag_2(git_repo)
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert "werkbank.py ordnen sortiert sie in Ordner nach Aufgabe.\n" in aus
    assert ("Nächster Schritt laut Briefing: Vorher die Ordner (Kit-BL-587): Erst committen, was offen ist (auch "
            "einen neuen Auftrag); dann fährst du werkbank.py ordnen selbst") in aus
    assert "einen Auftrag ohne Plan an" in aus and "Danach: Schritt 2" in aus


# --- (3) die Pfade des Projekts in den Regeln der Brücke ----------------------------------------------------------------

def test_flach_zeigen_die_beispiele_src_name(tmp_path):
    _toml(tmp_path, "js")
    for pfad in ("src/gitter.js", "src/index.html", "src/style.css"):
        _schreibe(tmp_path, pfad, "x\n")
    regeln = abnahmetest.regeln_bruecke(tmp_path)
    assert abnahmetest._SATZ_ORDNER in abnahmetest.REGELN_BRUECKE, "sonst greift das Ersetzen nicht"
    assert abnahmetest._SATZ_FLACH in regeln and abnahmetest._SATZ_ORDNER not in regeln
    assert 'rufe("src/<name>.js"' in regeln and "src/logik/" not in regeln and "src/oberflaeche/" not in regeln
    assert 'WURZEL / "src" / "<name>.css"' in regeln
    assert "liegen heute hier: src/gitter.js, src/index.html, src/style.css. Ein Test nimmt genau" in regeln
    vorlage = abnahmetest.vorlage_fuer(tmp_path)
    assert regeln in vorlage and "in einem JavaScript-Projekt" in vorlage


def test_in_ordnern_bleiben_die_ordner(tmp_path):
    _toml(tmp_path, "js")
    for pfad in ("src/logik/gitter.js", "src/oberflaeche/ansicht.js", "src/main.js", "src/node_modules/x/y.js"):
        _schreibe(tmp_path, pfad, "x\n")
    regeln = abnahmetest.regeln_bruecke(tmp_path)
    assert regeln.startswith(abnahmetest.REGELN_BRUECKE)
    assert "liegen heute hier: src/logik/gitter.js, src/main.js, src/oberflaeche/ansicht.js." in regeln


def test_ohne_dateien_bleibt_alles(tmp_path):
    _toml(tmp_path, "js")
    assert abnahmetest.regeln_bruecke(tmp_path) is abnahmetest.REGELN_BRUECKE
    assert abnahmetest.regeln_bruecke() is abnahmetest.REGELN_BRUECKE
    assert abnahmetest.vorlage_fuer(tmp_path) is abnahmetest.AUFTRAG_TEST_JS


# --- (4) kein Kopfrechnen ------------------------------------------------------------------------------------------------

def test_die_regel_gegen_das_kopfrechnen():
    satz = "- Rechne keine Stellung und keinen Ablauf im Kopf durch."
    assert satz in abnahmetest.REGELN_BRUECKE and satz in abnahmetest.AUFTRAG_TEST_JS
    assert "die Vorbedingung mit der Funktion des Programms prüfen" in abnahmetest.REGELN_BRUECKE
    assert "(Kit-BL-591)" in abnahmetest.REGELN_BRUECKE


def _erg(text):
    return lmrest.Ergebnis(text=text, prompt_token=100, ausgabe_token=20, denk_token=10, einlesen_s=0.1,
                           erzeugen_s=0.2, stopgrund="stop")


def _modell(monkeypatch, antworten):
    aufrufe = []

    def auftrag(url, modell, inhalt, max_tokens=None, denkstufe=None, **_):
        aufrufe.append((inhalt, denkstufe))
        antwort = antworten[len(aufrufe) - 1]
        if isinstance(antwort, BaseException):
            raise antwort
        return antwort
    monkeypatch.setattr(openrouter, "auftrag", auftrag)
    return aufrufe


def test_nach_einer_leeren_antwort_sagt_die_wiederholung_warum(monkeypatch):
    aufrufe = _modell(monkeypatch, [lmrest.AntwortUnbrauchbar("leere Antwort", ergebnis=_erg("")), _erg(GUT)])
    erg = abnahmetest.test_schreiben("http://x", MODELL_TURBO, "Schreib den Abnahmetest.\n")
    assert (erg["text"], erg["fehler"], erg["versuche"]) == (GUT, [], 2)
    assert len(aufrufe) == 2 and aufrufe[1][1] == "low"
    assert abnahmetest.LEER_SATZ in aufrufe[1][0] and "Rechne keine Stellung" in aufrufe[1][0]


def test_ein_anderer_grund_bleibt_beim_alten(monkeypatch):
    aufrufe = _modell(monkeypatch, [lmrest.AntwortUnbrauchbar("Antwort abgeschnitten", ergebnis=_erg("x")),
                                    _erg(GUT)])
    abnahmetest.test_schreiben("http://x", MODELL_TURBO, "Schreib den Abnahmetest.\n")
    assert abnahmetest.LEER_SATZ not in aufrufe[1][0] and "Antwort unbrauchbar" in aufrufe[1][0]


# --- (5) der Grund eines Halts ganz --------------------------------------------------------------------------------------

def test_der_grund_eines_halts_steht_ganz():
    grund = ("Plan geschrieben: plans/team-kaskade-6-zug.md; Abnahmetest Stufe 3 nicht geschrieben (Code 6): "
             "test_klick: \"aus `./gitter.js`\" Der Test ruft `schritt` über den Pfad `src/logik/gitter.js` auf, die "
             "Aufgabe legt jedoch den relativen Import `./gitter.js` aus `src/spiel.js` fest, also `src/gitter.js`.")
    kurz = stand.grund_kurz({"ergebnis": "fehler", "grund": grund})
    assert kurz.startswith("Abnahmetest Stufe 3 nicht geschrieben (Code 6)") and kurz.endswith("`src/gitter.js`.")
    assert stand.grund_kurz({"ergebnis": "fehler", "grund": "x" * 900}) == "x" * 400
    assert stand.grund_kurz({"ergebnis": "ok", "grund": grund}) == grund[:80]
    assert stand.grund_kurz({"ergebnis": "fehler"}) == ""
