"""Abnahme K31, Stufe 9: zitat_namen nimmt die Namen oberster Ebene, in deren Zeilen ein zitiertes Stück Code aus dem
Fund steht (mindestens ZITAT_MIN Zeichen, kein bloßer Name, kein Dateipfad); plan_text schreibt sie mit der Wurzel als
Zeilen funktion nach dem Ort, ohne Wurzel wie bisher."""
import frank

CODE = ('"""Modul."""\nGRENZE = 3\n\n\nclass Vermittler:\n    def weiter(self):\n'
        '        laenge = int(self.kopf.get("Laenge") or 0)\n        return laenge\n\n\n'
        'def starte(ziel):\n    return Vermittler()\n')
BLOCK = ("### HM-9 — Rumpf fehlt\n- **Status**: an Frank übergeben\n"
         '- **Realität**: `laenge = int(self.kopf.get("Laenge") or 0)` ergibt 0; `starte` gibt `Vermittler()` '
         "zurück, siehe `src/modul.py` und `GRENZE = 3`.\n"
         "- **Ort des Fixes**: `src/modul.py` (`starte`)\n- **Reproducer-Test**: `tests/test_hm9_x.py`\n")


def test_zitat_namen():
    assert frank.ZITAT_MIN == 8
    assert frank.zitat_namen(BLOCK, {"src/modul.py": CODE}) == ["Vermittler", "starte", "GRENZE"]


def test_kurz_name_pfad_und_kein_python_zaehlen_nicht():
    block = "`lauf` `x = 1` `src/modul.py` `plans/a-b.md` `return Vermittler()`"
    assert frank.zitat_namen(block, {"src/kaputt.py": "def (\n", "src/modul.py": CODE}) == ["starte"]


def test_plan_text_mit_wurzel(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "modul.py").write_text(CODE, encoding="utf-8")
    f = frank.fund("# Beutebuch\n\n## Funde\n\n" + BLOCK, "HM-9")
    text = frank.plan_text(f, ["src/modul.py"], [], tmp_path)
    assert "aendern: src/modul.py\nfunktion: starte\nfunktion: Vermittler\nfunktion: GRENZE\nabnahme:" in text
    assert "funktion: Vermittler" not in frank.plan_text(f, ["src/modul.py"], [])
