"""Skizze H, Welle S10b (BL-399): Die Selbstprüfung von plan fährt auch die Tests der früheren Stufen.

DER ANLASS (2026-12-09)
    Im ersten Plan in Bash in `Feld J` (Kaskade 1, lokal, Exit 0) war jede Stufe gegen ihren eigenen Test grün. Gegen
    die zusammengesetzten Skripte waren aber 7 von 24 Abnahmetests rot, alle aus den Stufen 1 bis 3: Stufe 4 ließ den
    Startblock alle drei Funktionen rufen, und die früheren Tests liefen mit. Die Selbstprüfung fuhr je Stufe nur
    deren eigenen Test; bau wäre an Stufe 4 gescheitert. Der Owner, wörtlich: „Kit verbessern, neu planen
    (Recommended)“.

WAS HIER GEPRUEFT WIRD
    (1) pruefe_frueher fährt die Tests der Stufen 1 bis n-1 gegen die Vorlagen bis n und nennt den ersten roten.
    (2) selbst: Ist der eigene Test grün und ein früherer rot, fragt eine Runde mit eigener Vorgabe. Urteil Test lässt
        den Testschreiber den früheren Test neu schreiben, grün gegen seine Stufe und gegen die bis zu dieser; Urteil
        Vorlage ersetzt den Text dieser Stufe. Ohne Runde bleibt es rot und nennt den Test der früheren Stufe.
    (3) Die Vorgaben der Runde für einen früheren Test gibt es für Python und Bash.
"""
from types import SimpleNamespace

import pytest

import abnahmetest
import bauauftrag
import lmrest
import lmsteuerung
import planer
import wege

S = chr(0x2014)
Z = "`" * 3
A = {"pfad": "plans/team-kaskade-9-zahl/auftrag.md", "plan": "plans/team-kaskade-9-zahl.md", "n": 9,
     "kopf": {"Plan": "Kaskade 9 " + S + " Zahl", "Typ": "Bau", "Auftrag": "zahl liefert Werte.", "Vorbild": "keins"},
     "rumpf": "## Lage\n\nNeu.", "text": "AUFTRAG\n", "dateien": []}
SCHNITT = [{"nr": 1, "titel": "Wert", "datei": "src/zahl.py", "neu": True, "funktionen": [], "inhalt": "wert."},
           {"nr": 2, "titel": "Neu", "datei": "src/zahl.py", "neu": False, "funktionen": ["wert"], "inhalt": "wert."}]
EINS = f"**Umsetzung:** wert.\n\n{Z}python\ndef wert():\n    return 1\n{Z}"
ZWEI = f"**Umsetzung:** wert neu.\n\n{Z}python\ndef wert():\n    return 2\n{Z}"
DAZU = f"**Umsetzung:** doppelt.\n\n{Z}python\ndef doppelt():\n    return 4\n{Z}"
TEST_EINS = "import zahl\n\n\ndef test_eins():\n    assert zahl.wert() == 1\n"
TEST_ZWEI = "import zahl\n\n\ndef test_zwei():\n    assert zahl.wert() == 2\n"


def _projekt(tmp_path, texte):
    w = tmp_path / "projekt"
    (w / "src").mkdir(parents=True)
    (w / "plans").mkdir()
    (w / "pyproject.toml").write_text('[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n',
                                      encoding="utf-8")
    (w / A["plan"]).write_text(planer.plan_text(A, SCHNITT, texte, ["naht: zahl.wert: liefert eine Zahl."]),
                               encoding="utf-8")
    for nr, test in ((1, TEST_EINS), (2, TEST_ZWEI)):
        quelle = w / bauauftrag.lies(w, A["plan"], nr).abnahme[0].quelle
        quelle.parent.mkdir(parents=True, exist_ok=True)
        quelle.write_text(test, encoding="utf-8")
    return w


# --- (1) pruefe_frueher ---------------------------------------------------------------------------------------------

def test_pruefe_frueher_nennt_den_ersten_roten_test_einer_frueheren_stufe(tmp_path):
    w = _projekt(tmp_path, [EINS, ZWEI])
    k, ausgabe, test = planer.pruefe_frueher(w, A["plan"], SCHNITT, [EINS, ZWEI], 2)
    assert (k, test) == (1, TEST_EINS)
    assert "FAILED" in ausgabe and "test_eins" in ausgabe, ausgabe


def test_pruefe_frueher_ist_none_wenn_die_frueheren_gruen_bleiben(tmp_path):
    w = _projekt(tmp_path, [EINS, DAZU])
    schnitt = [SCHNITT[0], dict(SCHNITT[1], funktionen=["doppelt"])]
    assert planer.pruefe_frueher(w, A["plan"], schnitt, [EINS, DAZU], 2) is None
    assert planer.pruefe_frueher(w, A["plan"], schnitt, [EINS, DAZU], 1) is None


# --- (2) selbst -----------------------------------------------------------------------------------------------------

class _Sitzung:
    def __init__(self, url=None, **_):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, schluessel):
        return 0.0


@pytest.fixture
def lage(tmp_path, monkeypatch):
    w = _projekt(tmp_path, [EINS, ZWEI])
    lage = SimpleNamespace(wurzel=w, texte=[EINS, ZWEI], frueher=[], antworten=[], anfragen=[], tests=[])

    def pruefe(wurzel, plan, schnitt, texte, nr, test=None):
        return True, "", test or "eigener Test"

    def frueher(wurzel, plan, schnitt, texte, nr):
        return lage.frueher.pop(0)

    def auftrag(url, modell, text, max_tokens=0, denkstufe=""):
        lage.anfragen.append(text)
        return SimpleNamespace(text=lage.antworten.pop(0), prompt_token=1, ausgabe_token=1, denk_token=0,
                               einlesen_s=0.0, erzeugen_s=0.0)

    def abnahme_lokal(wurzel, plan, stufe, **weiter):
        lage.tests.append((stufe, weiter))
        quelle = wurzel / bauauftrag.lies(wurzel, plan, stufe).abnahme[0].quelle
        quelle.write_text("import zahl\n\n\ndef test_eins():\n    assert zahl.wert() in (1, 2)\n", encoding="utf-8")
        return {"code": 0, "geschrieben": [str(quelle)], "uebersprungen": [], "fehler": []}

    monkeypatch.setattr(planer, "pruefe_stufe", pruefe)
    monkeypatch.setattr(planer, "pruefe_frueher", frueher)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", abnahme_lokal)
    return lage


def _selbst(lage, rest):
    return planer.selbst(lage.wurzel, A, "http://x", lage.wurzel / "notizen", SCHNITT, lage.texte,
                         ["naht: zahl.wert: liefert eine Zahl."], SCHNITT[1], rest)


def test_urteil_test_laesst_den_frueheren_test_neu_schreiben(lage):
    lage.frueher = [(1, "FAILED tests/test_k9_stufe1.py::test_eins", TEST_EINS), None]
    lage.antworten = ["Urteil: Test\nGrund: Stufe 2 ändert den Wert nach dem Auftrag."]
    rest = {1: 2, 2: 2}
    assert _selbst(lage, rest) == (0, "")
    assert rest == {1: 2, 2: 1}, "Die Runde zählt bei der Stufe, die prüft."
    (anfrage,) = lage.anfragen
    assert anfrage.startswith(planer.RUNDE_FRUEHER) and "\n=== DER TEST VON STUFE 1 ===\n" in anfrage
    ((stufe, weiter),) = lage.tests
    assert stufe == 1 and "=== DER TEST IST GEGEN EINE SPÄTERE STUFE ROT ===" in weiter["zusatz"]
    assert "Stufe 2 ändert, worauf dieser Test baut" in weiter["zusatz"]


def test_urteil_vorlage_ersetzt_den_text_dieser_stufe(lage):
    lage.frueher = [(1, "FAILED tests/test_k9_stufe1.py::test_eins", TEST_EINS), None]
    lage.antworten = [f"Urteil: Vorlage\nGrund: Stufe 1 sagt 1 zu.\n{DAZU}"]
    assert _selbst(lage, {2: 2}) == (0, "")
    assert lage.texte[1] == DAZU and lage.tests == []
    assert "def doppelt" in (lage.wurzel / A["plan"]).read_text(encoding="utf-8")


def test_ohne_runde_bleibt_es_rot_und_nennt_den_test_der_frueheren_stufe(lage):
    lage.frueher = [(1, "E assert 2 == 1\nFAILED tests/test_k9_stufe1.py::test_eins - assert 2 == 1", TEST_EINS)]
    code, grund = _selbst(lage, {2: 0})
    assert code == 6 and grund == ("rot nach den Runden (der Test von Stufe 1): FAILED "
                                   "tests/test_k9_stufe1.py::test_eins - assert 2 == 1")
    assert lage.anfragen == []


# --- (3) die Vorgaben -----------------------------------------------------------------------------------------------

def test_die_vorgaben_kennen_die_runde_fuer_einen_frueheren_test():
    py, sh = planer.vorgaben(planer.PY)["runde_frueher"], planer.vorgaben(wege.SPRACHEN["bash"])["runde_frueher"]
    assert "eines Python-Projekts" in py and "Codeblock python;" in py and "früheren Stufe" in py
    assert "eines Bash-Projekts" in sh and "Codeblock bash;" in sh
