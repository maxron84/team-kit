"""Abnahme K34, Stufe 3 (Entscheid des Owners): wortlaut_runden schickt je fehlendem Stück den Fehler nach wortlaut_fehler
mit dem Code der Vorlage der Stufe, die gefragt wird: die nächste Zeichenkette dort, sonst der Satz ohne
Zeichenkette, und die Bitte um eine zusammenhängende Zeichenkette. Attrappe für LM Studio, unter tmp_path."""
from types import SimpleNamespace

import pytest

import lmrest
import planer

S = chr(0x2014)
Z = "`" * 3
AUF, ZU = chr(0x201E), chr(0x201C)
STUECK = "die Werkbank trägt ihn noch nicht (am Prüfstand ungemessen)"
RUMPF = f"## Schnittstelle\n\nDer Grund {AUF}{STUECK}{ZU}.\n\n## Annahmen\n\nkeine\n"
A = {"pfad": "plans/team-kaskade-20-x/auftrag.md", "plan": "plans/team-kaskade-20-x.md", "n": 20, "dateien": [],
     "kopf": {"Plan": "Kaskade 20 " + S + " X", "Typ": "Bau", "Auftrag": "BL-9", "Vorbild": "keins"},
     "rumpf": RUMPF, "text": "AUFTRAG\n" + RUMPF}
SCHNITT = [{"nr": 1, "titel": "Eins", "datei": "src/eins.py", "neu": True, "funktionen": [], "inhalt": "x."},
           {"nr": 2, "titel": "Zwei", "datei": "src/zwei.py", "neu": True, "funktionen": [], "inhalt": "y."}]
CODE = ('def grund(getragen):\n'
        '    zusatz = " (plus 3)" if getragen else " noch nicht (am Prüfstand ungemessen)"\n'
        '    return "die Werkbank trägt ihn" + zusatz\n')
EINS = f"**Umsetzung:** eins.\n\n{Z}python\nX = 1\n{Z}"
GETEILT = f"**Umsetzung:** zwei.\n\n{Z}python\n{CODE}{Z}"
RICHTIG = f'**Umsetzung:** zwei.\n\n{Z}python\nGRUND = "{STUECK}"\n{Z}'
BITTE = "Schreib das Stück als eine zusammenhängende Zeichenkette, nicht aus Teilen zusammengesetzt."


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


def test_die_runde_nennt_die_naechste_zeichenkette(tmp_path, modell):
    modell.antworten = [RICHTIG]
    texte, rest = [EINS, GETEILT], {1: 2, 2: 2}
    assert _runden(tmp_path, texte, rest) == []
    assert texte == [EINS, RICHTIG] and rest == {1: 2, 2: 1}
    anfrage, = modell.anfragen
    assert planer.wortlaut_fehler(STUECK, CODE) in anfrage
    assert f"Am nächsten kommt deine Zeichenkette {AUF}noch nicht (am Prüfstand ungemessen){ZU}. {BITTE}" in anfrage


def test_ohne_zeichenkette_in_der_vorlage(tmp_path, modell):
    modell.antworten = [f'**Umsetzung:** eins.\n\n{Z}python\nX = "{STUECK}"\n{Z}']
    texte, rest = [EINS, f"**Umsetzung:** zwei.\n\n{Z}python\nY = 2\n{Z}"], {1: 2, 2: 2}
    assert _runden(tmp_path, texte, rest) == [] and rest == {1: 1, 2: 2}
    anfrage, = modell.anfragen
    assert f"{AUF}{STUECK}{ZU}. Deine Vorlage hat keine Zeichenkette. {BITTE}" in anfrage
