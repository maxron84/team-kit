"""HM-84: Faellt der Server im Gegenleser/Folgeversuch weg, traegt die Exit-4-Zeile die Summen
der bis dahin bezahlten Anfragen."""
from types import SimpleNamespace

import abnahmetest
import lmrest
import lmsteuerung
import protokoll

PLAN = "plans/team-kaskade-9-probe.md"
PLANTEXT = ("# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n\n---\n\n## Stufe 1 — Modul\n\n"
            "`f()` liefert 1.\n\n```bauauftrag\naendern: src/modul.py\nabnahme: tests/test_modul.py\n```\n")
TEST = "def test_f():\n    import modul\n    assert modul.f() == 1\n"


class _Sitzung:
    def __init__(self, *a, **k):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, name):
        return 0.0


def _erg(text):
    return SimpleNamespace(text=text, prompt_token=100, ausgabe_token=50, denk_token=7,
                           einlesen_s=1.0, erzeugen_s=2.0, stopgrund="stop")


def _lauf(tmp_path, monkeypatch, wirf_bei):
    w = tmp_path / "w"
    (w / "plans").mkdir(parents=True)
    (w / "src").mkdir()
    (w / PLAN).write_text(PLANTEXT, encoding="utf-8")
    (w / "src" / "modul.py").write_text("def f():\n    return 0\n", encoding="utf-8")
    zaehler = {"n": 0}

    def auftrag(*a, **k):
        zaehler["n"] += 1
        if zaehler["n"] == wirf_bei:
            raise lmrest.ServerNichtErreichbar("Server weg")
        if zaehler["n"] % 2 == 1:
            return _erg("```python\n" + TEST + "```")
        return _erg('test_f: "liefert 1" ist falsch')

    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path / "n"))
    return abnahmetest.abnahme_lokal(w, PLAN, 1)


def test_server_weg_im_gegenleser_traegt_summen(tmp_path, monkeypatch):
    erg = _lauf(tmp_path, monkeypatch, 2)
    assert erg["code"] == 4
    (zeile,) = protokoll.lies(tmp_path / "n")
    assert zeile["exit"] == 4
    assert (zeile["prompt_token"], zeile["ausgabe_token"], zeile["denk_token"]) == (100, 50, 7)


def test_server_weg_im_folgeversuch_traegt_summen_beider(tmp_path, monkeypatch):
    # Anfrage 1 (Test) + 2 (Gegenleser-Einwand) bezahlt, Anfrage 3 faellt weg
    erg = _lauf(tmp_path, monkeypatch, 3)
    assert erg["code"] == 4
    (zeile,) = protokoll.lies(tmp_path / "n")
    assert (zeile["prompt_token"], zeile["ausgabe_token"], zeile["denk_token"]) == (200, 100, 14)
