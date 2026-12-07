"""Abnahme K29, Stufe 9 (Lücke aus K28): doppel_kandidaten nennt die erledigten Funde mit einer gemeinsamen Datei
unter src/, die höchste Nummer zuerst, höchstens DOPPEL_HOECHSTENS; anfrage_gruen baut den Auftrag mit AXEL_GRUEN,
REGELN_GRUEN, Fund, Meldung, Test, den Kandidaten (sonst keine) und den Dateien."""
import axel
import frank

BUCH = ("# Beutebuch\n\n## Vorlage\n\n### HM-<Nr> — <Kurztitel>\n- **Status**: offen\n\n## Funde\n\n"
        "### HM-3 — alt\n- **Status**: erledigt (Frank-Fix, 1111111)\n- **Ort des Fixes**: `src/a.py`\n\n"
        "### HM-5 — andere Datei\n- **Status**: erledigt (Frank-Fix, 2222222)\n- **Ort des Fixes**: `src/b.py`\n\n"
        "### HM-6 — offen\n- **Status**: an Frank übergeben\n- **Ort des Fixes**: `src/a.py`\n\n"
        "### HM-8 — Fehlalarm\n- **Status**: überholt (Fehlalarm, Closeout K28)\n- **Ort des Fixes**: `src/a.py`\n\n"
        "### HM-9 — neu\n- **Status**: erledigt (Frank-Fix, 3333333)\n- **Ort des Fixes**: `src/c.py`, `src/a.py`\n\n"
        "### HM-10 — der Fall\n- **Status**: an Axel übergeben\n- **Ort des Fixes**: `src/a.py`\n"
        "- **Reproducer-Test**: `tests/test_hm10_a.py`\n")


def test_kandidaten_erledigt_mit_gemeinsamer_datei():
    f = frank.fund(BUCH, "HM-10")
    assert [k["hm"] for k in axel.doppel_kandidaten(BUCH, f)] == ["HM-9", "HM-3"]
    assert [k["hm"] for k in axel.doppel_kandidaten(BUCH, f, hoechstens=1)] == ["HM-9"]
    assert axel.DOPPEL_HOECHSTENS == 5


def test_ohne_gemeinsame_datei_keine():
    f = frank.fund(BUCH, "HM-5")
    assert axel.doppel_kandidaten(BUCH, f) == []


def test_anfrage_gruen():
    f = frank.fund(BUCH, "HM-10")
    kandidaten = axel.doppel_kandidaten(BUCH, f, hoechstens=1)
    text = axel.anfrage_gruen(f, "Frank: grün", "tests/test_hm10_a.py", "def test_a():\n    assert True\n",
                              kandidaten, {"src/a.py": "x = 1\n"})
    assert text.startswith(axel.AXEL_GRUEN + "\n\n" + axel.REGELN_GRUEN + "\n\n=== FUND ===\n")
    assert "=== FRANKS MELDUNG ===\nFrank: grün" in text
    assert "=== TEST tests/test_hm10_a.py ===\n```python\ndef test_a():\n" in text
    assert "=== ERLEDIGTE FUNDE AN DENSELBEN DATEIEN ===\n### HM-9 — neu\n- **Status**: erledigt" in text
    assert "--- src/a.py ---\n```python\nx = 1\n```" in text
    leer = axel.anfrage_gruen(f, "", "tests/test_hm10_a.py", "", [], {})
    assert "=== ERLEDIGTE FUNDE AN DENSELBEN DATEIEN ===\nkeine" in leer and "=== FRANKS MELDUNG ===\n-" in leer
