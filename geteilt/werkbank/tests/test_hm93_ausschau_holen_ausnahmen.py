"""HM-93: holen() macht aus jedem Fehler der Antwort AusschauWeg (Exit 4), auch aus abgebrochenem Lesen und zu tiefem JSON."""
import http.client
import io

import pytest

import ausschau


class _Antwort(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_abgebrochene_antwort_ist_ausschau_weg(monkeypatch):
    class _Kaputt(_Antwort):
        def read(self, *a):
            raise http.client.IncompleteRead(b"[", 10)

    monkeypatch.setattr(ausschau.urllib.request, "urlopen", lambda *a, **k: _Kaputt())
    with pytest.raises(ausschau.AusschauWeg):
        ausschau.holen("https://huggingface.co/api/models")


def test_zu_tiefes_json_ist_ausschau_weg(monkeypatch):
    monkeypatch.setattr(ausschau.urllib.request, "urlopen",
                        lambda *a, **k: _Antwort(b"[" * 200000))
    with pytest.raises(ausschau.AusschauWeg):
        ausschau.holen("https://huggingface.co/api/models")


def test_openrouter_abgebrochene_antwort_ist_weg(monkeypatch):
    import openrouter

    class _Kaputt(_Antwort):
        def read(self, *a):
            raise http.client.IncompleteRead(b"[", 10)

    monkeypatch.setattr(openrouter.urllib.request, "urlopen", lambda *a, **k: _Kaputt())
    with pytest.raises(openrouter.OpenRouterWeg):
        openrouter._holen("/v1/key", "sk-geheim")


def test_openrouter_zu_tiefes_json_ist_weg(monkeypatch):
    import openrouter
    monkeypatch.setattr(openrouter.urllib.request, "urlopen",
                        lambda *a, **k: _Antwort(b"[" * 200000))
    with pytest.raises(openrouter.OpenRouterWeg):
        openrouter._holen("/v1/key", "sk-geheim")
