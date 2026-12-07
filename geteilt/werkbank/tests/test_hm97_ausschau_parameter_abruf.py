"""HM-97: Parameterabfrage je OpenRouter-Zeile ist gedeckelt und zwischengespeichert; kein Abruf außerhalb /api/models/<org>/<name>."""
from datetime import datetime

import pytest

import ausschau


def test_info_url_weist_punkt_segmente_und_fremdes_ab():
    for schlecht in ("../../x", "a/..", "./b", "a/./b", ".."):
        with pytest.raises(ausschau.AusschauWeg):
            ausschau.hf_info_url(schlecht)
    assert ausschau.hf_info_url("org/name-1.5").startswith(ausschau.HF + "/org/name-1.5?")


def _lauf(tmp_path, ids):
    jetzt = datetime(2026, 11, 3, 12, 0, 0)
    ts = int(jetzt.timestamp())
    daten = [{"id": f"m{i}", "hugging_face_id": h, "created": ts} for i, h in enumerate(ids)]
    urls = []

    def hol(url):
        urls.append(url)
        if url == ausschau.OPENROUTER:
            return {"data": daten}
        if "?expand" in url:
            return {"safetensors": {"total": 1_000_000_000}}
        return []

    ausschau.ausschau(tmp_path, tmp_path / "n", jetzt=jetzt, hol=hol)
    return [u for u in urls if "?expand" in u]


def test_abrufe_sind_gedeckelt(tmp_path):
    info = _lauf(tmp_path, [f"o/n{i}" for i in range(ausschau.MAX_PARAMETER_ABRUFE + 30)])
    assert len(info) == ausschau.MAX_PARAMETER_ABRUFE


def test_gleiche_kennung_wird_einmal_abgefragt(tmp_path):
    assert len(_lauf(tmp_path, ["o/n"] * 5)) == 1


def test_punkt_kennung_wird_nie_abgerufen(tmp_path):
    assert _lauf(tmp_path, ["../../x"]) == []
