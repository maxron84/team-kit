"""Abnahme K25, Stufe 4 (BL-34): Der Zaun bauauftrag kennt funktion: <name>, je Zeile ein Name; Bauauftrag.funktionen
hält sie in ihrer Folge, ohne Zeile ist die Liste leer. Kein Name oder ein Name doppelt: AuftragFalsch. Unter
tmp_path."""
import pytest

import bauauftrag

PLAN = "plans/p.md"


def _lies(tmp_path, zeilen):
    (tmp_path / "plans").mkdir(exist_ok=True)
    (tmp_path / PLAN).write_text("## Stufe 1 — x\n\nText.\n\n```bauauftrag\naendern: src/a.py\n" + zeilen
                                 + "abnahme: tests/test_a.py\n```\n", encoding="utf-8")
    return bauauftrag.lies(tmp_path, PLAN, 1)


def test_funktionen_in_ihrer_folge(tmp_path):
    a = _lies(tmp_path, "funktion: f\nfunktion: g\n")
    assert a.funktionen == ["f", "g"] and a.aendern == ["src/a.py"] and a.lesen == []


def test_ohne_zeile_leer(tmp_path):
    assert _lies(tmp_path, "").funktionen == []


@pytest.mark.parametrize("zeilen", ["funktion: src/a.py\n", "funktion: f g\n", "funktion: f\nfunktion: f\n",
                                    "funktion:\n"])
def test_kein_name_oder_doppelt(tmp_path, zeilen):
    with pytest.raises(bauauftrag.AuftragFalsch, match="funktion"):
        _lies(tmp_path, zeilen)
