"""Reproducer HM-239: Zwei Sicherungen von bau gelten bei dart wie bei python. (1) Nach grüner Abnahme laufen
die Tests der geänderten Dateien, je lib/<stamm>.dart die Datei test/<stamm>_test.dart, wenn sie da ist, dazu jede
geänderte Testdatei unter test/; sie laufen im Projektordner mit dart test wie die Abnahme, und rot ist
ein gescheiterter Versuch (_Gescheitert, danach beginnt der nächste). (2) Einen Auftrag mit funktion lehnt baue_stufe
bei dart ab, bevor ein Modell lädt, mit Exit 2. Projekt unter tmp_path wie die Aufgabe dauer des
Prüfstands; Modell, Abnahme, Testlauf und Ablauf sind Attrappen, ohne dart. Bis Welle S91 galt all das auch für flutter;
seit S92 hat Flutter eine eigene Brücke, Tests in pytest und die Teile einer Datei (Kit-BL-396)."""
import inspect
from pathlib import Path
from types import SimpleNamespace

import pytest

import aenderung
import bau
import bauauftrag
import bausteine
from modellwahl import MODELL_TURBO

# Vom Finder geschrieben (Entscheid des Owners 2026-11-30); rot bis zum Fix, Frank nimmt die Marke beim Auftrag ab.

PLAN = "plans/echt.md"
ABNAHME = "test/bau_dauer_test.dart"
ROT = {"code": 1, "gesammelt": 1, "sammelfehler": False}
GRUEN = {"code": 0, "ausgabe": "All tests passed!", "gesammelt": 1, "bestanden": 1, "gescheitert": 0, "fehler": 0,
         "uebersprungen": 0, "sammelfehler": False, "an_sich": []}


def _projekt(wurzel):
    """Wie das Grundprojekt mit der Aufgabe dauer: lib/zusammenfassung.dart hat einen Test, lib/dauer.dart (neu) nicht."""
    for pfad in ("lib/zusammenfassung.dart", "lib/dauer.dart", "test/zusammenfassung_test.dart",
                 "test/protokoll_test.dart", ABNAHME):
        (wurzel / pfad).parent.mkdir(parents=True, exist_ok=True)
        (wurzel / pfad).write_text("void main() {}\n", encoding="utf-8")


def _stack_am_ende():
    """Zusage: Ein neuer Parameter von _tests_der_aenderung steht am Ende, mit Vorgabe python."""
    parameter = list(inspect.signature(bau._tests_der_aenderung).parameters.values())
    assert len(parameter) == 3 and parameter[-1].default == "python", (
        "_tests_der_aenderung braucht einen neuen letzten Parameter für den Stack mit Vorgabe python, heute: "
        f"_tests_der_aenderung{inspect.signature(bau._tests_der_aenderung)}")


@pytest.mark.parametrize("stack", ["dart"])
def test_tests_der_geaenderten_dart_dateien(tmp_path, stack):
    _stack_am_ende()
    _projekt(tmp_path)
    assert bau._tests_der_aenderung(tmp_path, ["lib/zusammenfassung.dart", "lib/dauer.dart"], stack) == [
        "test/zusammenfassung_test.dart"]
    assert bau._tests_der_aenderung(tmp_path, ["lib/dauer.dart", "test/protokoll_test.dart"], stack) == [
        "test/protokoll_test.dart"]


def test_python_bleibt_wie_bisher(tmp_path):
    _stack_am_ende()
    for pfad in ("src/rechnen.py", "tests/test_rechnen.py"):
        (tmp_path / pfad).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / pfad).write_text("\n", encoding="utf-8")
    for stack in ((), ("python",)):
        assert bau._tests_der_aenderung(tmp_path, ["src/rechnen.py"], *stack) == ["tests/test_rechnen.py"]


@pytest.mark.parametrize("stack", ["dart"])
def test_rote_tests_der_aenderung_sind_ein_gescheiterter_versuch(tmp_path, monkeypatch, stack):
    _projekt(tmp_path)
    laeufe = []

    def abnahme(wurzel, ziele, frist_s=None, stack="python"):
        if list(ziele) == [ABNAHME]:
            return dict(GRUEN)
        laeufe.append(("abnahme", Path(wurzel), list(ziele), stack))
        return dict(GRUEN, code=1, bestanden=0, gescheitert=1, ausgabe="Some tests failed.")

    def pruefe(ort, befehl, *_, **__):
        laeufe.append(("pruefe", Path(ort), [str(teil) for teil in befehl]))
        return 1, "Some tests failed.", 0.1

    monkeypatch.setattr(bausteine, "abnahme", abnahme)
    monkeypatch.setattr(bausteine, "pruefe", pruefe)
    monkeypatch.setattr(bau.lmrest, "auftrag",
                        lambda *a, **k: SimpleNamespace(text="", ausgabe_token=1, stopgrund="stop"))
    monkeypatch.setattr(aenderung, "lies", lambda antwort: [])
    monkeypatch.setattr(aenderung, "wende_an", lambda *a, **k: None)
    lauf = SimpleNamespace(
        wurzel=tmp_path, aendern=["lib/zusammenfassung.dart"], neu=["lib/dauer.dart"], ziele=[ABNAHME], stack=stack,
        diff=lambda: "", modell=MODELL_TURBO, modelle=[MODELL_TURBO], stand=aenderung.Stand(),
        auftrag=SimpleNamespace(funktionen=[]),
        fremd_bewegt=lambda: pytest.fail("Abnahme grün, aber die Tests der geänderten Dateien liefen nicht: der "
                                         "Versuch kam bis vor den Commit"))
    with pytest.raises(bau._Gescheitert) as fehler:
        bau._versuch(lauf, bau._Versuch(1, None), "t", ROT, "u")
    assert str(fehler.value).startswith(
        "Versuch 1: Abnahme grün, aber die Tests der geänderten Dateien sind rot (Code 1)")
    im_projektordner = [lauf_ for lauf_ in laeufe if lauf_[1] == tmp_path and (
        (lauf_[0] == "abnahme" and "test/zusammenfassung_test.dart" in lauf_[2] and lauf_[3] == stack)
        or (lauf_[0] == "pruefe" and Path(lauf_[2][0]).stem == stack and lauf_[2][1:2] == ["test"]
            and "test/zusammenfassung_test.dart" in lauf_[2]))]
    assert im_projektordner, f"die Tests der geänderten Dateien laufen im Projektordner mit {stack} test: {laeufe}"


@pytest.mark.parametrize("stack", ["dart"])
def test_funktion_bei_dart_abgelehnt(git_repo, monkeypatch, capsys, stack):
    """Ein Zaun, den bau nicht prüfen kann, schweigt nicht; bei python geht derselbe Auftrag weiter wie bisher."""
    auftrag = bauauftrag.Bauauftrag(
        plan=PLAN, stufe=1, titel="Lesbare Dauer", aufgabe="", aendern=["lib/zusammenfassung.dart"],
        neu=["lib/dauer.dart"], abnahme=[bauauftrag.Abnahme(ABNAHME, f"plans/echt/stufe-1/{ABNAHME}")],
        funktionen=["zusammenfassung"])
    monkeypatch.setattr(bauauftrag, "lies", lambda *_, **__: auftrag)
    beim_ablauf = []

    def ablauf(wurzel, auftrag_, lauf, trocken):
        beim_ablauf.append(lauf.stack)
        return bau.EXIT_OK

    monkeypatch.setattr(bau, "_ablauf", ablauf)
    (git_repo / "werkbank.toml").write_text(f'[techstack]\nstack = "{stack}"\n', encoding="utf-8")
    code = bau.baue_stufe(PLAN, 1, trocken=True, wurzel=git_repo)
    fehler = capsys.readouterr().err
    assert (code, beim_ablauf) == (bau.EXIT_AUFRUF, []), fehler
    assert f"funktion: nur für Python, nicht für stack {stack}" in fehler
    (git_repo / "werkbank.toml").unlink()
    assert (bau.baue_stufe(PLAN, 1, trocken=True, wurzel=git_repo), beim_ablauf) == (bau.EXIT_OK, ["python"])
