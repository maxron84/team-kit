"""HM-77: fehler_schnitt rechnet die Rot-Ausgabe mit, die bau an den Auftrag hängt (gekürzt auf
bau.AUSGABE_ENDE_ZEICHEN)."""
import aushaertung
import bau
import bauauftrag
from modellwahl import MODELL_GROSS

PLAN = "plans/team-kaskade-9-probe.md"
KOPF = ("# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n**Typ:** Bau\n**Stufen:** 1\n"
        "**Auftrag:** Probe\n**Vorbild:** keins\nRALPH_CAP=1\nBUDGET_EMPFEHLUNG_USD=10\n\n---\n")


def _wurzel(tmp_path):
    p = tmp_path / PLAN
    p.parent.mkdir(parents=True)
    p.write_text(KOPF + "\n## Stufe 1 — T\n\nText.\n\n```bauauftrag\naendern: src/a.py\nabnahme: tests/test_a.py\n```\n",
                 encoding="utf-8")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.py").write_text("x = 1\n", encoding="utf-8")
    q = tmp_path / "plans" / "team-kaskade-9-probe" / "stufe-1" / "tests" / "test_a.py"
    q.parent.mkdir(parents=True)
    q.write_text("def test_a():\n    assert True\n", encoding="utf-8")


def test_knapp_unter_grenze_ohne_rotausgabe_wird_abgelehnt(tmp_path, monkeypatch):
    _wurzel(tmp_path)
    auftrag = bauauftrag.lies(tmp_path, PLAN, 1)
    inhalte = {"src/a.py": b"x = 1\n", "tests/test_a.py": b"def test_a():\n    assert True\n"}
    leer = bauauftrag.schaetze(bauauftrag.baue(auftrag, inhalte, ""))
    monkeypatch.setitem(bauauftrag.GRENZE, MODELL_GROSS, leer + 200)
    # 200 Token Luft reichen nicht für die Rot-Ausgabe, die bau anhängt.
    (fehler,) = aushaertung.fehler_schnitt(tmp_path, PLAN)
    assert "Auftrag zu groß" in fehler


def test_rote_ausgabe_in_bau_ist_gekuerzt():
    lang = "FAILED x\n" * 2000
    assert len(bau._ende(lang)) <= bau.AUSGABE_ENDE_ZEICHEN + 1
