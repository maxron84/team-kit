"""Reproducer HM-244 (Architekt, Halt von plan K42): Der Abnahmetest einer Stufe darf ein Modul laden, das eine
frühere Stufe desselben Plans neu anlegt; abnahme_lokal schreibt ihn, statt ihn als Unbekanntes Modul abzulehnen.
Ein Modul, das erst eine spätere Stufe anlegt, bleibt unbekannt. Ohne Karte: Server- und lms-Attrappe wie in
test_bl28_schreiben."""
import json
from pathlib import Path

import pytest

import abnahmetest
from attrappe_server import Attrappe, stueck

LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
PLAN = "plans/team-kaskade-9-hm244.md"
QUELLE_2 = "plans/team-kaskade-9-hm244/stufe-2/tests/test_hm244_zwei.py"
PLANTEXT = ("# Kaskade 9 — Probe HM-244\n\n**Plan:** Kaskade 9 — Probe HM-244\n\n---\n\n"
            "## Stufe 1 — Neues Modul\n\n`f()` liefert 1.\n\n"
            "```bauauftrag\nneu: src/neu_hm244.py\nabnahme: tests/test_hm244_eins.py\n```\n\n"
            "## Stufe 2 — Das Modul wächst\n\n`g()` liefert 2.\n\n"
            "```bauauftrag\naendern: src/neu_hm244.py\nabnahme: tests/test_hm244_zwei.py\n```\n\n"
            "## Stufe 3 — Ein zweites Modul\n\n`h()` liefert 3.\n\n"
            "```bauauftrag\nneu: src/spaeter_hm244.py\nabnahme: tests/test_hm244_drei.py\n```\n")
FRUEH = "import neu_hm244\n\n\ndef test_zwei():\n    assert neu_hm244.g() == 2\n"
SPAET = "import spaeter_hm244\n\n\ndef test_zwei():\n    assert spaeter_hm244.h() == 3\n"


def _strom(text):
    return [stueck({"content": text}), stueck({}, finish="stop"),
            stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                          "completion_tokens_details": {"reasoning_tokens": 5}}),
            b"data: [DONE]\n\n"]


def _stufe_2(tmp_path, monkeypatch, antworten):
    """abnahme_lokal für Stufe 2 des Plans; src/ ist leer, keine Stufe ist gebaut (so schreibt plan die Tests)."""
    w = tmp_path / "w"
    (w / "plans").mkdir(parents=True)
    (w / "src").mkdir()
    (w / PLAN).write_text(PLANTEXT, encoding="utf-8")
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}))
    monkeypatch.setenv("WERKBANK_LMS", str(LMS))
    monkeypatch.setenv("ATTRAPPE_LMS_ZUSTAND", str(zustand))
    with Attrappe("drehbuch", drehbuch=[_strom(t) for t in antworten]) as a:
        monkeypatch.setenv("WERKBANK_URL", a.url)
        erg = abnahmetest.abnahme_lokal(w, PLAN, 2)
        anfragen = list(a.anfragen)
    return w, erg, anfragen


def test_modul_einer_frueheren_stufe_gilt_als_bekannt(tmp_path, monkeypatch):
    w, erg, anfragen = _stufe_2(tmp_path, monkeypatch, [FRUEH, "OK"] * 3)
    assert (erg["code"], erg["geschrieben"], erg["fehler"]) == (0, [QUELLE_2], [])
    kopf = ("import sys\nfrom pathlib import Path\n\nsys.path.insert(0, str(Path(__file__).resolve().parents[1] / "
            '"src"))\n\n')
    assert (w / QUELLE_2).read_text(encoding="utf-8") == kopf + FRUEH, "seit S105 (Kit-BL-714) mit dem Suchpfad"
    assert len(anfragen) == 2


def test_modul_einer_spaeteren_stufe_bleibt_unbekannt(tmp_path, monkeypatch):
    w, erg, anfragen = _stufe_2(tmp_path, monkeypatch, [SPAET] * 3)
    assert (erg["code"], erg["geschrieben"], erg["fehler"]) == (6, [], ["Unbekanntes Modul: spaeter_hm244"])
    assert not (w / QUELLE_2).exists()
    assert len(anfragen) == 3
