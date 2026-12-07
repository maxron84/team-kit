"""Abnahme K31, Stufe 12: planer.auftrag_lesen liest plans/team-kaskade-<N>-<name>/auftrag.md: den Plan daneben, den
Kopf, den Rumpf nach der ersten Zeile ---, die Dateien in Backticks, die es gibt; laut als PlanFalsch bei falschem Ort,
Plan schon da, nicht lesbar, fehlendem Kopf, falschem Plan, leerem Rumpf, Überschrift Stufe oder Zaun fokus."""
import pytest

import planer

S = chr(0x2014)
ORT = "plans/team-kaskade-20-interview/auftrag.md"
AUFTRAG = ("# Auftrag\n\n**Plan:** Kaskade 20 " + S + " Interview\n**Typ:** Bau\n**Auftrag:** BL-9\n"
           "**Vorbild:** `abschluss.fragen`\n\n---\n\n## Lage\n\nSiehe `src/abschluss.py`, `src/fehlt.py` und "
           "`src/abschluss.py`.\n")


def _projekt(tmp_path, text=AUFTRAG):
    (tmp_path / "plans" / "team-kaskade-20-interview").mkdir(parents=True)
    (tmp_path / ORT).write_text(text, encoding="utf-8")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "abschluss.py").write_text("def fragen():\n    pass\n", encoding="utf-8")
    return tmp_path


def test_auftrag(tmp_path):
    a = planer.auftrag_lesen(_projekt(tmp_path), ORT)
    assert a["plan"] == "plans/team-kaskade-20-interview.md" and a["n"] == 20 and a["pfad"] == ORT
    assert a["kopf"]["Plan"] == "Kaskade 20 " + S + " Interview" and a["kopf"]["Vorbild"] == "`abschluss.fragen`"
    assert a["rumpf"].startswith("## Lage\n") and a["text"] == AUFTRAG and a["dateien"] == ["src/abschluss.py"]
    assert planer.MODELL == "lokal/qwen3.8-27b-gsq-rco-72k" and planer.VERSUCHE == 3 and planer.STRICH == S


@pytest.mark.parametrize("ort", ["plans/auftrag.md", "plans/team-kaskade-20-interview/plan.md", "auftrag.md"])
def test_falscher_ort(tmp_path, ort):
    with pytest.raises(planer.PlanFalsch):
        planer.auftrag_lesen(_projekt(tmp_path), ort)


def test_plan_schon_da(tmp_path):
    wurzel = _projekt(tmp_path)
    (wurzel / "plans" / "team-kaskade-20-interview.md").write_text("x", encoding="utf-8")
    with pytest.raises(planer.PlanFalsch) as e:
        planer.auftrag_lesen(wurzel, ORT)
    assert "gibt es schon" in str(e.value)


def test_nicht_lesbar(tmp_path):
    wurzel = _projekt(tmp_path)
    (wurzel / ORT).write_bytes(b"\xff\xfe kaputt")
    with pytest.raises(planer.PlanFalsch) as e:
        planer.auftrag_lesen(wurzel, ORT)
    assert "nicht lesbar" in str(e.value)


@pytest.mark.parametrize("alt, neu", [
    ("**Typ:** Bau\n", ""),
    ("Kaskade 20 " + S, "Kaskade 21 " + S),
    ("## Lage", "## Stufe 1 " + S + " Lage"),
    ("## Lage\n", "## Lage\n\n```fokus\nnaht: x\n```\n"),
])
def test_laut(tmp_path, alt, neu):
    with pytest.raises(planer.PlanFalsch):
        planer.auftrag_lesen(_projekt(tmp_path, AUFTRAG.replace(alt, neu, 1)), ORT)


def test_leerer_rumpf(tmp_path):
    with pytest.raises(planer.PlanFalsch) as e:
        planer.auftrag_lesen(_projekt(tmp_path, AUFTRAG.split("\n---\n")[0] + "\n---\n\n"), ORT)
    assert "fehlt der Auftrag" in str(e.value)
