"""Abnahme K34, Stufe 5 (Entscheid des Owners): lauf sichert bei jedem Halt nach dem Schnitt den Entwurf unter
WERKBANK_NOTIZEN/plan/ (Grund, Schnitt, Texte der Stufen, fehlende Stücke), auch bei einer Ausnahme; Meldung, Exit-Code
und Ausnahme bleiben. Vor dem Schnitt und ohne Halt kein Entwurf. Attrappen für LM Studio und den Testschreiber, echte
pytest-Läufe der Selbstprüfung unter tmp_path."""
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
    def __init__(self, url=None, **_):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, schluessel):
        return 0.0


@pytest.fixture
def projekt(tmp_path, monkeypatch):
    wurzel = tmp_path / "projekt"
    (wurzel / "plans" / "team-kaskade-20-x").mkdir(parents=True)
    (wurzel / ORT).write_text(AUFTRAG, encoding="utf-8")
    (wurzel / "src").mkdir()
    (wurzel / "pyproject.toml").write_text(PYPROJECT, encoding="utf-8")
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path / "notizen"))
    p = SimpleNamespace(wurzel=wurzel, notizen=tmp_path / "notizen", schnitt=SCHNITT, vorlagen=[], fokus=FOKUS,
                        code=0)

    def auftrag(url, modell, text, max_tokens=0, denkstufe=""):
        if text.startswith(planer.SCHNITT):
            antwort = p.schnitt
        elif text.startswith(planer.VORLAGE):
            antwort = p.vorlagen.pop(0)
        elif text.startswith(planer.FOKUS):
            if isinstance(p.fokus, BaseException):
                raise p.fokus
            antwort = p.fokus
        else:
            raise AssertionError(text[:80])
        return SimpleNamespace(text=antwort, prompt_token=1, ausgabe_token=1, denk_token=0, einlesen_s=0.0,
                               erzeugen_s=0.0)

    def abnahme_lokal(w, plan, stufe, **weiter):
        quelle = w / bauauftrag.lies(w, plan, stufe).abnahme[0].quelle
        quelle.parent.mkdir(parents=True, exist_ok=True)
        quelle.write_text(TEST, encoding="utf-8")
        return {"code": p.code, "geschrieben": [str(quelle)], "uebersprungen": [], "fehler": ["Gegenleser"]}

    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", abnahme_lokal)
    return p


def _entwuerfe(p):
    return sorted((p.notizen / "plan").glob("team-kaskade-20-x-*.md"))


def test_wortlaut_halt_sichert_den_entwurf(projekt, capsys):
    projekt.vorlagen = [_vorlage("Eins")] * 3
    code, meldung = planer.lauf(projekt.wurzel, ORT)
    assert (code, meldung) == (6, f"Wortlaut nach 2 Runden nicht in den Vorlagen: Stufe 1: {AUF}eins{ZU}")
    assert not (projekt.wurzel / PLAN).exists()
    entwurf, = _entwuerfe(projekt)
    text = entwurf.read_text(encoding="utf-8")
    assert text.startswith(f"Entwurf von werkbank.py plan: {PLAN}\nHalt: {meldung}\n\n=== SCHNITT ===\n{SCHNITT}")
    assert f"=== STUFEN ===\n## Stufe 1 {S} Eins\n\n" in text and 'return "Eins"' in text
    assert text.endswith(f"=== FEHLENDE STÜCKE ===\nStufe 1: {AUF}eins{ZU}\n")
    assert f"werkbank: plan: Entwurf: {entwurf}\n" in capsys.readouterr().err


def test_halt_in_den_vorlagen_ungeprueft(projekt):
    projekt.vorlagen = ["ohne Code"] * 3
    code, meldung = planer.lauf(projekt.wurzel, ORT)
    assert code == 6 and meldung.startswith("Stufe 1 nach 3 Versuchen nicht in Form")
    entwurf, = _entwuerfe(projekt)
    assert entwurf.read_text(encoding="utf-8").endswith(
        "=== STUFEN ===\nkeine\n=== FEHLENDE STÜCKE ===\nnicht geprüft\n")


def test_ausnahme_nach_dem_schnitt(projekt):
    projekt.vorlagen, projekt.fokus = [_vorlage("eins")], KeyboardInterrupt()
    with pytest.raises(KeyboardInterrupt):
        planer.lauf(projekt.wurzel, ORT)
    entwurf, = _entwuerfe(projekt)
    text = entwurf.read_text(encoding="utf-8")
    assert "\nHalt: KeyboardInterrupt" in text and 'return "eins"' in text
    assert text.endswith("=== FEHLENDE STÜCKE ===\nkeine\n") and not (projekt.wurzel / PLAN).exists()


def test_plan_steht_und_der_testschreiber_scheitert(projekt):
    projekt.vorlagen, projekt.code = [_vorlage("eins")], 6
    code, meldung = planer.lauf(projekt.wurzel, ORT)
    assert code == 6 and meldung == (f"Plan geschrieben: {PLAN}; Abnahmetest Stufe 1 nicht geschrieben (Code 6): "
                                     "Gegenleser")
    entwurf, = _entwuerfe(projekt)
    assert (projekt.wurzel / PLAN).is_file() and f"\nHalt: {meldung}\n" in entwurf.read_text(encoding="utf-8")


def test_vor_dem_schnitt_und_ohne_halt_kein_entwurf(projekt):
    projekt.schnitt = "kein Schnitt"
    assert planer.lauf(projekt.wurzel, ORT)[0] == 6
    projekt.schnitt, projekt.vorlagen = SCHNITT, [_vorlage("eins")]
    code, meldung = planer.lauf(projekt.wurzel, ORT)
    assert code == 0, meldung
    assert _entwuerfe(projekt) == []
