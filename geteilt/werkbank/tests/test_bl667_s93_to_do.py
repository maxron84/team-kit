"""Skizze H, Welle S93 (Kit-BL-667): „To-Da-Einträge“ und „ToDOS“ kommen nicht mehr in eine App.

DER ANLASS (2026-12-28, nachts, die Generalprobe in Flutter)
    Das Kit-Modell schreibt „To-Do“ fast immer als „To-Da“ und „ToDos“ oft als „ToDOS“, auch in Texten, die der Mensch
    liest. Das Kit setzt das Wort jetzt in jeder Antwort richtig, dazu im Auftrag und im Frank-Fix, die der Berater mit
    demselben Modell schreibt. Was die Anfrage selbst schon so schreibt, bleibt: Sonst passte eine Antwort nicht mehr
    zum Code, und den Fehler in einem alten Projekt könnte niemand beheben.
"""
import io
import json

import frankfix
import lmrest
import planer
import pytest
import verschreiber


@pytest.mark.parametrize("falsch, richtig", [
    ("Die gespeicherten To-Da-Einträge sind nicht lesbar.", "Die gespeicherten To-Do-Einträge sind nicht lesbar."),
    ("Meine ToDOS", "Meine ToDos"), ("ein neues ToDO", "ein neues ToDo"), ("ToDa-Liste", "ToDo-Liste"),
    ("/// Lädt die To-Das; ToDas auch", "/// Lädt die To-Dos; ToDos auch"),
])
def test_das_wort_steht_richtig_da(falsch, richtig):
    assert verschreiber.richten(falsch) == richtig


@pytest.mark.parametrize("text", [
    "TODO: später", "TODOS", "Todo", "todos", "ToDo", "ToDos", "To-Do-Liste", "To-do-App", "TodoListe", "toDate()",
    "ToDatum", "ladeToDOS()", "Da ist es.", "Toda", "von A to Da", "todo_liste.dart"])
def test_alles_andere_bleibt(text):
    assert verschreiber.richten(text) == text


def test_was_die_anfrage_so_schreibt_bleibt():
    """Wort für Wort: Der Code hat „To-Da“, „ToDOS“ aber nicht."""
    antwort = "To-Da-Einträge und ToDOS"
    assert verschreiber.richten(antwort, "// die To-Da-Liste") == "To-Da-Einträge und ToDos"


def _strom(monkeypatch, antwort):
    stueck = {"choices": [{"delta": {"content": antwort}, "finish_reason": "stop"}]}
    text = f"data: {json.dumps(stueck)}\n\ndata: [DONE]\n\n".encode()
    monkeypatch.setattr(lmrest.urllib.request, "urlopen", lambda anfrage, timeout=None: io.BytesIO(text))


def test_jede_antwort_des_modells_kommt_richtig_an(monkeypatch):
    _strom(monkeypatch, "Text('Meine ToDOS'),  // alle To-Da-Einträge")
    e = lmrest.auftrag("http://127.0.0.1:1234", "lokal/x", "Schreib die Seite.")
    assert e.text == "Text('Meine ToDos'),  // alle To-Do-Einträge" and "ToDOS" in e.roh
    e = lmrest.auftrag("http://127.0.0.1:1234", "lokal/x", "Ändere: // alle To-Da-Einträge")
    assert e.text == "Text('Meine ToDos'),  // alle To-Da-Einträge", "der alte Code muss Zeichen für Zeichen stimmen"


AUFTRAG = """**Plan:** Kaskade 3 — Mehrere Listen
**Typ:** Umsetzung
**Auftrag:** Mehrere To-Da-Listen
**Vorbild:** keins

---

## Schnittstelle

- Die erste Liste heißt „Meine ToDOS“.
"""


def _auftrag(tmp_path, code):
    ordner = tmp_path / "plans" / "team-kaskade-3-listen"
    ordner.mkdir(parents=True)
    (ordner / "auftrag.md").write_text(AUFTRAG, encoding="utf-8")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "seite.dart").write_text(code, encoding="utf-8")
    return planer.auftrag_lesen(tmp_path, "plans/team-kaskade-3-listen/auftrag.md")


def test_auch_der_auftrag_des_beraters(tmp_path):
    a = _auftrag(tmp_path, "// die Liste\n")
    assert a["kopf"]["Auftrag"] == "Mehrere To-Do-Listen"
    assert "Meine ToDos" in a["text"] and "Meine ToDos" in a["rumpf"] and "ToDOS" not in a["text"] + a["rumpf"]


def test_nicht_wenn_der_code_es_schon_so_schreibt(tmp_path):
    a = _auftrag(tmp_path, "Text('Meine ToDOS')\n")
    assert "Meine ToDOS" in a["rumpf"] and a["kopf"]["Auftrag"] == "Mehrere To-Do-Listen"


def test_auch_ein_frank_fix_des_beraters(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "seite.dart").write_text("Text('To-Do-Einträge')\n", encoding="utf-8")
    eintrag = {"art": "block", "block": "### Die To-Da-Einträge fehlen\n- **Erwartung**: Die To-Da-Einträge sind da."}
    assert frankfix.quelle(tmp_path, eintrag) == (eintrag["block"].replace("To-Da", "To-Do"), "mensch")
    (tmp_path / "src" / "seite.dart").write_text("Text('To-Da-Einträge')\n", encoding="utf-8")
    assert frankfix.quelle(tmp_path, eintrag) == (eintrag["block"], "mensch"), "sonst nennt er nicht mehr, was dasteht"
