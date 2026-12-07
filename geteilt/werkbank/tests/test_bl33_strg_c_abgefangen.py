"""Abnahme K26, Stufe 9 (BL-33): Fangen der Testschreiber (abnahme_lokal) oder notiz Strg+C selbst ab, entlädt die
Sitzung trotzdem gleich, was die Werkbank geladen hat, und die Zustandsdatei ist weg; Exit 130 wie bisher. Attrappen
von Server und lms unter tmp_path."""
import json
from pathlib import Path

import abnahmetest
import lmsteuerung
import notiz
import werkbank
from attrappe_server import Attrappe
from modellwahl import MODELL_TURBO

LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
PLAN = "plans/team-kaskade-9-probe.md"
PLANTEXT = ("# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n\n---\n\n## Stufe 1 — Modul\n\n"
            "`f()` liefert 1.\n\n```bauauftrag\naendern: src/modul.py\nabnahme: tests/test_modul.py\n```\n")


def _lms(tmp_path, monkeypatch):
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}))
    monkeypatch.setenv("WERKBANK_LMS", str(LMS))
    monkeypatch.setenv("ATTRAPPE_LMS_ZUSTAND", str(zustand))
    return zustand


def test_testschreiber_strg_c_entlaedt(tmp_path, monkeypatch):
    zustand = _lms(tmp_path, monkeypatch)
    w = tmp_path / "w"
    (w / "plans").mkdir(parents=True)
    (w / "src").mkdir()
    (w / PLAN).write_text(PLANTEXT, encoding="utf-8")
    (w / "src" / "modul.py").write_text("def f():\n    return 0\n", encoding="utf-8")

    def bricht_ab(*a, **k):
        raise KeyboardInterrupt

    monkeypatch.setattr(abnahmetest, "test_schreiben", bricht_ab)
    with Attrappe("drehbuch", drehbuch=[]) as a:
        monkeypatch.setenv("WERKBANK_URL", a.url)
        erg = abnahmetest.abnahme_lokal(w, PLAN, 1)
    assert erg["code"] == 130
    assert json.loads(zustand.read_text())["geladen"] == []
    assert not lmsteuerung.zustand_pfad().exists()


def test_notiz_strg_c_entlaedt(tmp_path, monkeypatch):
    zustand = _lms(tmp_path, monkeypatch)
    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "a.md").write_text("x\n", encoding="utf-8")
    monkeypatch.setenv("WERKBANK_RAW", str(raw))

    def erzeuge(datei, eingang, notizen, url, sitzung_fn):
        sitzung_fn().modell(MODELL_TURBO)
        raise KeyboardInterrupt

    monkeypatch.setattr(notiz, "erzeuge", erzeuge)
    with Attrappe("drehbuch", drehbuch=[]) as a:
        monkeypatch.setenv("WERKBANK_URL", a.url)
        code = werkbank.main(["notiz", str(raw / "a.md")])
    assert code == 130
    assert json.loads(zustand.read_text())["geladen"] == []
    assert not lmsteuerung.zustand_pfad().exists()
