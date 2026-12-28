"""Skizze H, Welle S93 (Kit-BL-665): Ein Text, den der Testschreiber nur mit anderen Großbuchstaben schreibt.

DER ANLASS (2026-12-28, nachts, die dritte Kaskade der Probe-App in Flutter)
    Der Auftrag nannte die erste Liste „Meine ToDos“, die Vorlage auch. Der Abnahmetest suchte zehnmal „Meine ToDOS“. So
    war er immer rot, gleich wie gut die App ist, und plan musste das Modell erst fragen, wer recht hat, und dann den
    ganzen Test neu schreiben lassen: gut vier Minuten für einen Buchstaben. Das sieht das Kit ohne Modell.
"""
import json
from types import SimpleNamespace

import abnahmetest
import lmrest
import pytest
import selbstpruefung
from modellwahl import MODELL_GROSS

ANFRAGE = """Schreib den Test.

=== DER AUFTRAG ===
- Die erste Liste heißt „Meine ToDos" und ist die erste; daneben „Neue Liste“.
- Ein Knopf „Eintragen“, der Schlüssel `todos`, `ladeListen()` liest; im Dialog ein Knopf „OK“.

=== DATEIEN ===
Text('Die Liste ist leer.'),
print("Bis wann?")
"""


def _richten(zeile, anfrage=ANFRAGE):
    neu, tausch = selbstpruefung.schreibweise_richten(f"def test_x(a):\n    {zeile}\n", anfrage)
    return neu.split("\n")[1].strip(), tausch


@pytest.mark.parametrize("zeile, richtig, tausch", [
    ('assert a.zeigt("Meine ToDOS")', 'assert a.zeigt("Meine ToDos")', {"Meine ToDOS": "Meine ToDos"}),
    ("assert a.zeigt('neue Liste')", "assert a.zeigt('Neue Liste')", {"neue Liste": "Neue Liste"}),
    ('assert a.zeigt("Die liste ist leer.")', 'assert a.zeigt("Die Liste ist leer.")',
     {"Die liste ist leer.": "Die Liste ist leer."}),
    ('a.druecke("Bis Wann?")', 'a.druecke("Bis wann?")', {"Bis Wann?": "Bis wann?"}),
    ('ablegen({"Todos": "[]"})', 'ablegen({"todos": "[]"})', {"Todos": "todos"}),
    ("""ablegen({"todos": '[{"name": "Meine ToDOS", "items": []}]'})""",
     """ablegen({"todos": '[{"name": "Meine ToDos", "items": []}]'})""", {"Meine ToDOS": "Meine ToDos"}),
])
def test_ein_verschreiber_wird_gerichtet(zeile, richtig, tausch):
    assert _richten(zeile) == (richtig, tausch)


@pytest.mark.parametrize("zeile", [
    'assert a.zeigt("Meine ToDos")',  # richtig
    'a.tippe("Name", "meine todos")',  # ganz klein: Absicht, etwa ein doppelter Name
    'a.tippe("Name", "MEINE TODOS")',
    'assert a.zeigt("Meine Todos sind da")',  # nur ein Teil eines längeren Texts
    'assert a.zeigt("Meine Aufgaben")',  # etwas anderes
    'x = "Todos"; y = "todos"',  # der richtige kommt schon vor: Es sind zwei
    'a.tippe("Kürzel", "Ok")',  # so kurz, dass es Zufall sein kann
])
def test_alles_andere_bleibt(zeile):
    assert _richten(zeile) == (zeile, {})


def test_kennt_die_anfrage_beide_schreibweisen_bleibt_es():
    zeile = 'assert a.zeigt("neue Liste")'
    assert _richten(zeile, ANFRAGE + "Er legt eine neue Liste an.\n") == (zeile, {})
    zwei = 'Ein Knopf „Neue Liste“, eine Überschrift „neue LISTE“.\n'
    assert _richten('assert a.zeigt("NEUE Liste")', zwei) == ('assert a.zeigt("NEUE Liste")', {}), "welche, ist offen"


def test_kein_python_bleibt_wie_es_ist():
    assert selbstpruefung.schreibweise_richten("def (", ANFRAGE) == ("def (", {})


def test_der_testschreiber_bekommt_ihn_gerichtet(tmp_path, monkeypatch):
    """test_schreiben fragt das Modell einmal; der Verschreiber kostet keinen zweiten Versuch."""
    fragen = []
    test = ('import json\n\n\ndef test_name():\n    text = json.dumps({"name": "Meine ToDOS"})\n'
            '    assert json.loads(text)["name"] == "Meine ToDOS"\n')

    def auftrag(url, modell, text, **k):
        fragen.append(text)
        return SimpleNamespace(text=f"```python\n{test}```", prompt_token=1, ausgabe_token=1, denk_token=0,
                               einlesen_s=0.0, erzeugen_s=0.0)

    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    erg = abnahmetest.test_schreiben("http://x", MODELL_GROSS, ANFRAGE, wurzel=tmp_path)
    assert len(fragen) == 1 and erg["fehler"] == []
    assert erg["text"].count(json.dumps("Meine ToDos")) == 2 and "ToDOS" not in erg["text"]
