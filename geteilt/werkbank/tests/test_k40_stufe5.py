import os
from pathlib import Path
from unittest.mock import MagicMock

import pytest

import bau
import wege

# K40 Nachlauf (HM-237): lies nimmt auch den Stack am Ende; die Attrappen nehmen jeden Aufruf an, vorher wie nachher grün.


@pytest.fixture
def auftrag():
    a = MagicMock()
    a.plan = "plans/test.md"
    a.stufe = 1
    a.titel = "Teststufe"
    a.aendern = []
    a.neu = []
    a.lesen = []
    a.abnahme = []
    a.funktionen = []
    return a


def test_weg_falsch_exit_abgelehnt(git_repo, monkeypatch, capsys, auftrag):
    """wege.WegFalsch → EXIT_ABGELEHNT, Meldung auf stderr, kein _ablauf, kein Protokoll."""
    monkeypatch.setattr(bau.bauauftrag, "lies", lambda *_, **__: auftrag)
    monkeypatch.setattr(bau, "_notizordner_pruefen", lambda w: None)

    def _falsche_stack(wurzel):
        raise wege.WegFalsch("Stack unbekannt: werkbank.toml fehlt")
    monkeypatch.setattr(wege, "stack", _falsche_stack)

    ablauf_genannt = []
    monkeypatch.setattr(bau, "_ablauf", lambda *a, **kw: ablauf_genannt.append(1))

    code = bau.baue_stufe("plans/test.md", 1, wurzel=str(git_repo))

    assert code == bau.EXIT_ABGELEHNT
    assert ablauf_genannt == []
    err = capsys.readouterr().err
    assert f"{bau.PROGRAMM}: bau: Stack unbekannt: werkbank.toml fehlt" in err
    notizen_ordner = Path(os.environ["WERKBANK_NOTIZEN"])
    assert not (notizen_ordner / "protokoll.md").exists()


def test_stack_wert_wird_vor_ablauf_gesetzt(git_repo, monkeypatch, auftrag):
    """wege.stack liefert 'python' → lauf.stack ist 'python' bei _ablauf-Aufruf."""
    monkeypatch.setattr(bau.bauauftrag, "lies", lambda *_, **__: auftrag)
    monkeypatch.setattr(bau, "_notizordner_pruefen", lambda w: None)
    monkeypatch.setattr(wege, "stack", lambda w: "python")

    gesammelter_lauf = []

    def _ablauf_fangen(wurzel, auftrag_arg, lauf, trocken):
        gesammelter_lauf.append(lauf)
        return bau.EXIT_OK

    monkeypatch.setattr(bau, "_ablauf", _ablauf_fangen)
    monkeypatch.setattr(bau, "_Schloss", lambda w: MagicMock())
    monkeypatch.setattr(bau, "_protokollieren", lambda *a, **kw: None)
    monkeypatch.setattr(bau, "_zusammenfassung", lambda *a, **kw: [])

    code = bau.baue_stufe("plans/test.md", 1, wurzel=str(git_repo))

    assert code == bau.EXIT_OK
    assert len(gesammelter_lauf) == 1
    assert gesammelter_lauf[0].stack == "python"


def test_stack_dart_wird_vor_ablauf_gesetzt(git_repo, monkeypatch, auftrag):
    """wege.stack liefert 'dart' → lauf.stack ist 'dart' bei _ablauf-Aufruf."""
    monkeypatch.setattr(bau.bauauftrag, "lies", lambda *_, **__: auftrag)
    monkeypatch.setattr(bau, "_notizordner_pruefen", lambda w: None)
    monkeypatch.setattr(wege, "stack", lambda w: "dart")

    gesammelter_lauf = []

    def _ablauf_fangen(wurzel, auftrag_arg, lauf, trocken):
        gesammelter_lauf.append(lauf)
        return bau.EXIT_OK

    monkeypatch.setattr(bau, "_ablauf", _ablauf_fangen)
    monkeypatch.setattr(bau, "_Schloss", lambda w: MagicMock())
    monkeypatch.setattr(bau, "_protokollieren", lambda *a, **kw: None)
    monkeypatch.setattr(bau, "_zusammenfassung", lambda *a, **kw: [])

    code = bau.baue_stufe("plans/test.md", 1, wurzel=str(git_repo))

    assert code == bau.EXIT_OK
    assert gesammelter_lauf[0].stack == "dart"


def test_stack_flutter_wird_vor_ablauf_gesetzt(git_repo, monkeypatch, auftrag):
    """wege.stack liefert 'flutter' → lauf.stack ist 'flutter' bei _ablauf-Aufruf."""
    monkeypatch.setattr(bau.bauauftrag, "lies", lambda *_, **__: auftrag)
    monkeypatch.setattr(bau, "_notizordner_pruefen", lambda w: None)
    monkeypatch.setattr(wege, "stack", lambda w: "flutter")
    monkeypatch.setattr(bau.dartteile, "vorbereitung", lambda w, tests: "")  # Welle S92: das Gerüst der App liegt

    gesammelter_lauf = []

    def _ablauf_fangen(wurzel, auftrag_arg, lauf, trocken):
        gesammelter_lauf.append(lauf)
        return bau.EXIT_OK

    monkeypatch.setattr(bau, "_ablauf", _ablauf_fangen)
    monkeypatch.setattr(bau, "_Schloss", lambda w: MagicMock())
    monkeypatch.setattr(bau, "_protokollieren", lambda *a, **kw: None)
    monkeypatch.setattr(bau, "_zusammenfassung", lambda *a, **kw: [])

    code = bau.baue_stufe("plans/test.md", 1, wurzel=str(git_repo))

    assert code == bau.EXIT_OK
    assert gesammelter_lauf[0].stack == "flutter"
