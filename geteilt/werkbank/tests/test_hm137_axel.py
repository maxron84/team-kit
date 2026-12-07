"""Reproducer HM-137: axel._teile verwirft Antworten nicht in Form (Exit 7 statt Exit 6)."""
from types import SimpleNamespace

import axel


def _erg(text):
    return SimpleNamespace(text=text, einlesen_s=1.0, erzeugen_s=2.0, prompt_token=100, ausgabe_token=50, denk_token=10)


def test_teile_liefert_erste_antwort_ohne_form(monkeypatch, tmp_path):
    """Kein Teil liefert eine Akte in Form, aber beide liefern eine Antwort:
    _teile gibt die erste Antwort mit leerem Grund zurück (nicht None)."""
    runden = [[(_erg("Keine Ahnung."), "", 1.0)], [(_erg("Auch nicht."), "", 1.0)]]
    idx = [0]

    def suche(url, modell, text):
        r = runden[idx[0]]
        idx[0] += 1
        return r

    monkeypatch.setattr(axel.sweep, "suche", suche)

    notizen = tmp_path / "n"
    erg, grund = axel._teile("u", "m", ["T1", "T2"], notizen, "plans/frank/hm-7.md", "x")
    assert erg is not None and erg.text == "Keine Ahnung." and grund == ""
