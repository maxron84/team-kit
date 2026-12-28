"""Abnahme K31, Stufe 19: lauf liest den Auftrag, fragt unter einer Sitzung mit dem 72K nach Schnitt, je Stufe nach
dem Text und nach dem Fokus, schreibt den Plan daneben und lässt je Stufe den Abnahmetest mit dem 72K schreiben;
Exit 6 ohne Plan, wenn der Schnitt oder eine Stufe dreimal nicht in Form ist; ein Code des Testschreibers geht
weiter, eine Ablehnung wird PlanFalsch. Attrappen für LM Studio und den Testschreiber."""
from types import SimpleNamespace

import pytest

import abnahmetest
import aushaertung
import bauauftrag
import lmrest
import lmsteuerung
import planer

S = chr(0x2014)
Z = "`" * 3
ORT = "plans/team-kaskade-20-x/auftrag.md"
PLAN = "plans/team-kaskade-20-x.md"
AUFTRAG = ("# Auftrag\n\n**Plan:** Kaskade 20 " + S + " X\n**Typ:** Bau\n**Auftrag:** BL-9\n**Vorbild:** keins\n\n"
           "---\n\n## Lage\n\nNeu neben `src/a.py`.\n")
ANTWORTEN = {"schnitt": (f"## Stufe 1 {S} Eins\nneu: src/eins.py\ninhalt: f.\n"
                         f"## Stufe 2 {S} Zwei\naendern: src/a.py\nfunktion: g\ninhalt: g.\n"),
             "vorlage": f"**Umsetzung:** so.\n\n{Z}python\ndef f():\n    return 1\n{Z}\n",
             "fokus": f"{Z}fokus\nnaht: eins.f: liefert 1.\n{Z}\n"}


class _Sitzung:
    geladen = []

    def __init__(self, url=None):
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
    (tmp_path / "plans" / "team-kaskade-20-x").mkdir(parents=True)
    (tmp_path / ORT).write_text(AUFTRAG, encoding="utf-8")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.py").write_text("def g():\n    pass\n", encoding="utf-8")
    p = SimpleNamespace(wurzel=tmp_path, anfragen=[], tests=[], antworten=dict(ANTWORTEN))

    def auftrag(url, modell, text, max_tokens=0, denkstufe=""):
        p.anfragen.append((modell, text))
        for kopf, was in ((planer.SCHNITT, "schnitt"), (planer.VORLAGE, "vorlage"), (planer.FOKUS, "fokus")):
            if text.startswith(kopf):
                return SimpleNamespace(text=p.antworten[was], prompt_token=1, ausgabe_token=1, denk_token=0,
                                       einlesen_s=0.0, erzeugen_s=0.0)
        raise AssertionError(text[:80])

    def abnahme_lokal(wurzel, plan, stufe, **weiter):
        p.tests.append((plan, stufe, weiter.get("modell")))
        # ein Test an seinem Ort, grün mit der Vorlage der Stufe; die Selbstprüfung (K32) fährt ihn. Seit Welle S27
        # (Kit-BL-448) muss er vor der Stufe rot sein, sonst bringt sie nichts Neues: Er sucht die Vorlage in der Datei.
        quelle = wurzel / bauauftrag.lies(wurzel, plan, stufe).abnahme[0].quelle
        quelle.parent.mkdir(parents=True, exist_ok=True)
        datei = {1: "src/eins.py", 2: "src/a.py"}[stufe]
        quelle.write_text("from pathlib import Path\n\n\ndef test_x():\n"
                          "    wurzel = Path(__file__).resolve().parents[1]\n"
                          f"    assert 'def f' in (wurzel / '{datei}').read_text(encoding='utf-8')\n", encoding="utf-8")
        return {"code": 0, "geschrieben": [], "uebersprungen": [], "fehler": []}

    _Sitzung.geladen = []
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", abnahme_lokal)
    return p


def test_plan_und_tests(projekt):
    code, meldung = planer.lauf(projekt.wurzel, ORT)
    assert code == 0, meldung
    assert f"Plan geschrieben: {PLAN}" in meldung and f"aushaertung {PLAN}" in meldung
    assert _Sitzung.geladen == [planer.MODELL] and [m for m, _ in projekt.anfragen] == [planer.MODELL] * 4
    assert projekt.tests == [(PLAN, 1, planer.MODELL), (PLAN, 2, planer.MODELL)]
    assert aushaertung.fehler_plan(projekt.wurzel, PLAN) == []
    plan = (projekt.wurzel / PLAN).read_text(encoding="utf-8")
    # Streng seit dem Closeout K33: funktion aus der Vorlage der Stufe (f), nicht aus dem Schnitt (g)
    assert "aendern: src/a.py\nfunktion: f\nabnahme: tests/test_k20_stufe2.py\n" in plan


def test_fokus_dreimal_nicht_in_form(projekt):
    """Seit Welle S93 (Kit-BL-663) scheitert der fertige Plan nicht mehr am Fokus: Er kommt dann aus dem Schnitt."""
    projekt.antworten["fokus"] = "bewusst: nur das\n"
    code, meldung = planer.lauf(projekt.wurzel, ORT)
    assert code == 0, meldung
    assert [m for m, _ in projekt.anfragen] == [planer.MODELL] * 6, "Schnitt, zwei Stufen, dreimal der Fokus"
    assert projekt.tests == [(PLAN, 1, planer.MODELL), (PLAN, 2, planer.MODELL)]
    assert aushaertung.fehler_plan(projekt.wurzel, PLAN) == []
    plan = (projekt.wurzel / PLAN).read_text(encoding="utf-8")
    fokus = plan.split(f"{Z}fokus\n", 1)[1].split(Z, 1)[0]
    assert [z.split(":")[1].strip() for z in fokus.splitlines() if z.startswith("naht:")] == ["eins.f", "a.g"]
    assert "Der Fokus kommt aus dem Schnitt" in plan and "keine Zeile naht:" in plan, "der Plan sagt, warum"


def test_testschreiber_scheitert(projekt, monkeypatch):
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", lambda *a, **k: {"code": 6, "fehler": ["Gegenleser"]})
    code, meldung = planer.lauf(projekt.wurzel, ORT)
    assert code == 6 and "Abnahmetest Stufe 1 nicht geschrieben (Code 6): Gegenleser" in meldung
    assert (projekt.wurzel / PLAN).is_file()


def test_testschreiber_lehnt_ab(projekt, monkeypatch):
    def ablehnen(*a, **k):
        raise bauauftrag.AuftragFalsch("Anfrage zu groß: x")

    monkeypatch.setattr(abnahmetest, "abnahme_lokal", ablehnen)
    with pytest.raises(planer.PlanFalsch) as e:
        planer.lauf(projekt.wurzel, ORT)
    assert "Abnahmetest Stufe 1: Anfrage zu groß" in str(e.value)
