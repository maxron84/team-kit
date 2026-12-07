import ast
from pathlib import Path

import pytest

import planer


def test_uebersicht_flach_wenn_unter_grenze(tmp_path, monkeypatch):
    """_uebersicht_grenze False → flache Übersicht aus _uebersicht_flach."""
    monkeypatch.setattr(planer, "_uebersicht_grenze", lambda w: False)

    src = tmp_path / "src"
    src.mkdir()
    (src / "a.py").write_text(
        '"""Alpha."""\n\ndef f(x, y):\n    return x + y\n\nclass K:\n    pass\n\nN = 1\n',
        encoding="utf-8",
    )

    ergebnis = planer.uebersicht(tmp_path)
    assert "src/a.py: Alpha." in ergebnis
    assert "  def f(x, y)" in ergebnis
    assert "  class K" in ergebnis
    assert "  N" in ergebnis
    assert ergebnis.endswith("\n")


def test_uebersicht_gestaffelt_ordnerzeilen(tmp_path, monkeypatch):
    """_uebersicht_grenze True, keine genannten Ordner → nur Ordnerzeilen, sortiert."""
    monkeypatch.setattr(planer, "_uebersicht_grenze", lambda w: True)
    monkeypatch.setattr(planer, "_genannte_ordner", lambda text: [])

    src = tmp_path / "src"
    (src / "zeta").mkdir(parents=True)
    (src / "zeta" / "z.py").write_text('"""Z."""\n', encoding="utf-8")
    (src / "alpha").mkdir(parents=True)
    (src / "alpha" / "a.py").write_text('"""A."""\n', encoding="utf-8")
    (src / "alpha" / "b.py").write_text('"""B."""\n', encoding="utf-8")

    ergebnis = planer.uebersicht(tmp_path, text="")
    zeilen = ergebnis.strip().split("\n")
    assert zeilen[0] == "src/alpha/ (2 Module)"
    assert zeilen[1] == "src/zeta/ (1 Module)"
    assert len(zeilen) == 2
    assert ergebnis.endswith("\n")


def test_uebersicht_gestaffelt_detail_zeilen(tmp_path, monkeypatch):
    """Genannte Ordner liefern Detailzeilen im Format der flachen Übersicht."""
    monkeypatch.setattr(planer, "_uebersicht_grenze", lambda w: True)
    monkeypatch.setattr(planer, "_genannte_ordner", lambda text: ["src/alpha"])

    src = tmp_path / "src"
    (src / "alpha").mkdir(parents=True)
    (src / "alpha" / "a.py").write_text(
        '"""Alpha Modul."""\n\ndef funk(x, y):\n    """Doku."""\n    return x\n\n\nclass Kl:\n    """Kl."""\n\n\nWERT = 42\n',
        encoding="utf-8",
    )
    (src / "beta").mkdir(parents=True)
    (src / "beta" / "b.py").write_text('"""Beta."""\n', encoding="utf-8")

    ergebnis = planer.uebersicht(tmp_path, text="irgendwas")
    zeilen = ergebnis.strip().split("\n")

    assert "src/alpha/ (1 Module)" in zeilen
    assert "src/beta/ (1 Module)" in zeilen
    assert "src/alpha/a.py: Alpha Modul." in zeilen
    assert "  def funk(x, y)" in zeilen
    assert "  class Kl" in zeilen
    assert "  WERT" in zeilen
    assert "src/beta/b.py:" not in ergebnis


def test_uebersicht_gestaffelt_sortierung_detaillierter_ordner(tmp_path, monkeypatch):
    """Genannte Ordner werden sortiert ausgegeben."""
    monkeypatch.setattr(planer, "_uebersicht_grenze", lambda w: True)
    monkeypatch.setattr(planer, "_genannte_ordner", lambda text: ["src/zeta", "src/alpha"])

    src = tmp_path / "src"
    (src / "zeta").mkdir(parents=True)
    (src / "zeta" / "z.py").write_text('"""Z."""\n', encoding="utf-8")
    (src / "alpha").mkdir(parents=True)
    (src / "alpha" / "a.py").write_text('"""A."""\n', encoding="utf-8")

    ergebnis = planer.uebersicht(tmp_path, text="x")
    zeilen = ergebnis.strip().split("\n")

    idx_alpha = zeilen.index("src/alpha/a.py: A.")
    idx_zeta = zeilen.index("src/zeta/z.py: Z.")
    assert idx_alpha < idx_zeta


def test_uebersicht_gestaffelt_nicht_lesbar(tmp_path, monkeypatch):
    """Ein .py-File, das nicht als Python parsebar ist, steht mit (nicht lesbar)."""
    monkeypatch.setattr(planer, "_uebersicht_grenze", lambda w: True)
    monkeypatch.setattr(planer, "_genannte_ordner", lambda text: ["src/alpha"])

    src = tmp_path / "src"
    (src / "alpha").mkdir(parents=True)
    (src / "alpha" / "kaputt.py").write_text("def broken(:\n", encoding="utf-8")

    ergebnis = planer.uebersicht(tmp_path, text="x")
    assert "src/alpha/kaputt.py (nicht lesbar)" in ergebnis


def test_uebersicht_gestaffelt_ordner_ohne_pyy_dateien(tmp_path, monkeypatch):
    """Ein Ordner ohne .py-Dateien direkt in ihm erscheint nicht in der Übersicht."""
    monkeypatch.setattr(planer, "_uebersicht_grenze", lambda w: True)
    monkeypatch.setattr(planer, "_genannte_ordner", lambda text: ["src/leer", "src/alpha"])

    src = tmp_path / "src"
    (src / "leer").mkdir(parents=True)
    (src / "leer" / "tiefer").mkdir()
    (src / "leer" / "tiefer" / "x.py").write_text('"""Tief."""\n', encoding="utf-8")
    (src / "alpha").mkdir(parents=True)
    (src / "alpha" / "a.py").write_text('"""A."""\n', encoding="utf-8")

    ergebnis = planer.uebersicht(tmp_path, text="x")
    zeilen = ergebnis.strip().split("\n")
    assert not any(z.startswith("src/leer/ ") for z in zeilen)
    assert "src/alpha/ (1 Module)" in zeilen
    assert "src/alpha/a.py: A." in zeilen


def test_uebersicht_text_wird_an_genannte_ordner_weitergegeben(tmp_path, monkeypatch):
    """Der Parameter text wird an _genannte_ordner übergeben."""
    monkeypatch.setattr(planer, "_uebersicht_grenze", lambda w: True)

    aufgerufen_mit = []

    def spion(text):
        aufgerufen_mit.append(text)
        return []

    monkeypatch.setattr(planer, "_genannte_ordner", spion)

    src = tmp_path / "src"
    src.mkdir()
    (src / "a.py").write_text('"""A."""\n', encoding="utf-8")

    planer.uebersicht(tmp_path, text="mein text")
    assert aufgerufen_mit == ["mein text"]


def test_uebersicht_dateien_direkt_in_src(tmp_path, monkeypatch):
    """Dateien direkt in src/ zählen als Ordner 'src'."""
    monkeypatch.setattr(planer, "_uebersicht_grenze", lambda w: True)
    monkeypatch.setattr(planer, "_genannte_ordner", lambda text: ["src"])

    src = tmp_path / "src"
    src.mkdir()
    (src / "a.py").write_text('"""A."""\n', encoding="utf-8")
    (src / "b.py").write_text('"""B."""\n', encoding="utf-8")

    ergebnis = planer.uebersicht(tmp_path, text="src")
    zeilen = ergebnis.strip().split("\n")
    assert "src/ (2 Module)" in zeilen
    assert "src/a.py: A." in zeilen
    assert "src/b.py: B." in zeilen
