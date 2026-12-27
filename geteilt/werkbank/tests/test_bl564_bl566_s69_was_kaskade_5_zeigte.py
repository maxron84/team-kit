"""Skizze H, Welle S69 (Kit-BL-565, Kit-BL-566, Kit-BL-564 Teil 2): Was Kaskade 5 in `Feld L` zeigte.

DER ANLASS (2026-12-22)
    Der Owner nach Kaskade 5: „Kaskade 5 ist durch, hat getan was gefragt war, es gibt für mich nur 2 Unstimmigkeiten
    1. Die Planung hat wieder einmal viel länger gedauert und wurde einmal oder zweimal glaube ich wiederholt 2. Die
    ganze Kaskade hätte m.M.n. auch in einem Frankfix erledigt werden können, korrigiere mich in beiden Punkten falls
    ich falsch liege, und Analyse und Aktion bitte, ungefragt bis zum update.“
    (1) BL-565: plan lief dreimal; zweimal hielt es nach dem Wortlaut-Abgleich, weil der Auftrag Texte in „…“ zitierte,
        die bleiben, wie sie sind („Bezug erfolgreich.“, „Rang <i>. <name>: <p> Punkte“): Sie stehen in Funktionen,
        die keine Stufe ändert. Jetzt zählt ein Text, der im unberührten Code steht, als da.
    (2) BL-566 und BL-564 Teil 2: Harry nahm für HM-11 eine Form an, die der Dienst nie schickt („standingGroups“,
        „mode“); sein Test war damit rot, und Frank baute eine Weiche für die erfundene Form. Jetzt schreibt der
        Testschreiber einen Test neu, dessen Attrappe Felder nennt, die die echte Antwort im Auftrag nicht hat, und
        Harry und Marv bekommen die echte Antwort in ihre Anfrage.
"""
import json
from pathlib import Path

import pytest

import abnahmetest
import dienstfelder
import planer
import sweep
from test_bl25_testschreiber_pruefen import ANFRAGE, _schreiben

WERKBANK = Path(__file__).resolve().parents[1]
LIGA = '''"""liga: die Liga."""
import json
import urllib.request


def _fetch_bundesliga(key):
    """Holt die Antworten."""
    with urllib.request.urlopen("https://api.example.org/v4/standings", timeout=10) as a:
        return {"teams": [], "stand": json.loads(a.read())}


def _write_bundesliga(db, daten):
    for eintrag in daten["stand"]["standings"][0]["table"]:
        print(eintrag["team"]["name"], eintrag["won"])


def main(argv=None):
    print("Bezug erfolgreich.")
    print(f"Rang {1}. {'x'}: {3} Punkte")
    return 0
'''
AUFTRAG = ("**Plan:** Kaskade 5 — Bezug\n**Typ:** Anpassung\n**Auftrag:** Der Bezug liest die echte Antwort.\n"
           "**Vorbild:** keins\n---\n\n## Lage\n\n- Die echte Antwort von https://api.example.org/v4/standings:\n\n"
           "    ```json\n    {\n      \"standings\": [\n        {\n          \"table\": [\n"
           "            {\"team\": {\"id\": 3, \"name\": \"Verein\"}, \"points\": 31, \"won\": 10, \"draw\": 1, "
           "\"lost\": 3},\n            [ ... way more ... ]\n          ]\n        }\n      ]\n    }\n    ```\n\n"
           "- Die echte Antwort von https://api.example.org/v4/teams:\n\n    ```json\n"
           "    {\"teams\": [{\"id\": 3, \"name\": \"Verein\"}]}\n    ```\n\n"
           "## Schnittstelle\n\n- Bei Erfolg meldet bezug „Bezug erfolgreich.“.\n")
ERFUNDEN = '''import json

import liga


def test_bezug_liest_die_tabelle(tmp_path):
    daten = {"teams": [], "stand": {"standings": [{"type": "TOTAL", "mode": "X", "standingGroups": [
        {"table": [{"team": {"id": 1, "name": "A"}, "points": 3, "won": 1, "draw": 0, "lost": 0}]}]}]}}
    assert liga._write_bundesliga(tmp_path / "x.db", daten) is None
'''
ECHT = '''import liga


def test_bezug_liest_die_tabelle(tmp_path):
    daten = {"teams": [], "stand": {"standings": [{"table": [
        {"team": {"id": 1, "name": "A"}, "points": 3, "won": 1, "draw": 0, "lost": 0}]}]}}
    assert liga._write_bundesliga(tmp_path / "x.db", daten) is None
'''
KAPUTT = '''import io

import liga


def test_eine_kaputte_antwort(monkeypatch):
    monkeypatch.setattr(liga.urllib.request, "urlopen", lambda *a, **k: io.BytesIO(b'{"standings": []}'))
    daten = {"stand": {"standings": [{"table": [{"team": {"id": 1}, "won": "drei"}]}]}}
    assert daten
'''


def _projekt(tmp_path, auftrag=AUFTRAG):
    w = tmp_path / "w"
    (w / "src").mkdir(parents=True)
    (w / "src" / "liga.py").write_text(LIGA, encoding="utf-8")
    (w / "pyproject.toml").write_text('[tool.pytest.ini_options]\npythonpath = ["src"]\n', encoding="utf-8")
    if auftrag:
        a = w / "plans" / "team-kaskade-5-bezug" / "auftrag.md"
        a.parent.mkdir(parents=True)
        a.write_text(auftrag, encoding="utf-8")
    return w


# --- (1) BL-565: Texte, die bleiben, wie sie sind ------------------------------------------------------------------

SCHNITT = [{"nr": 1, "datei": ["src/liga.py"], "neu": False, "funktionen": ["_fetch_bundesliga"]},
           {"nr": 2, "datei": ["src/liga.py"], "neu": False, "funktionen": ["_write_bundesliga"]}]


def test_ein_text_im_unberuehrten_code_ist_da(tmp_path):
    w = _projekt(tmp_path)
    stuecke = [("zitat", "Bezug erfolgreich."), ("zitat", "Rang <i>. <name>: <p> Punkte"), ("zitat", "Neue Meldung"),
               ("zeile", "Bezug erfolgreich.")]
    assert planer.offene_stuecke(stuecke, w, SCHNITT) == [("zitat", "Neue Meldung")]


def test_ein_text_in_einer_ersetzten_funktion_bleibt_offen(tmp_path):
    w = _projekt(tmp_path)
    stuecke = [("zitat", "Bezug erfolgreich."), ("zitat", "Rang <i>. <name>: <p> Punkte")]
    main = [{"nr": 1, "datei": ["src/liga.py"], "neu": False, "funktionen": ["main"]}]
    assert planer.offene_stuecke(stuecke, w, main) == stuecke
    ganz = [{"nr": 1, "datei": ["src/liga.py"], "neu": False, "funktionen": []}]
    assert planer.offene_stuecke(stuecke, w, ganz) == stuecke, "ohne funktion: zählt die ganze Datei als ersetzt"
    assert planer.offene_stuecke(stuecke, tmp_path / "leer", SCHNITT) == stuecke, "ohne Produktivordner wie bisher"


def test_in_bash_mit_variablen(tmp_path):
    w = tmp_path / "b"
    (w / "src").mkdir(parents=True)
    (w / "src" / "probe.sh").write_text('#!/usr/bin/env bash\nzeigen() {\n    printf "Rang %s. %s\\n" "$i" "$n"\n'
                                        '    echo "Fertig: ${zahl} Punkte"\n}\n\nneu() {\n    echo alt\n}\n',
                                        encoding="utf-8")
    bash = planer.wege.SPRACHEN["bash"]
    stuecke = [("zitat", "Rang <i>. <name>"), ("zitat", "Fertig: <n> Punkte"), ("zitat", "alt und neu")]
    schnitt = [{"nr": 1, "datei": ["src/probe.sh"], "neu": False, "funktionen": ["neu"]}]
    assert planer.offene_stuecke(stuecke, w, schnitt, bash) == [("zitat", "alt und neu")]


def test_der_wortlaut_abgleich_fragt_dann_nicht(tmp_path):
    w = _projekt(tmp_path)
    a = {"rumpf": AUFTRAG.split("\n---\n", 1)[1], "plan": "plans/team-kaskade-5-bezug.md"}
    texte = ["```python\ndef _fetch_bundesliga(key):\n    return {}\n```\n",
             "```python\ndef _write_bundesliga(db, daten):\n    return None\n```\n"]
    assert planer.wortlaut_runden("http://127.0.0.1:9", a, w, tmp_path / "n", SCHNITT, texte, {1: 0, 2: 0}) == []
    a["rumpf"] += "- Neu meldet bezug „Neue Meldung“.\n"
    assert planer.wortlaut_runden("http://127.0.0.1:9", a, w, tmp_path / "n", SCHNITT, texte, {1: 0, 2: 0}) == [
        "Stufe 1: „Neue Meldung“"]


# --- (2) BL-566: keine erfundenen Felder ----------------------------------------------------------------------------

def test_die_echten_felder_aus_den_auftraegen(tmp_path):
    w = _projekt(tmp_path)
    assert dienstfelder.echte_felder(w) == {"standings", "table", "team", "id", "name", "points", "won", "draw", "lost",
                                            "teams"}
    assert dienstfelder.echte_felder(_projekt(tmp_path / "x", auftrag="")) == set()


def test_erfundene_felder_auch_verschachtelt(tmp_path):
    w = _projekt(tmp_path)
    assert dienstfelder.erfundene_felder(ERFUNDEN, w) == ["mode", "standingGroups", "type"]
    assert dienstfelder.erfundene_felder(ECHT, w) == [], "teams und stand nennt der Code selbst"
    assert dienstfelder.erfundene_felder(KAPUTT, w) == [], "fehlende Felder und falsche Werte sind keine erfundenen"
    roh = 'import io\n\nANTWORT = io.BytesIO(b\'{"standings": [{"tabelle": [], "table": []}]}\')\n'
    assert dienstfelder.erfundene_felder(roh, w) == ["tabelle"], "auch in einem JSON-Text"
    assert dienstfelder.erfundene_felder("def f(:\n", w) == []
    assert dienstfelder.erfundene_felder(ERFUNDEN, _projekt(tmp_path / "x", auftrag="")) == [], "ohne echte Antwort"


def test_der_testschreiber_schreibt_neu(tmp_path):
    w = _projekt(tmp_path)
    erg, texte = _schreiben([ERFUNDEN, ECHT, "OK"], aufgabe="`_write_bundesliga` liest die Tabelle.", wurzel=w)
    assert (erg["text"], erg["versuche"]) == (ECHT, 2)
    assert ("Die Attrappe antwortet mit Feldern, die die echte Antwort im Auftrag nicht hat: mode, standingGroups, "
            "type.") in texte[1]
    assert '"standings": [' in texte[1] and "(Kit-BL-566)" in texte[1]
    assert texte[0] == ANFRAGE


def test_harry_und_marv_bekommen_die_echte_antwort(tmp_path):
    w = _projekt(tmp_path)
    teil = dienstfelder.abschnitt(w, {"src/liga.py": LIGA})
    assert teil.startswith("\n=== ECHTE ANTWORT DES DIENSTES ===\nSo antwortet der Dienst im Netz wirklich")
    assert json.loads(teil.split("```json\n", 1)[1].split("\n```", 1)[0])["standings"][0]["table"][0]["won"] == 10
    assert dienstfelder.abschnitt(w, {"src/rechnen.py": "def f():\n    return 1\n"}) == "", "ohne Netz kein Abschnitt"
    assert dienstfelder.abschnitt(_projekt(tmp_path / "x", auftrag=""), {"src/liga.py": LIGA}) == ""
    quelle = (WERKBANK / "sweep.py").read_text(encoding="utf-8")
    assert "text = anfrage(rolle, punkt, *fokus, diff, inhalte) + dienstfelder.abschnitt(wurzel, inhalte)" in quelle


def test_die_karte_sagt_es():
    karte = " ".join((WERKBANK / "wissen" / "python" / "rest-client.md").read_text(encoding="utf-8").split())
    assert ("Eine kaputte Antwort zeigt sie mit fehlenden oder falsch belegten echten Feldern, nie mit erfundenen."
            in karte)


@pytest.mark.parametrize("modul", ["abnahmetest", "sweep"])
def test_die_kontrolle_haengt_im_ablauf(modul):
    quelle = (WERKBANK / f"{modul}.py").read_text(encoding="utf-8")
    assert "dienstfelder." in quelle
    assert abnahmetest and sweep


def test_briefing_und_anleitung_sagen_es():
    briefing, howto = WERKBANK.parents[1] / "bootstrap" / "consultant.md", WERKBANK.parents[1] / "doku" / "howto-lokal-mit-cline.md"
    if not briefing.is_file():
        pytest.skip("Briefing und Anleitung liegen nur im Kit.")
    b = " ".join(briefing.read_text(encoding="utf-8").split())
    assert ("Ein Text, der bleibt, wie er ist, darf auch dort stehen: Steht er in einer Funktion, die keine Stufe "
            "ändert, zählt er als da (Kit-BL-565).") in b
    h = " ".join(howto.read_text(encoding="utf-8").split())
    for satz in ("Dieselbe echte Antwort bekommen auch Harry und Marv.",
                 "jeder neue Test wird neu geschrieben, wenn seine Attrappe Felder nennt, die in der echten Antwort nicht "
                 "vorkommen, etwa `standingGroups`, wo der Dienst nur `table` kennt."):
        assert satz in h, satz
