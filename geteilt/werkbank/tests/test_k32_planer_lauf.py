"""Abnahme K32, Stufe 16: lauf prüft nach den Vorlagen den Wortlaut der Schnittstelle (ein fehlender Text geht als
Runde zurück, seit Welle S105 danach an den Test der Stufe statt Exit 6) und nach jedem Abnahmetest die Stufe gegen ihn (rot geht als Runde
ans 72K, nach den Runden Exit 6, der Plan steht); alles grün heißt Exit 0. Attrappen für LM Studio und den
Testschreiber, echte pytest-Läufe der Selbstprüfung unter tmp_path."""
from types import SimpleNamespace

import pytest

import abnahmetest
import bauauftrag
import lmrest
import lmsteuerung
import planer

S = chr(0x2014)
Z = "`" * 3
AUF, ZU = chr(0x201E), chr(0x201C)
ORT = "plans/team-kaskade-20-x/auftrag.md"
PLAN = "plans/team-kaskade-20-x.md"
PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
AUFTRAG = ("# Auftrag\n\n**Plan:** Kaskade 20 " + S + " X\n**Typ:** Bau\n**Auftrag:** BL-9\n**Vorbild:** keins\n\n"
           f"---\n\n## Schnittstelle\n\nf liefert {AUF}eins{ZU}.\n")
SCHNITT = f"## Stufe 1 {S} Eins\nneu: src/eins.py\ninhalt: f.\n"
FOKUS = f"{Z}fokus\nnaht: eins.f: liefert eins.\n{Z}\n"
TEST = 'from eins import f\n\n\ndef test_f():\n    assert f() == "eins"\n'


def _vorlage(wert):
    return f'**Umsetzung:** neu.\n\n{Z}python\ndef f():\n    return "{wert}"\n{Z}\n'


class _Sitzung:
    geladen = []

    def __init__(self, url=None, **_):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, schluessel):
        _Sitzung.geladen.append(schluessel)
        return 0.0


@pytest.fixture
def projekt(tmp_path, monkeypatch):
    wurzel = tmp_path / "projekt"
    (wurzel / "plans" / "team-kaskade-20-x").mkdir(parents=True)
    (wurzel / ORT).write_text(AUFTRAG, encoding="utf-8")
    (wurzel / "src").mkdir()
    (wurzel / "pyproject.toml").write_text(PYPROJECT, encoding="utf-8")
    p = SimpleNamespace(wurzel=wurzel, vorlagen=[], runden=[], anfragen=[], test=TEST, zusatz=[])

    def auftrag(url, modell, text, max_tokens=0, denkstufe=""):
        for kopf, was in ((planer.RUNDE, "runde"), (planer.VORLAGE, "vorlage"), (planer.SCHNITT, "schnitt"),
                          (planer.FOKUS, "fokus")):
            if text.startswith(kopf):
                p.anfragen.append(was)
                antwort = {"runde": p.runden, "vorlage": p.vorlagen}.get(was)
                return SimpleNamespace(text=antwort.pop(0) if antwort is not None else
                                       {"schnitt": SCHNITT, "fokus": FOKUS}[was], prompt_token=1, ausgabe_token=1,
                                       denk_token=0, einlesen_s=0.0, erzeugen_s=0.0)
        raise AssertionError(text[:80])

    def abnahme_lokal(w, plan, stufe, **weiter):
        p.zusatz.append(weiter.get("zusatz", ""))
        quelle = w / bauauftrag.lies(w, plan, stufe).abnahme[0].quelle
        quelle.parent.mkdir(parents=True, exist_ok=True)
        quelle.write_text(p.test, encoding="utf-8")
        return {"code": 0, "geschrieben": [str(quelle)], "uebersprungen": [], "fehler": []}

    _Sitzung.geladen = []
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", abnahme_lokal)
    return p


def test_alles_gruen(projekt):
    projekt.vorlagen = [_vorlage("eins")]
    code, meldung = planer.lauf(projekt.wurzel, ORT)
    assert code == 0, meldung
    assert "jede Stufe gegen ihren Test grün" in meldung and f"aushaertung {PLAN}" in meldung
    assert projekt.anfragen == ["schnitt", "vorlage", "fokus"] and _Sitzung.geladen == [planer.MODELL]


def test_wortlaut_geht_als_runde_zurueck(projekt):
    projekt.vorlagen = [_vorlage("Eins"), _vorlage("eins")]
    code, meldung = planer.lauf(projekt.wurzel, ORT)
    assert code == 0, meldung
    assert projekt.anfragen == ["schnitt", "vorlage", "vorlage", "fokus"]


def test_was_danach_noch_fehlt_prueft_der_test(projekt):
    """Seit Welle S105 (Kit-BL-716) wirft plan hier nichts weg: Der Test der Stufe ist rot, und die Runde richtet es."""
    projekt.vorlagen = [_vorlage("Eins")] * 2
    projekt.runden = [f"Urteil: Vorlage\nGrund: klein geschrieben.\n\n{_vorlage('eins')}"]
    code, meldung = planer.lauf(projekt.wurzel, ORT)
    assert code == 0, meldung
    assert projekt.anfragen == ["schnitt", "vorlage", "vorlage", "fokus", "runde"]
    assert f"nicht wörtlich im Code der Vorlage: {AUF}eins{ZU}." in projekt.zusatz[0]
    plan = (projekt.wurzel / PLAN).read_text(encoding="utf-8")
    assert 'return "eins"' in plan and f"im ersten Entwurf: Stufe 1: {AUF}eins{ZU}. Der Test der Stufe" in plan


def test_selbstpruefung_rot_geht_als_runde_zurueck(projekt):
    projekt.vorlagen = [_vorlage("eins")]
    projekt.test = TEST.replace('== "eins"', '== "eins!"')
    projekt.runden = [f"Urteil: Vorlage\nGrund: Der Test verlangt eins!.\n\n{_vorlage('eins!')}"]
    code, meldung = planer.lauf(projekt.wurzel, ORT)
    assert code == 0, meldung
    assert projekt.anfragen == ["schnitt", "vorlage", "fokus", "runde"]
    assert 'return "eins!"' in (projekt.wurzel / PLAN).read_text(encoding="utf-8")
    assert _Sitzung.geladen == [planer.MODELL, planer.MODELL]


def test_selbstpruefung_nach_den_runden_rot_der_plan_steht(projekt):
    projekt.vorlagen = [_vorlage("eins")]
    projekt.test = TEST.replace('== "eins"', '== "zwei"')
    projekt.runden = ["kein Urteil"] * 6
    code, meldung = planer.lauf(projekt.wurzel, ORT)
    assert code == 6 and meldung.startswith(f"Plan geschrieben: {PLAN}; Selbstprüfung Stufe 1: rot nach den Runden: ")
    assert "FAILED" in meldung and (projekt.wurzel / PLAN).is_file() and projekt.anfragen.count("runde") == 6
