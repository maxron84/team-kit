"""Abnahmetests: Stufe 1 — Stack aus werkbank.toml lesen (K40)."""
from pathlib import Path

import pytest

from wege import WegFalsch, stack


def test_stack_keine_datei(tmp_path):
    """Ohne werkbank.toml liefert stack 'python'."""
    assert stack(tmp_path) == "python"


def test_stack_keine_tabelle(tmp_path):
    """Ohne Tabelle [techstack] liefert stack 'python'."""
    (tmp_path / "werkbank.toml").write_text(
        '[wege]\nralph = "lokal"\n', encoding="utf-8"
    )
    assert stack(tmp_path) == "python"


def test_stack_kein_schluessel(tmp_path):
    """Ohne Schlüssel stack in [techstack] liefert stack 'python'."""
    (tmp_path / "werkbank.toml").write_text(
        '[techstack]\nsprache = "python"\n', encoding="utf-8"
    )
    assert stack(tmp_path) == "python"


def test_stack_dart(tmp_path):
    """Wert dart wird geliefert."""
    (tmp_path / "werkbank.toml").write_text(
        '[techstack]\nstack = "dart"\n', encoding="utf-8"
    )
    assert stack(tmp_path) == "dart"


def test_stack_flutter(tmp_path):
    """Wert flutter wird geliefert."""
    (tmp_path / "werkbank.toml").write_text(
        '[techstack]\nstack = "flutter"\n', encoding="utf-8"
    )
    assert stack(tmp_path) == "flutter"


def test_stack_andere_wert(tmp_path):
    """Jeder andere Wert als dart/flutter wirft WegFalsch."""
    (tmp_path / "werkbank.toml").write_text(
        '[techstack]\nstack = "rust"\n', encoding="utf-8"
    )
    with pytest.raises(WegFalsch):
        stack(tmp_path)


def test_stack_ungueltiges_toml(tmp_path):
    """Kein gültiges TOML wird mit WegFalsch abgelehnt."""
    (tmp_path / "werkbank.toml").write_text(
        "=== das ist kein toml ===\n", encoding="utf-8"
    )
    with pytest.raises(WegFalsch):
        stack(tmp_path)
