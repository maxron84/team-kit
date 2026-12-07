"""Abnahme K18, Stufe 1 (BL-8): ausschau.py liest tage und je_suche aus werkbank.toml (Tabelle [ausschau]),
Fehler laut (Exit 3); holen fragt ohne Schluessel und meldet jeden Fehler als AusschauWeg (Exit 4). Ohne Netz."""
import urllib.error

import pytest

import ausschau


def test_vorgabe_ohne_datei_und_ohne_tabelle(tmp_path):
    assert ausschau.einstellung(tmp_path) == {"tage": 30, "je_suche": 30}
    (tmp_path / "werkbank.toml").write_text('[wege]\nralph = "lokal"\n', encoding="utf-8")
    assert ausschau.einstellung(tmp_path) == {"tage": 30, "je_suche": 30}


def test_werte_aus_der_tabelle(tmp_path):
    (tmp_path / "werkbank.toml").write_text("[ausschau]\ntage = 7\n", encoding="utf-8")
    assert ausschau.einstellung(tmp_path) == {"tage": 7, "je_suche": 30}
    (tmp_path / "werkbank.toml").write_text("[ausschau]\ntage = 365\nje_suche = 1\n", encoding="utf-8")
    assert ausschau.einstellung(tmp_path) == {"tage": 365, "je_suche": 1}


@pytest.mark.parametrize("inhalt", [
    "[ausschau]\ntage = 0\n", "[ausschau]\ntage = 366\n", "[ausschau]\nje_suche = 101\n",
    "[ausschau]\ntage = true\n", "[ausschau]\ntage = 7.5\n", '[ausschau]\ntage = "7"\n',
    "[ausschau]\nquellen = 3\n", "ausschau = 3\n", "[ausschau\n",
])
def test_falsche_werte_laut(tmp_path, inhalt):
    (tmp_path / "werkbank.toml").write_text(inhalt, encoding="utf-8")
    with pytest.raises(ausschau.AusschauFalsch) as e:
        ausschau.einstellung(tmp_path)
    assert str(e.value).startswith("werkbank.toml")


def test_ordner_statt_datei(tmp_path):
    (tmp_path / "werkbank.toml").mkdir()
    with pytest.raises(ausschau.AusschauFalsch):
        ausschau.einstellung(tmp_path)


def test_ganz_und_datum():
    werte = (0, 5, -1, True, 2.0, float("nan"), "5", None)
    assert [ausschau._ganz(w) for w in werte] == [0, 5, None, None, None, None, None, None]
    assert str(ausschau._datum("2026-10-26T21:50:25.000Z")) == "2026-10-26"
    assert [ausschau._datum(w) for w in (None, 5, "gestern")] == [None, None, None]


def test_holen_meldet_fehler_laut(monkeypatch):
    def http(anfrage, timeout):
        raise urllib.error.HTTPError(anfrage.full_url, 429, "zu viele", {}, None)

    monkeypatch.setattr(ausschau.urllib.request, "urlopen", http)
    with pytest.raises(ausschau.AusschauWeg) as e:
        ausschau.holen("https://huggingface.co/api/models")
    assert "HTTP 429" in str(e.value)

    def weg(anfrage, timeout):
        raise urllib.error.URLError("kein Netz")

    monkeypatch.setattr(ausschau.urllib.request, "urlopen", weg)
    with pytest.raises(ausschau.AusschauWeg):
        ausschau.holen("https://openrouter.ai/api/v1/models")


def test_holen_ohne_schluessel(monkeypatch):
    gesehen = []

    class Antwort:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return b'{"data": []}'

    def offen(anfrage, timeout):
        gesehen.append(anfrage)
        return Antwort()

    monkeypatch.setattr(ausschau.urllib.request, "urlopen", offen)
    assert ausschau.holen("https://openrouter.ai/api/v1/models") == {"data": []}
    assert gesehen[0].get_method() == "GET"
    assert not gesehen[0].has_header("Authorization")
