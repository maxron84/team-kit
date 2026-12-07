"""Abnahme K32, Stufe 8: selbstpruefung.gruen setzt die Vorlagen in ihrer Folge in eine Wegwerf-Kopie, legt den Test
unter ziel und fährt ihn ohne addopts: grün bei Code 0, rot mit der Ausgabe, eine Vorlage, die sich nicht einsetzen
lässt, rot mit dem Grund; das Projekt bleibt unverändert. Echte pytest-Läufe unter tmp_path."""
import selbstpruefung

PYPROJECT = ('[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
             'addopts = "--gibt-es-nicht"\n')
A = "def f():\n    return 1\n"
TEST = "from a import f, g\n\n\ndef test_fg():\n    assert (f(), g()) == (1, 2)\n"
ZIEL = "tests/test_k9_stufe1.py"


def _projekt(tmp_path):
    wurzel = tmp_path / "projekt"
    (wurzel / "src").mkdir(parents=True)
    (wurzel / "pyproject.toml").write_text(PYPROJECT, encoding="utf-8")
    (wurzel / "src" / "a.py").write_text(A, encoding="utf-8")
    return wurzel


def test_gruen_mit_den_vorlagen(tmp_path):
    wurzel = _projekt(tmp_path)
    gruen, ausgabe = selbstpruefung.gruen(wurzel, [("src/a.py", "def g():\n    return 2\n", False)], TEST, ZIEL)
    assert gruen, ausgabe[-300:]
    assert (wurzel / "src" / "a.py").read_text(encoding="utf-8") == A and not (wurzel / "tests").exists()


def test_rot_mit_der_ausgabe(tmp_path):
    wurzel = _projekt(tmp_path)
    gruen, ausgabe = selbstpruefung.gruen(wurzel, [("src/a.py", "def g():\n    return 3\n", False)], TEST, ZIEL)
    assert not gruen and "assert" in ausgabe and len(ausgabe) <= selbstpruefung.AUSGABE_ZEICHEN


def test_vorlagen_in_ihrer_folge_auch_eine_neue_datei(tmp_path):
    wurzel = _projekt(tmp_path)
    stufen = [("src/b.py", "def h():\n    return 5\n", True), ("src/b.py", "def h():\n    return 6\n", False)]
    test = "from b import h\n\n\ndef test_h():\n    assert h() == 6\n"
    gruen, ausgabe = selbstpruefung.gruen(wurzel, stufen, test, "tests/test_k9_stufe2.py")
    assert gruen, ausgabe[-300:]
    assert not (wurzel / "src" / "b.py").exists()


def test_nicht_einsetzbar_ist_rot_mit_dem_grund(tmp_path):
    wurzel = _projekt(tmp_path)
    gruen, ausgabe = selbstpruefung.gruen(wurzel, [("src/a.py", "print(1)\n", False)], TEST, ZIEL)
    assert not gruen and ausgabe.startswith("src/a.py: Vorlage nicht einsetzbar: Zeile 1 des Codes")
