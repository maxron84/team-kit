"""Abnahme K13, Stufe 1 (BL-19): aushaertung liest Plankopf und Stufen eines lokalen Plans und nennt
jeden Fehler. Die echten Pläne K9 bis K13 sind in Ordnung; Fehlerfälle unter tmp_path."""
from pathlib import Path

import aushaertung

WURZEL = Path(__file__).resolve().parent.parent
PLAENE = ["plans/team-kaskade-9-lesbare-ausgabe.md", "plans/team-kaskade-10-verdichten-bilder.md",
          "plans/team-kaskade-11-modell-nach-zweck.md", "plans/team-kaskade-12-lokaler-abschluss.md",
          "plans/team-kaskade-13-lokale-aushaertung.md"]
PLAN = "plans/team-kaskade-9-probe.md"
KOPF = ("# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n**Typ:** Bau\n**Stufen:** 1–2\n"
        "**Auftrag:** Probe\n**Vorbild:** keins\nRALPH_CAP=2\nBUDGET_EMPFEHLUNG_USD=10\n\n---\n")


def _stufe(n):
    return (f"\n## Stufe {n} — Titel {n}\n\nText.\n\n```bauauftrag\naendern: src/modul.py\n"
            f"abnahme: tests/test_modul_{n}.py\n```\n")


def _plan(tmp_path, text):
    pfad = tmp_path / PLAN
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(text, encoding="utf-8")
    return PLAN


def test_gueltiger_plan(tmp_path):
    assert aushaertung.fehler_plan(tmp_path, _plan(tmp_path, KOPF + _stufe(1) + _stufe(2))) == []


def test_stufe_in_einer_vorlage_zaehlt_nicht():
    text = "## Stufe 1 — A\r\n\r\n```text\r\n## Stufe 2 — keine\r\n```\r\n\r\n### Stufe 3 — B\r\n"
    assert aushaertung.stufen(text) == [1, 3]


def test_kopf_fett_und_ohne_vorbild(tmp_path):
    kopf = KOPF.replace("**Vorbild:** keins\n", "").replace("RALPH_CAP=2", "**RALPH_CAP=2**")
    plan = _plan(tmp_path, kopf + _stufe(1) + _stufe(2))
    assert aushaertung.fehler_plan(tmp_path, plan) == ["Plankopf: es fehlt Vorbild",
                                                       "Plankopf: es fehlt RALPH_CAP"]


def test_luecke_und_cap(tmp_path):
    plan = _plan(tmp_path, KOPF.replace("RALPH_CAP=2", "RALPH_CAP=5") + _stufe(1) + _stufe(3))
    assert aushaertung.fehler_plan(tmp_path, plan) == ["Stufen nicht lückenlos: 1, 3",
                                                       "RALPH_CAP=5, letzte Stufe 3"]


def test_ohne_stufen_und_ohne_zaun(tmp_path):
    assert aushaertung.fehler_plan(tmp_path, _plan(tmp_path, KOPF)) == ["Keine Stufen"]
    plan = _plan(tmp_path, KOPF + "\n## Stufe 1 — Ohne Zaun\n\nText.\n" + _stufe(2))
    (fehler,) = aushaertung.fehler_plan(tmp_path, plan)
    assert fehler.startswith("Stufe 1: ") and "bauauftrag" in fehler
