"""Welle S98 (Kit-BL-689): Was der Mensch in AGENTS.md für das ganze Projekt festlegt, geben plan, Harry, Marv und Frank
dem Modell selbst mit. Vorher las die Datei nur der Berater, und in der Probe zu Kit-BL-686 fehlte „Mobile First“ gleich
im ersten Auftrag danach."""
from pathlib import Path

import pytest

import frank
import planer
import projektregeln
import selbstpruefung
import sweep

WURZEL = Path(__file__).resolve().parents[3]
KIT = """## Regeln

- **Eine Kaskade, eine Verantwortung:** Eine Kaskade baut eine Sache; jede weitere wird eine Skizze in
  `plans/roadmap-skizzen.md`. Eine Kaskade füllt meist 3 bis 5 Stufen.
- Rollen, Pläne und Läufe startet der Mensch. Jeder Befehl startet aus der Wurzel des Projekts.
- Fertig ist, was der Prüfbefehl grün zeigt.
"""
MENSCH = ("- **Mobile First:** Die App ist fürs Handy gebaut; der Browser\n  dient nur zum Probieren.\n"
          "- Es heißt überall „Aufgabe“, nie „Posten“.\n")


def _agents(ordner, regeln):
    (ordner / "AGENTS.md").write_text("# AGENTS.md — Probe\n\n## Das Projekt\n\n| Was | Wert |\n|---|---|\n\n" + regeln
                                      + "\n## Danach\n\n- nicht mehr\n", encoding="utf-8")


def test_nur_was_der_mensch_dazu_schrieb(tmp_path):
    assert projektregeln.regeln(tmp_path) == [], "ohne die Datei nichts"
    _agents(tmp_path, KIT)
    assert projektregeln.regeln(tmp_path) == [] and projektregeln.fuer_den_plan(tmp_path) == ""
    assert projektregeln.fuer_die_pruefung(tmp_path) == "" and projektregeln.fuer_frank(tmp_path) == ""
    _agents(tmp_path, KIT.replace("## Regeln\n\n", "## Regeln\n\n" + MENSCH))
    assert projektregeln.regeln(tmp_path) == [
        "**Mobile First:** Die App ist fürs Handy gebaut; der Browser dient nur zum Probieren.",
        "Es heißt überall „Aufgabe“, nie „Posten“."]


def test_die_regeln_des_kits_stehen_noch_so_in_der_vorlage(tmp_path):
    vorlage = WURZEL / "bootstrap" / "AGENTS.md.vorlage"
    if not vorlage.is_file():
        pytest.skip("die Vorlage liegt hier nicht (Installation des Projekts)")
    (tmp_path / "AGENTS.md").write_text(vorlage.read_text(encoding="utf-8"), encoding="utf-8")
    assert projektregeln.regeln(tmp_path) == [], "eine frische Datei trägt keine Regel des Menschen"


def test_ein_satz_ohne_aufzaehlung_und_zu_viele(tmp_path):
    _agents(tmp_path, "## Regeln\n\nAlles ist groß geschrieben,\nauch die Knöpfe.\n\n1. Kein Rot.\n")
    assert projektregeln.regeln(tmp_path) == ["Alles ist groß geschrieben, auch die Knöpfe.", "Kein Rot."]
    _agents(tmp_path, "## Regeln\n\n" + "".join(f"- Regel {i}: {'x' * 90}\n" for i in range(60)))
    text = projektregeln.fuer_den_plan(tmp_path)
    assert len(text) < projektregeln.ZEICHEN + 400 and "weitere stehen in AGENTS.md" in text


def _auftrag(ordner):
    pfad = ordner / "plans/team-kaskade-2-probe/auftrag.md"
    pfad.parent.mkdir(parents=True)
    pfad.write_text("**Plan:** Kaskade 2 — Probe\n**Typ:** Bau\n**Auftrag:** Probe.\n**Vorbild:** keins\n---\n\n"
                    "## Entscheide\n\n- Es wird gebaut.\n\n## Schnittstelle\n\n- Der Knopf heißt „Hinzufügen“.\n",
                    encoding="utf-8")
    return planer.auftrag_lesen(ordner, "plans/team-kaskade-2-probe/auftrag.md")


def test_plan_bekommt_sie_ohne_den_berater(tmp_path):
    _agents(tmp_path, KIT + MENSCH)
    a = _auftrag(tmp_path)
    assert a["text"].count(projektregeln.TITEL) == a["rumpf"].count(projektregeln.TITEL) == 1
    assert "Es heißt überall „Aufgabe“" in planer.anfrage_schnitt(a, tmp_path)
    schnitt = [{"nr": 1, "titel": "A", "datei": "src/a.py", "neu": True, "funktionen": ["a"], "inhalt": "x"}]
    assert "**Mobile First:**" in planer.plan_text(a, schnitt, ["x\n\n```python\ndef a():\n    pass\n```"], ["- f"])
    # „Posten“ soll gerade nicht im Code stehen: Den Wortlaut prüft das Kit nur an der Schnittstelle des Auftrags
    assert [s for _, s in selbstpruefung.wortlaut(a["rumpf"])] == ["Hinzufügen"]
    assert planer.fokus_aus_dem_schnitt(a, schnitt, ["Text."])[-1] == "bewusst: Es wird gebaut."


def test_ohne_regel_bleibt_der_auftrag_zeichen_fuer_zeichen(tmp_path):
    ohne = _auftrag(tmp_path)
    _agents(tmp_path, KIT)
    (tmp_path / "zwei").mkdir()
    _agents(tmp_path / "zwei", KIT)
    assert _auftrag(tmp_path / "zwei")["text"] == ohne["text"]


def test_die_pruefrollen_und_frank_bekommen_sie(tmp_path, monkeypatch):
    _agents(tmp_path, KIT + MENSCH)
    (tmp_path / "src").mkdir()
    (tmp_path / "src/a.py").write_text("def a():\n    return 1\n", encoding="utf-8")
    monkeypatch.setattr(sweep.bausteine, "git", lambda *a, **k: "")
    monkeypatch.setattr(sweep, "erste_kaskade", lambda *a: "")
    _, _, _, _, text = sweep._punkt_lesen(tmp_path, "marv", "plans/p.md", "a.a: liefert 1", ([], []), "x", "y",
                                          ["src/a.py"])
    assert "WAS DER MENSCH FÜR DAS GANZE PROJEKT FESTGELEGT HAT" in text and "**Mobile First:**" in text
    f = {"hm": "HM-1", "titel": "T", "block": "### HM-1 T\n\n- **Ort des Fixes**: `src/a.py`",
         "reproducer": "tests/test_a.py"}
    plan = frank.plan_text(f, ["src/a.py"], [], tmp_path)
    assert plan.index("Für das ganze Projekt hat der Mensch festgelegt") < plan.index("```bauauftrag")
    assert "festgelegt" not in frank.plan_text(f, ["src/a.py"], []), "ohne Wurzel wie bisher"
