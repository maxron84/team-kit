"""Abnahme K24, Stufe 11 (BL-25): Axels Auftrag nennt Fund, Franks Meldung, Abnahmetest, jeden Versuch und die
Dateien; lies_akte nimmt nur die drei Abschnitte in Form; akte_text schreibt die Akte in der Form des Kits."""
import pytest

import axel
import frank

BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Axel übergeben\n"
        "- **Erwartung**: 5.\n- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
F = frank.fund(BUCH, "HM-7")
URSACHE = "Test tests/test_hm7_add.py: Der Test verlangt 6 statt 5."
GUT = (f"### Ursache\n{URSACHE}\n### Warum Franks Versuche scheiterten\nVersuch 1 rechnete richtig, der Test blieb "
       "rot.\n### Fix-Plan\n1. Den Test auf 5 stellen.\n2. add addiert.\n")


def test_auftrag_nennt_alles():
    text = axel.anfrage(F, "Frank: nicht behoben", "tests/test_hm7_add.py", "def test_add():\n    assert 1\n",
                        [(1, "datei: src/rechner.py", "E   assert 6 == 5"), (3, "nichts", "")],
                        {"src/rechner.py": "def add(a, b):\n    return a - b\n"})
    assert text.startswith(axel.AXEL + "\n\n" + axel.REGELN + "\n\n=== FUND ===\n")
    for teil in ("=== FRANKS MELDUNG ===\nFrank: nicht behoben",
                 "=== ABNAHMETEST tests/test_hm7_add.py ===\n```python\n",
                 "=== VERSUCH 1 ===\n```\ndatei: src/rechner.py\n```\nEnde der Testausgabe:\n```\nE   assert 6 == 5\n```\n",
                 "=== VERSUCH 3 ===", "(keine)", "=== DATEIEN ===\n--- src/rechner.py ---\n```python\n"):
        assert teil in text, teil
    assert text.index("=== VERSUCH 1") < text.index("=== VERSUCH 3") < text.index("=== DATEIEN")


def test_auftrag_ohne_test_und_meldung():
    text = axel.anfrage(F, "", "tests/test_hm7_add.py", "", [], {})
    assert "=== FRANKS MELDUNG ===\n-" in text and "=== ABNAHMETEST tests/test_hm7_add.py ===\nkeiner" in text


def test_akte_in_form():
    assert axel.lies_akte(GUT) == {"ursache": "Test", "test": "tests/test_hm7_add.py",
                                   "grund": "Der Test verlangt 6 statt 5.",
                                   "warum": "Versuch 1 rechnete richtig, der Test blieb rot.",
                                   "plan": "1. Den Test auf 5 stellen.\n2. add addiert."}


@pytest.mark.parametrize("anfang, ursache, test", [
    ("**Code**: Der Fix trifft den Fehler nicht.", "Code", None),
    ("Ursache: fund. Die Erwartung widerspricht dem Code.", "Fund", None),
    ("Test plans/frank/hm-7/stufe-1/tests/test_hm7_add.py, weil er 6 will.", "Test", "tests/test_hm7_add.py"),
])
def test_ursache_varianten(anfang, ursache, test):
    akte = axel.lies_akte(GUT.replace(URSACHE, anfang))
    assert (akte["ursache"], akte["test"]) == (ursache, test) and akte["grund"]


def test_zaun_um_die_antwort_und_code_im_plan():
    akte = axel.lies_akte("```\n" + GUT.replace("2. add addiert.", "2. So:\n```python\n# Kommentar\nx = 1\n```") + "```")
    assert akte["plan"] == "1. Den Test auf 5 stellen.\n2. So:\n```python\n# Kommentar\nx = 1\n```"


@pytest.mark.parametrize("text", [
    "Ich denke, es liegt am Test.",
    GUT.replace("### Fix-Plan\n1. Den Test auf 5 stellen.\n2. add addiert.\n", ""),
    GUT.replace("### Warum Franks Versuche scheiterten", "### Warum"),
    GUT + "### Fix-Plan\n1. nochmal\n",
    GUT.replace(URSACHE, "Vielleicht der Test."),
    GUT.replace(URSACHE, "Code"),
    GUT.replace("2. add addiert.", "## Neu\n3. x"),
    GUT.replace("2. add addiert.", "```bauauftrag\naendern: src/x.py\n```"),
    "Vorweg.\n" + GUT,
])
def test_nicht_in_form(text):
    with pytest.raises(axel.FormFalsch):
        axel.lies_akte(text)


def test_akte_text_in_der_form_des_kits():
    text = axel.akte_text("AX-3", F, axel.lies_akte(GUT), "hm-7-stufe-1-20261104-200000.md",
                          "tests/test_hm7_add.py: rot ohne Fix, grün mit Franks Versuch 1")
    assert text.startswith("# AX-3 — `rechner`: add zieht ab (Bezug: HM-7)\n\n"
                           "Geschrieben von werkbank.py axel (lokal) aus plans/beutebuch.md und "
                           "hm-7-stufe-1-20261104-200000.md.\n\n## Root-Cause\n\n"
                           "Ursache: Test (tests/test_hm7_add.py). Der Test verlangt 6 statt 5.\n\n")
    for teil in ("## Warum Franks Versuche scheiterten\n\nVersuch 1 rechnete richtig",
                 "## Schrittweiser Fix-Plan\n\n1. Den Test auf 5 stellen.\n2. add addiert.\n\n",
                 "## Neuer Test\n\ntests/test_hm7_add.py: rot ohne Fix, grün mit Franks Versuch 1\n"):
        assert teil in text, teil
    assert text.endswith("Versuch 1\n")
