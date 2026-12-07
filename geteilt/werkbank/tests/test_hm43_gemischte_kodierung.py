"""HM-43: Ein fremdes Byte in der Testausgabe macht nicht die ganze Ausgabe zu cp1252-Text."""
import sys

import bausteine


def _ausgabe(tmp_path, nutzlast):
    skript = tmp_path / "schreibe.py"
    skript.write_text(
        "import sys\nsys.stdout.buffer.write(%r)\nsys.stdout.buffer.flush()\n" % nutzlast, encoding="utf-8")
    code, text, _ = bausteine.pruefe(tmp_path, [sys.executable, str(skript)], 60)
    assert code == 0
    return text


def test_gemischte_zeile_behaelt_utf8(tmp_path):
    text = _ausgabe(tmp_path, "Prüfung ".encode("utf-8") + b"\xe4\n")
    assert "Prüfung" in text and "Ã" not in text


def test_gemischte_zeilen_behalten_utf8(tmp_path):
    text = _ausgabe(tmp_path, "Prüfung\n".encode("utf-8") + b"f\xfcr\n")
    assert "Prüfung" in text and "Ã" not in text


def test_abgeschnittene_folge_am_ende(tmp_path):
    text = _ausgabe(tmp_path, "Größe Prü".encode("utf-8")[:-1])
    assert "Größe Pr" in text and "Ã" not in text


def test_lies_reines_utf8_und_leer():
    assert bausteine._lies("Größe".encode("utf-8")) == "Größe"
    assert bausteine._lies(b"") == ""
