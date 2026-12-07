"""Reproducer für HM-110: _laedt übersieht Testdateien mit BOM oder nicht-UTF-8-Kodierung."""

from pathlib import Path

import bau


def test_laedt_bom_vor_import(tmp_path):
    """Eine Testdatei mit BOM (utf-8-sig) vor dem ersten import wird erkannt."""
    tests = tmp_path / "tests"
    tests.mkdir()
    datei = tests / "test_bom.py"
    # BOM (EF BB BF) direkt vor "import bausteine"
    datei.write_bytes(b"\xef\xbb\xbfimport bausteine\n")
    assert bau._laedt(datei, {"bausteine"}) is True


def test_laedt_latin1_kodierungsangabe(tmp_path):
    """Eine Testdatei mit # -*- coding: latin-1 -*- und Umlaut in einem Kommentar wird erkannt."""
    tests = tmp_path / "tests"
    tests.mkdir()
    datei = tests / "test_latin1.py"
    inhalt = "# -*- coding: latin-1 -*-\n# Umlaut: üöß\nimport bausteine\n"
    datei.write_bytes(inhalt.encode("latin-1"))
    assert bau._laedt(datei, {"bausteine"}) is True
