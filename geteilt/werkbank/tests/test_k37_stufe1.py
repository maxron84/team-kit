import inspect
from pathlib import Path

import planer


def test_grenze_uebersicht_token():
    assert planer.GRENZE_UEBERSICHT_TOKEN == 10000


def test_uebersicht_flach_findet_unterordner(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "unter").mkdir()
    (tmp_path / "src" / "a.py").write_text('"""Doc A."""\nX = 1\n', encoding="utf-8")
    (tmp_path / "src" / "unter" / "b.py").write_text('"""Doc B."""\ndef f():\n    pass\n', encoding="utf-8")
    ergebnis = planer._uebersicht_flach(tmp_path)
    assert "src/a.py: Doc A." in ergebnis
    assert "src/unter/b.py: Doc B." in ergebnis


def test_uebersicht_flach_sortiert_nach_relativem_pfad(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "unter").mkdir()
    (tmp_path / "src" / "z.py").write_text('"""Z."""\n', encoding="utf-8")
    (tmp_path / "src" / "a.py").write_text('"""A."""\n', encoding="utf-8")
    (tmp_path / "src" / "unter" / "m.py").write_text('"""M."""\n', encoding="utf-8")
    ergebnis = planer._uebersicht_flach(tmp_path)
    zeilen = [z for z in ergebnis.strip().split("\n") if not z.startswith("  ")]
    assert zeilen[0].startswith("src/a.py")
    assert zeilen[1].startswith("src/unter/m.py")
    assert zeilen[2].startswith("src/z.py")


def test_uebersicht_flach_vollstaendiger_pfad_relativ(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "modul.py").write_text('"""Modul."""\n', encoding="utf-8")
    ergebnis = planer._uebersicht_flach(tmp_path)
    assert ergebnis.startswith("src/modul.py: Modul.\n")


def test_uebersicht_flach_nicht_lesbar(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "kaputt.py").write_text("def kaputt(:\n", encoding="utf-8")
    ergebnis = planer._uebersicht_flach(tmp_path)
    assert "src/kaputt.py (nicht lesbar)" in ergebnis


def test_uebersicht_flach_endet_mit_zeilenumbruch(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "x.py").write_text('"""X."""\n', encoding="utf-8")
    ergebnis = planer._uebersicht_flach(tmp_path)
    assert isinstance(ergebnis, str)
    assert ergebnis.endswith("\n")


def test_uebersicht_flach_oberste_namen(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "m.py").write_text(
        '"""Modul."""\nCONST = 42\ndef f(a, b):\n    pass\n\nclass K:\n    pass\n',
        encoding="utf-8",
    )
    ergebnis = planer._uebersicht_flach(tmp_path)
    assert "  CONST" in ergebnis
    assert "  def f(a, b)" in ergebnis
    assert "  class K" in ergebnis


def test_uebersicht_flach_ruft_keine_funktion_aus_andere_datei(tmp_path):
    quelle = inspect.getsource(planer._uebersicht_flach)
    for praefix in ("abschluss.", "bauauftrag.", "aushaertung.", "lmrest.",
                   "lmsteuerung.", "protokoll.", "selbstpruefung.", "abnahmetest."):
        assert praefix not in quelle, f"ruft {praefix} auf"
