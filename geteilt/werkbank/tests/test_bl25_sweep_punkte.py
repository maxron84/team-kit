"""Abnahme K23, Stufe 3 (BL-25): sweep liest den fokus-Zaun des Plans (naht, bewusst, marv), wählt je Punkt die
geänderten Dateien unter src/ nach ihrem Stamm, baut den Auftrag der Rolle und liest die Antwort: KEIN FUND oder
genau ein Fund in Form."""
import pytest

import sweep

PLAN = ("# Kaskade 9 — Probe\n\n## Stufe 1 — x\n\nText.\n\n## Red-Team-Fokus\n\n```fokus\n"
        "naht: `bau` prüft je Versuch\n\nbewusst: so gewollt\nmarv: leere Eingabe\nnaht: frank und bauauftrag.lies\n```\n")
FUND = ("### `bau`: leere Liste bricht ab\n- **Schweregrad**: Mittel\n- **Reproschritte**:\n  1. erster Schritt\n"
        "  2. zweiter Schritt\n- **Erwartung**: Zusicherung \"leer ist erlaubt\": kein Abbruch\n"
        "- **Realität**: IndexError\n  mit Traceback\n")
GEAENDERT = ["src/bau.py", "src/bauauftrag.py", "src/frank.py", "src/notiz.md", "tests/test_bau.py", "src/sub/wege.py"]
INHALTE = {"src/bau.py": "def f():\n    return 1\n"}


def test_punkte_aus_dem_fokus_zaun():
    assert sweep.punkte(PLAN) == (["`bau` prüft je Versuch", "frank und bauauftrag.lies"], ["so gewollt"],
                                  ["leere Eingabe"])


def test_punkte_mit_crlf():
    assert sweep.punkte(PLAN.replace("\n", "\r\n"))[0] == ["`bau` prüft je Versuch", "frank und bauauftrag.lies"]


@pytest.mark.parametrize("text, grund", [
    ("# Plan ohne Zaun\n", "genau ein fokus-Zaun"),
    (PLAN + "\n```fokus\nnaht: x\n```\n", "genau ein fokus-Zaun"),
    ("```fokus\nbewusst: nur das\n```\n", "keine naht"),
    ("```fokus\nnaht: x\nfrage: y\n```\n", "unbekannte Zeile: frage: y"),
])
def test_punkte_falsch(text, grund):
    with pytest.raises(sweep.SweepFalsch, match=grund):
        sweep.punkte(text)


@pytest.mark.parametrize("punkt, erwartet", [
    ("bau prüft je Versuch", ["src/bau.py"]),
    ("`Frank` lokal und bauauftrag.lies", ["src/bauauftrag.py", "src/frank.py"]),
    ("Frank-Fix und Rebau", []),
    ("die Wege je Rolle", ["src/sub/wege.py"]),
    ("notiz und test_bau", []),
])
def test_dateien_nach_dem_stamm(punkt, erwartet):
    assert sweep.dateien(punkt, GEAENDERT) == erwartet


def test_anfrage_harry():
    text = sweep.anfrage("harry", "bau prüft", ["so gewollt"], ["leere Eingabe"], "-alt\n+neu\n", INHALTE)
    assert text.startswith(sweep.HARRY + "\n\n" + sweep.REGELN + "\n\n=== NAHT ===\nbau prüft\n\n"
                           "=== BEWUSST ===\n- so gewollt\n\n")
    assert "ZUSATZPUNKTE" not in text
    assert "=== ÄNDERUNGEN ===\n```diff\n-alt\n+neu\n```\n" in text
    assert "=== DATEIEN ===\n--- src/bau.py ---\n```python\ndef f():\n    return 1\n```\n" in text


def test_anfrage_marv_mit_zusatzpunkten_ohne_diff():
    text = sweep.anfrage("marv", "bau prüft", [], ["leere Eingabe", "riesige Eingabe"], "", INHALTE)
    assert text.startswith(sweep.MARV + "\n\n")
    assert "=== BEWUSST ===\n-\n\n=== ZUSATZPUNKTE FÜR MARV ===\nleere Eingabe\nriesige Eingabe\n\n" in text
    assert "=== ÄNDERUNGEN ===\nnur neue Dateien\n\n" in text


def test_vorlagen_nennen_form_und_kein_fund():
    for teil in ("KEIN FUND", "### <Kurztitel>", "- **Schweregrad**:", "- **Reproschritte**:", "- **Erwartung**:",
                 "- **Realität**:", "BEWUSST", "höchstens einen Fund"):
        assert teil in sweep.REGELN, teil
    assert sweep.HARRY.startswith("Du bist Harry") and sweep.MARV.startswith("Du bist Marv")


@pytest.mark.parametrize("antwort", ["KEIN FUND", "  Kein Fund.\n", "```\nKEIN FUND\n```", "kein fund"])
def test_kein_fund(antwort):
    assert sweep.lies_antwort(antwort) is None


def test_fund_in_form():
    assert sweep.lies_antwort(FUND) == {
        "titel": "`bau`: leere Liste bricht ab", "Schweregrad": "mittel",
        "Reproschritte": ["1. erster Schritt", "2. zweiter Schritt"],
        "Erwartung": ["Zusicherung \"leer ist erlaubt\": kein Abbruch"], "Realität": ["IndexError", "mit Traceback"]}


def test_fund_im_codezaun_fremde_felder_fallen_weg():
    text = "```markdown\n" + FUND.replace("- **Realität**", "- **Status**: offen\n- **Realität**") + "```\n"
    fund = sweep.lies_antwort(text)
    assert fund["Realität"] == ["IndexError", "mit Traceback"]
    assert "Status" not in fund and fund["Erwartung"] == ["Zusicherung \"leer ist erlaubt\": kein Abbruch"]


@pytest.mark.parametrize("antwort, grund", [
    ("", "erste Zeile"),
    ("Hier ist mein Fund:\n" + FUND, "erste Zeile"),
    ("KEIN FUND\nweil alles passt", "erste Zeile"),
    (FUND.replace("- **Realität**: IndexError\n  mit Traceback\n", ""), "es fehlt: Realität"),
    (FUND.replace("Mittel", "kritisch | hoch"), "Schweregrad unbekannt"),
    (FUND + FUND, "doppelt"),
])
def test_antwort_nicht_in_form(antwort, grund):
    with pytest.raises(sweep.FormFalsch, match=grund):
        sweep.lies_antwort(antwort)
