"""Abnahme K32, Stufe 15: wortlaut_runden fragt die Stufe mit dem ähnlichsten Text nach einem neuen Text, wenn ein
Text der Schnittstelle in keiner Vorlage steht, mit dem Fehler und dem alten Text; jede Anfrage zählt als Runde der
Stufe, ohne Runde bleibt der Fehler. Attrappe für LM Studio, unter tmp_path."""
from types import SimpleNamespace

import pytest

import lmrest
import planer

S = chr(0x2014)
Z = "`" * 3
AUF, ZU = chr(0x201E), chr(0x201C)
RUMPF = f"## Schnittstelle\n\nDer Grund {AUF}am Prüfstand ungemessen{ZU}.\n\n## Annahmen\n\nkeine\n"
A = {"pfad": "plans/team-kaskade-20-x/auftrag.md", "plan": "plans/team-kaskade-20-x.md", "n": 20, "dateien": [],
     "kopf": {"Plan": "Kaskade 20 " + S + " X", "Typ": "Bau", "Auftrag": "BL-9", "Vorbild": "keins"},
     "rumpf": RUMPF, "text": "AUFTRAG\n" + RUMPF}
SCHNITT = [{"nr": 1, "titel": "Eins", "datei": "src/eins.py", "neu": True, "funktionen": [], "inhalt": "x."},
           {"nr": 2, "titel": "Zwei", "datei": "src/zwei.py", "neu": True, "funktionen": [], "inhalt": "y."}]
EINS = f"**Umsetzung:** eins.\n\n{Z}python\nX = 1\n{Z}"
FALSCH = f'**Umsetzung:** zwei.\n\n{Z}python\nGRUND = "am prüfstand ungemessen"\n{Z}'
RICHTIG = FALSCH.replace("prüfstand", "Prüfstand")
FEHLER = f"Text aus der Schnittstelle fehlt Zeichen für Zeichen: {AUF}am Prüfstand ungemessen{ZU}"


@pytest.fixture
def modell(monkeypatch):
    lage = SimpleNamespace(antworten=[], anfragen=[])

    def auftrag(url, modell, text, max_tokens=0, denkstufe=""):
        lage.anfragen.append(text)
        return SimpleNamespace(text=lage.antworten.pop(0), prompt_token=1, ausgabe_token=1, denk_token=0,
                               einlesen_s=0.0, erzeugen_s=0.0)

    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    return lage


def _runden(tmp_path, texte, rest):
    return planer.wortlaut_runden("http://x", A, tmp_path, tmp_path / "notizen", SCHNITT, texte, rest)


def test_der_aehnlichste_text_geht_zurueck(tmp_path, modell):
    modell.antworten = [RICHTIG]
    texte, rest = [EINS, FALSCH], {1: 2, 2: 2}
    assert _runden(tmp_path, texte, rest) == []
    assert texte == [EINS, RICHTIG] and rest == {1: 2, 2: 1}
    anfrage, = modell.anfragen
    assert anfrage.startswith(planer.VORLAGE) and FEHLER in anfrage and "am prüfstand ungemessen" in anfrage


def test_ohne_runde_bleibt_der_fehler(tmp_path, modell):
    modell.antworten = [FALSCH, FALSCH]
    texte, rest = [EINS, FALSCH], {1: 2, 2: 2}
    assert _runden(tmp_path, texte, rest) == [f"Stufe 2: {AUF}am Prüfstand ungemessen{ZU}"]
    assert rest == {1: 2, 2: 0} and len(modell.anfragen) == 2


def test_alles_da_ohne_anfrage(tmp_path, modell):
    texte, rest = [EINS, RICHTIG], {1: 2, 2: 2}
    assert _runden(tmp_path, texte, rest) == [] and modell.anfragen == [] and rest == {1: 2, 2: 2}
