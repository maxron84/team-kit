"""Abnahme K17, Stufe 1 (BL-13, Teil 2): openrouter.py liest das Modell aus werkbank.toml (Tabelle
[openrouter]), den Schluessel aus OPENROUTER_API_KEY und baut den Zusatz je Anfrage. Fehler enden laut mit
OpenRouterFalsch, nie still bei der Vorgabe. Ohne Netz, nur unter tmp_path."""
import pytest

import openrouter


def test_konstanten():
    assert openrouter.URL == "https://openrouter.ai/api"
    assert openrouter.SCHLUESSEL_VARIABLE == "OPENROUTER_API_KEY"
    assert openrouter.VORGABE_MODELL == "qwen/qwen3.8-27b"
    assert openrouter.MINDEST_REST_USD == 1.0
    assert issubclass(openrouter.OpenRouterFalsch, Exception)
    assert issubclass(openrouter.OpenRouterWeg, Exception)


def test_einstellung_ohne_datei_und_ohne_tabelle(tmp_path):
    assert openrouter.einstellung(tmp_path) == "qwen/qwen3.8-27b"
    (tmp_path / "werkbank.toml").write_text('[wege]\nralph = "lokal"\n', encoding="utf-8")
    assert openrouter.einstellung(tmp_path) == "qwen/qwen3.8-27b"


@pytest.mark.parametrize("modell", ["anthropic/claude-sonnet-5.5", "qwen/qwen3.8-27b", "openai/gpt-oss-20b:free"])
def test_einstellung_aus_der_datei(tmp_path, modell):
    (tmp_path / "werkbank.toml").write_text(
        f'[wege]\nralph = "lokal"\n\n[openrouter]\nmodell = "{modell}"\n', encoding="utf-8")
    assert openrouter.einstellung(tmp_path) == modell


def test_einstellung_mit_bom(tmp_path):
    (tmp_path / "werkbank.toml").write_bytes(b'\xef\xbb\xbf[openrouter]\nmodell = "qwen/qwen3.8-27b"\n')
    assert openrouter.einstellung(tmp_path) == "qwen/qwen3.8-27b"


@pytest.mark.parametrize("inhalt", [b'[openrouter]\nmodell = ""\n', b'[openrouter]\nmodell = 27\n',
                                    b'[openrouter]\nmodell = "qwen3.8-27b"\n', b'[openrouter]\n',
                                    b'openrouter = "qwen/qwen3.8-27b"\n', b'[openrouter\n',
                                    b'[openrouter]\nmodell = "q\xe4/x"\n'])
def test_einstellung_falsch_ist_laut(tmp_path, inhalt):
    (tmp_path / "werkbank.toml").write_bytes(inhalt)
    with pytest.raises(openrouter.OpenRouterFalsch):
        openrouter.einstellung(tmp_path)


def test_einstellung_als_ordner_ist_laut(tmp_path):
    (tmp_path / "werkbank.toml").mkdir()
    with pytest.raises(openrouter.OpenRouterFalsch):
        openrouter.einstellung(tmp_path)


def test_schluessel(monkeypatch):
    assert openrouter.schluessel({"OPENROUTER_API_KEY": "  sk-or-test  "}) == "sk-or-test"
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-umgebung")
    assert openrouter.schluessel() == "sk-or-umgebung"


@pytest.mark.parametrize("umgebung", [{}, {"OPENROUTER_API_KEY": ""}, {"OPENROUTER_API_KEY": "   "}])
def test_ohne_schluessel_laut(umgebung):
    with pytest.raises(openrouter.OpenRouterFalsch) as e:
        openrouter.schluessel(umgebung)
    assert "OPENROUTER_API_KEY" in str(e.value)


def test_zusatz():
    assert openrouter.zusatz("medium") == {"provider": {"data_collection": "deny", "zdr": True},
                                           "reasoning": {"effort": "medium"}}
    assert openrouter.zusatz("low")["reasoning"] == {"effort": "low"}
    erster = openrouter.zusatz("low")
    erster["provider"]["zdr"] = False
    assert openrouter.zusatz("low")["provider"]["zdr"] is True
