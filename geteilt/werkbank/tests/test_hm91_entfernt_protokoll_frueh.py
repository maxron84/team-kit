"""HM-91: scheitert `bau --entfernt` beim Eintritt der Sitzung (Exit 3/4), nennt die Protokollzeile den
entfernten Weg (openrouter/...), nicht das lokale Modell, das nie geladen wurde. Ohne Netz: Attrappen."""
import json
import os
import subprocess

import pytest

import bau
import openrouter
from test_bl13_bau_entfernt_lauf import _Lokal, _git, _projekt


class _Frueh:
    def __init__(self, wurzel, *args, **kwargs):
        pass

    def __enter__(self):
        raise self.fehler

    def __exit__(self, *args):
        return False


def _zeilen():
    pfad = os.path.join(os.environ["WERKBANK_NOTIZEN"], "protokoll.jsonl")
    with open(pfad, encoding="utf-8") as f:
        return [json.loads(z) for z in f if z.strip()]


@pytest.mark.parametrize("fehler,code", [(openrouter.OpenRouterFalsch("Rest 0.50"), 3),
                                         (openrouter.OpenRouterWeg("weg"), 4)])
def test_frueher_fehler_nennt_openrouter(git_repo, monkeypatch, fehler, code):
    _projekt(git_repo, monkeypatch)
    sitzung = type("S", (_Frueh,), {"fehler": fehler})
    monkeypatch.setattr(bau.lmsteuerung, "Sitzung", _Lokal)
    monkeypatch.setattr(bau.openrouter, "Sitzung", sitzung)
    assert bau.baue_stufe("plans/plan.md", 1, wurzel=git_repo, entfernt=True) == code
    zeile = _zeilen()[-1]
    assert zeile["modell"].startswith("openrouter/"), zeile
