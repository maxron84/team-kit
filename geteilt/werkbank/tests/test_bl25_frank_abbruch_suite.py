"""Abnahme K30, Stufe 4 (Lücke aus K29): Bricht die volle Suite nach Franks Fix ab (Strg+C), nimmt _behebe den Fix
zurück und gibt den Abbruch weiter; Status und CHANGELOG bleiben. Testschreiber und bau als Attrappen, unter
tmp_path."""
import pytest

import bau
import bausteine
import frank
from test_bl25_frank_behebe import GUT, LOG, RECHNER, _bau, _git, _status, projekt  # noqa: F401

AUFTRAG = "docs(frank): HM-7 Auftrag und Reproducer-Test für Frank lokal"


def test_strg_c_in_der_suite_nimmt_den_fix_zurueck(projekt, monkeypatch):
    monkeypatch.setattr(bau, "baue_stufe", _bau(GUT))
    gesehen = []

    def abbruch(wurzel):
        gesehen.append(_git(wurzel, "log", "-1", "--format=%s").strip())
        raise KeyboardInterrupt

    monkeypatch.setattr(bausteine, "smoke_test", abbruch)
    with pytest.raises(KeyboardInterrupt):
        frank._behebe(projekt, "HM-7")
    assert gesehen == ["fix(uat): `rechner`: add zieht ab (HM-7)"]
    assert _git(projekt, "log", "-1", "--format=%s").strip() == AUFTRAG
    assert (projekt / "src/rechner.py").read_text(encoding="utf-8") == RECHNER
    assert _status(projekt, "HM-7") == "an Frank übergeben"
    assert (projekt / "CHANGELOG.md").read_text(encoding="utf-8") == LOG
    assert bausteine.unsauber(projekt) == []
