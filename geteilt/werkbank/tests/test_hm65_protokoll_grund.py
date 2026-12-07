"""HM-65: Die Protokollzeile art abschluss trägt bei Fehlern einen grund; nicht erhobene Zahlen sind None."""
import sys
from contextlib import contextmanager
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import abschluss  # noqa: E402
import bauauftrag  # noqa: E402
import lmsteuerung  # noqa: E402
import protokoll  # noqa: E402
from modellwahl import MODELL_TURBO  # noqa: E402


class _Sitzung:
    def __init__(self, url=None, fehler=None):
        self._fehler = fehler

    def __enter__(self):
        if self._fehler:
            raise self._fehler
        return self

    def __exit__(self, *a):
        return False

    def modell(self, name):
        return 1.5


def _vorbereiten(monkeypatch, tmp_path, sitzung_fehler=None, menschen=None):
    monkeypatch.setattr(abschluss, "anfrage_lokal", lambda *a: "anfrage")
    monkeypatch.setattr(bauauftrag, "modell_fuer", lambda a: MODELL_TURBO)
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path))
    monkeypatch.setattr(lmsteuerung, "Sitzung", lambda url=None: _Sitzung(url, sitzung_fehler))
    if menschen:
        monkeypatch.setattr(abschluss, "menschen", menschen)


def test_formfehler_steht_als_grund_im_protokoll(monkeypatch, tmp_path):
    def menschen(url, modell, anfrage, belege=None):
        return {"text": None, "fehler": ["Sätze: 2"], "versuche": 3, "prompt_token": 10,
                "ausgabe_token": 5, "denk_token": 1, "einlesen_s": 0.1, "erzeugen_s": 0.2}
    _vorbereiten(monkeypatch, tmp_path, menschen=menschen)
    assert abschluss.lokal_lauf(Path("."), "plan.md", {})["code"] == 6
    zeile = protokoll.lies(tmp_path)[-1]
    assert zeile["exit"] == 6
    assert "Sätze" in zeile["grund"]


def test_lm_studio_fehler_grund_und_keine_leeren_zahlen(monkeypatch, tmp_path):
    _vorbereiten(monkeypatch, tmp_path, sitzung_fehler=lmsteuerung.LmStudioFehler("weg"))
    assert abschluss.lokal_lauf(Path("."), "plan.md", {})["code"] == 4
    zeile = protokoll.lies(tmp_path)[-1]
    assert "weg" in zeile["grund"]
    for feld in ("versuch", "prompt_token", "ausgabe_token", "denk_token", "einlesen_s", "erzeugen_s"):
        assert zeile[feld] is None, feld


def test_erfolg_hat_keinen_grund(monkeypatch, tmp_path):
    def menschen(url, modell, anfrage, belege=None):
        return {"text": "ok", "fehler": [], "versuche": 1, "prompt_token": 1,
                "ausgabe_token": 1, "denk_token": 0, "einlesen_s": 0.1, "erzeugen_s": 0.1}
    _vorbereiten(monkeypatch, tmp_path, menschen=menschen)
    assert abschluss.lokal_lauf(Path("."), "plan.md", {})["code"] == 0
    assert protokoll.lies(tmp_path)[-1]["grund"] is None
