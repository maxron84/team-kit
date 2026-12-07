"""Abnahme K13, Stufe 2 (BL-19): aushaertung prüft den Stufenschnitt nach den Lehren aus K12 —
höchstens zwei Dateien und eine wörtliche Vorlage je Stufe, der Auftrag passt ins 64K-Modell."""
import re
from pathlib import Path

import aushaertung
import bauauftrag
from modellwahl import MODELL_GROSS

WURZEL = Path(__file__).resolve().parent.parent
PLAENE = ["plans/team-kaskade-9-lesbare-ausgabe.md", "plans/team-kaskade-10-verdichten-bilder.md",
          "plans/team-kaskade-11-modell-nach-zweck.md", "plans/team-kaskade-12-lokaler-abschluss.md",
          "plans/team-kaskade-13-lokale-aushaertung.md"]
K12 = "plans/team-kaskade-12-lokaler-abschluss.md"
# Der Plan K12 im Stand 0d4076d, byte-genau (tests/daten/** -text): bau fährt diesen Test
# in einer Wegwerf-Kopie ohne .git (K30), dort ginge git show nicht (K38).
ALT_K12 = Path(__file__).resolve().parent / "daten" / "team-kaskade-12-lokaler-abschluss-0d4076d.md"
PLAN = "plans/team-kaskade-9-probe.md"
KOPF = ("# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n**Typ:** Bau\n**Stufen:** 1\n"
        "**Auftrag:** Probe\n**Vorbild:** keins\nRALPH_CAP=1\nBUDGET_EMPFEHLUNG_USD=10\n\n---\n")


def _plan(tmp_path, zaun, text="Text."):
    pfad = tmp_path / PLAN
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(KOPF + f"\n## Stufe 1 — Titel\n\n{text}\n\n```bauauftrag\n{zaun}```\n", encoding="utf-8")
    return PLAN


def test_drei_dateien(tmp_path):
    plan = _plan(tmp_path, "aendern: src/a.py\naendern: src/b.py\nneu: src/c.py\nabnahme: tests/test_a.py\n")
    assert aushaertung.fehler_schnitt(tmp_path, plan) == ["Stufe 1: 3 Dateien zu ändern, höchstens 2"]


def test_zwei_vorlagen(tmp_path):
    text = "Vorlage eins:\n\n```text\neins\n```\n\nVorlage zwei:\n\n```text\nzwei\n```"
    plan = _plan(tmp_path, "aendern: src/a.py\nabnahme: tests/test_a.py\n", text)
    assert aushaertung.fehler_schnitt(tmp_path, plan) == ["Stufe 1: 2 wörtliche Vorlagen, höchstens 1"]


def test_auftrag_zu_gross(tmp_path, monkeypatch):
    plan = _plan(tmp_path, "aendern: src/a.py\nabnahme: tests/test_a.py\n")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.py").write_text("x = 1\n" * 600, encoding="utf-8")
    quelle = tmp_path / "plans" / "team-kaskade-9-probe" / "stufe-1" / "tests" / "test_a.py"
    quelle.parent.mkdir(parents=True)
    quelle.write_text("def test_a():\n    assert True\n" * 100, encoding="utf-8")
    assert aushaertung.fehler_schnitt(tmp_path, plan) == []
    monkeypatch.setitem(bauauftrag.GRENZE, MODELL_GROSS, 1000)
    (fehler,) = aushaertung.fehler_schnitt(tmp_path, plan)
    m = re.fullmatch(r"Stufe 1: Auftrag zu groß \((\d+) Token geschätzt, höchstens 1000\)", fehler)
    # Ohne die Abnahmequelle (3.000 Byte) läge die Schätzung unter 2.200: Sie zählt mit.
    assert m and int(m.group(1)) > 2200, fehler
