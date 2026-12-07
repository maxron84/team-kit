"""Abnahmetest Stufe 5: Datei-Check in schnitt_lesen gestaffelt."""
from pathlib import Path

import pytest

import planer


def _text(datei, neu=False, funktionen=None):
    zeilen = ["## Stufe 1 — Titel", f"{'neu' if neu else 'aendern'}: {datei}"]
    if funktionen:
        zeilen.append("funktion: " + ", ".join(funktionen))
    zeilen.append("inhalt: Inhalt")
    return "\n".join(zeilen)


def test_nicht_gestaffelt_src_name(tmp_path, monkeypatch):
    monkeypatch.setattr(planer, "_uebersicht_grenze", lambda w: False)
    stufen = planer.schnitt_lesen(_text("src/name.py", neu=True), str(tmp_path))
    assert stufen[0]["datei"] == "src/name.py"


def test_nicht_gestaffelt_unterordner(tmp_path, monkeypatch):
    monkeypatch.setattr(planer, "_uebersicht_grenze", lambda w: False)
    with pytest.raises(planer.NichtInForm) as e:
        planer.schnitt_lesen(_text("src/sub/name.py", neu=True), str(tmp_path))
    assert "Unterordner erst ab der gestaffelten Übersicht" in str(e.value)


def test_nicht_gestaffelt_kein_src_pfad(tmp_path, monkeypatch):
    monkeypatch.setattr(planer, "_uebersicht_grenze", lambda w: False)
    with pytest.raises(planer.NichtInForm) as e:
        planer.schnitt_lesen(_text("other/file.py", neu=True), str(tmp_path))
    assert "ist keine Datei src/<name>.py" in str(e.value)


def test_gestaffelt_src_name(tmp_path, monkeypatch):
    monkeypatch.setattr(planer, "_uebersicht_grenze", lambda w: True)
    stufen = planer.schnitt_lesen(_text("src/name.py", neu=True), str(tmp_path))
    assert stufen[0]["datei"] == "src/name.py"


def test_gestaffelt_unterordner_ebene(tmp_path, monkeypatch):
    monkeypatch.setattr(planer, "_uebersicht_grenze", lambda w: True)
    stufen = planer.schnitt_lesen(_text("src/sub/name.py", neu=True), str(tmp_path))
    assert stufen[0]["datei"] == "src/sub/name.py"


def test_gestaffelt_unterordner_mehrere_ebenen(tmp_path, monkeypatch):
    monkeypatch.setattr(planer, "_uebersicht_grenze", lambda w: True)
    stufen = planer.schnitt_lesen(_text("src/a/b/c/name.py", neu=True), str(tmp_path))
    assert stufen[0]["datei"] == "src/a/b/c/name.py"


def test_gestaffelt_kein_src_pfad(tmp_path, monkeypatch):
    monkeypatch.setattr(planer, "_uebersicht_grenze", lambda w: True)
    with pytest.raises(planer.NichtInForm) as e:
        planer.schnitt_lesen(_text("other/file.py", neu=True), str(tmp_path))
    assert "ist keine Datei in src/" in str(e.value)


def test_nicht_gestaffelt_unterordner_keine_existenz(tmp_path, monkeypatch):
    monkeypatch.setattr(planer, "_uebersicht_grenze", lambda w: False)
    (tmp_path / "src" / "sub").mkdir(parents=True)
    (tmp_path / "src" / "sub" / "name.py").write_text("# x")
    with pytest.raises(planer.NichtInForm) as e:
        planer.schnitt_lesen(_text("src/sub/name.py", neu=True), str(tmp_path))
    meldung = str(e.value)
    assert "Unterordner erst ab der gestaffelten Übersicht" in meldung
    assert "die Datei gibt es schon" not in meldung


def test_gestaffelt_kein_src_pfad_keine_existenz(tmp_path, monkeypatch):
    monkeypatch.setattr(planer, "_uebersicht_grenze", lambda w: True)
    (tmp_path / "other").mkdir(parents=True)
    (tmp_path / "other" / "file.py").write_text("# x")
    with pytest.raises(planer.NichtInForm) as e:
        planer.schnitt_lesen(_text("other/file.py", neu=True), str(tmp_path))
    meldung = str(e.value)
    assert "ist keine Datei in src/" in meldung
    assert "die Datei gibt es schon" not in meldung


def test_nicht_gestaffelt_aendern_unterordner_ohne_funktion(tmp_path, monkeypatch):
    monkeypatch.setattr(planer, "_uebersicht_grenze", lambda w: False)
    with pytest.raises(planer.NichtInForm) as e:
        planer.schnitt_lesen(_text("src/sub/name.py"), str(tmp_path))
    meldung = str(e.value)
    assert "Unterordner erst ab der gestaffelten Übersicht" in meldung
    assert "aendern ohne Zeile funktion" in meldung


def test_gestaffelt_aendern_kein_src_pfad_ohne_funktion(tmp_path, monkeypatch):
    monkeypatch.setattr(planer, "_uebersicht_grenze", lambda w: True)
    with pytest.raises(planer.NichtInForm) as e:
        planer.schnitt_lesen(_text("other/file.py"), str(tmp_path))
    meldung = str(e.value)
    assert "ist keine Datei in src/" in meldung
    assert "aendern ohne Zeile funktion" in meldung
