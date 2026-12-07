"""HM-90: openrouter.Sitzung prueft beim Eintritt auch das Modell (modell_da), vor jeder Anfrage; ein unbekanntes
Modell ist OpenRouterFalsch (Exit 3). Ohne Netz: holen ist eine Attrappe."""
import pytest

import openrouter

SCHLUESSEL = "sk-or-attrappe-geheim"
KONTO = {"data": {"limit": 10.0, "limit_remaining": 9.5, "usage": 0.5}}


def _holen(modelle, gefragt):
    def holen(pfad, s):
        gefragt.append(pfad)
        return KONTO if pfad == "/v1/key" else {"data": [{"id": m} for m in modelle]}
    return holen


def _toml(tmp_path, modell):
    (tmp_path / "werkbank.toml").write_text(f'[openrouter]\nmodell = "{modell}"\n', encoding="utf-8")


def test_unbekanntes_modell_ist_falsch(tmp_path):
    _toml(tmp_path, "qwen/qwen3.8-27b-gibtsnicht")
    gefragt = []
    with pytest.raises(openrouter.OpenRouterFalsch, match="gibtsnicht"):
        with openrouter.Sitzung(tmp_path, {"OPENROUTER_API_KEY": SCHLUESSEL},
                                _holen(["qwen/qwen3.8-27b"], gefragt)):
            pytest.fail("Sitzung darf nicht geoeffnet werden")
    assert "/v1/models" in gefragt


def test_bekanntes_modell_oeffnet(tmp_path):
    _toml(tmp_path, "qwen/qwen3.8-27b")
    with openrouter.Sitzung(tmp_path, {"OPENROUTER_API_KEY": SCHLUESSEL},
                            _holen(["qwen/qwen3.8-27b"], [])) as s:
        assert s.name == "openrouter/qwen/qwen3.8-27b"
