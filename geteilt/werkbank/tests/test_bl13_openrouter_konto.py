"""Abnahme K17, Stufe 2 (BL-13, Teil 2): openrouter.py fragt Limit, Rest und Verbrauch des Schluessels ab,
prueft das Modell und oeffnet eine Sitzung wie lmsteuerung.Sitzung, nur ohne LM Studio. Kein Limit, zu
wenig Rest oder ein abgelehnter Schluessel sind OpenRouterFalsch, kein Netz ist OpenRouterWeg. Der
Schluessel steht in keiner Meldung. Ohne Netz: urlopen und holen sind Attrappen."""
import io
import json
import urllib.error

import pytest

import openrouter

SCHLUESSEL = "sk-or-attrappe-geheim"


def _konto(limit=10.0, rest=9.5, verbrauch=0.5):
    return {"data": {"label": "team", "limit": limit, "limit_remaining": rest, "usage": verbrauch}}


class _Antwort(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def test_holen_fragt_mit_schluessel(monkeypatch):
    gesehen = []

    def urlopen(anfrage, timeout=None):
        gesehen.append((anfrage.full_url, anfrage.get_header("Authorization"), anfrage.get_method()))
        return _Antwort(json.dumps(_konto()).encode("utf-8"))

    monkeypatch.setattr(openrouter.urllib.request, "urlopen", urlopen)
    assert openrouter._holen("/v1/key", SCHLUESSEL) == _konto()
    assert gesehen == [("https://openrouter.ai/api/v1/key", "Bearer " + SCHLUESSEL, "GET")]


@pytest.mark.parametrize("code,art", [(401, openrouter.OpenRouterFalsch), (402, openrouter.OpenRouterFalsch),
                                      (403, openrouter.OpenRouterFalsch), (429, openrouter.OpenRouterWeg),
                                      (500, openrouter.OpenRouterWeg)])
def test_holen_http_fehler(monkeypatch, code, art):
    def urlopen(anfrage, timeout=None):
        raise urllib.error.HTTPError(anfrage.full_url, code, "fehler", {}, io.BytesIO(b"{}"))

    monkeypatch.setattr(openrouter.urllib.request, "urlopen", urlopen)
    with pytest.raises(art) as e:
        openrouter._holen("/v1/key", SCHLUESSEL)
    assert str(code) in str(e.value) and SCHLUESSEL not in str(e.value)


def test_holen_ohne_netz_und_ohne_json(monkeypatch):
    def weg(anfrage, timeout=None):
        raise urllib.error.URLError("keine Verbindung")

    monkeypatch.setattr(openrouter.urllib.request, "urlopen", weg)
    with pytest.raises(openrouter.OpenRouterWeg):
        openrouter._holen("/v1/key", SCHLUESSEL)
    monkeypatch.setattr(openrouter.urllib.request, "urlopen", lambda anfrage, timeout=None: _Antwort(b"kein json"))
    with pytest.raises(openrouter.OpenRouterWeg):
        openrouter._holen("/v1/key", SCHLUESSEL)


def test_konto():
    gefragt = []
    assert openrouter.konto(SCHLUESSEL, lambda pfad, s: gefragt.append((pfad, s)) or _konto()) == (10.0, 9.5, 0.5)
    assert gefragt == [("/v1/key", SCHLUESSEL)]
    assert openrouter.konto(SCHLUESSEL, lambda pfad, s: _konto(5, 1, 4)) == (5.0, 1.0, 4.0)
    assert openrouter.konto(SCHLUESSEL, lambda pfad, s: {"data": {"limit": 2, "limit_remaining": 2}}) == (2.0, 2.0, 0.0)


@pytest.mark.parametrize("antwort", [_konto(limit=None, rest=None), _konto(rest=0.99), _konto(rest=None),
                                     _konto(rest=-1.0), _konto(rest="9.5"), _konto(limit=True), {"data": {}}, {},
                                     [], {"data": [1]}])
def test_konto_ohne_limit_oder_rest_ist_laut(antwort):
    with pytest.raises(openrouter.OpenRouterFalsch):
        openrouter.konto(SCHLUESSEL, lambda pfad, s: antwort)


def test_modell_da():
    liste = {"data": [{"id": "anthropic/claude-sonnet-5.5"}, {"id": "qwen/qwen3.8-27b"}]}
    gefragt = []
    assert openrouter.modell_da("qwen/qwen3.8-27b", SCHLUESSEL, lambda pfad, s: gefragt.append(pfad) or liste) is None
    assert gefragt == ["/v1/models"]
    for antwort in (liste, {"data": "kaputt"}, {"data": ["qwen/qwen9-1b"]}, []):
        with pytest.raises(openrouter.OpenRouterFalsch):
            openrouter.modell_da("qwen/qwen9-1b", SCHLUESSEL, lambda pfad, s, a=antwort: a)


def test_sitzung(tmp_path, capsys):
    (tmp_path / "werkbank.toml").write_text('[openrouter]\nmodell = "anthropic/claude-sonnet-5.5"\n', encoding="utf-8")
    def holen(pfad, s):
        return _konto() if pfad == "/v1/key" else {"data": [{"id": "anthropic/claude-sonnet-5.5"}]}

    with openrouter.Sitzung(tmp_path, {"OPENROUTER_API_KEY": SCHLUESSEL}, holen) as sitzung:
        assert (sitzung.url, sitzung.schluessel) == ("https://openrouter.ai/api", SCHLUESSEL)
        assert (sitzung.modell_id, sitzung.name) == ("anthropic/claude-sonnet-5.5",
                                                     "openrouter/anthropic/claude-sonnet-5.5")
        assert sitzung.rest_usd == 9.5
        assert sitzung.modell("lokal/qwen3.8-27b-gsq-rco-64k") == 0.0
    fehler = capsys.readouterr().err
    assert "[openrouter] modell=anthropic/claude-sonnet-5.5 rest=9.50 USD" in fehler
    assert SCHLUESSEL not in fehler


@pytest.mark.parametrize("umgebung,antwort", [({}, _konto()), ({"OPENROUTER_API_KEY": SCHLUESSEL}, _konto(rest=0.5)),
                                              ({"OPENROUTER_API_KEY": SCHLUESSEL}, _konto(limit=None))])
def test_sitzung_ohne_schluessel_limit_oder_rest(tmp_path, umgebung, antwort):
    with pytest.raises(openrouter.OpenRouterFalsch):
        with openrouter.Sitzung(tmp_path, umgebung, lambda pfad, s: antwort):
            pass
