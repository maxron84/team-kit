"""Reproducer HM-237: Bei stack dart nimmt bauauftrag.lies ein Abnahmeziel unter test/ an, dem Testordner
eines Dart-Projekts (so liegen alle Aufgaben des Prüfstands), und lehnt jedes andere ab; flutter hat seit Welle S92
seine Tests in pytest unter tests/, wie jede Sprache mit einer Brücke (Kit-BL-396). Bei python bleibt
alles, wie es ist, auch ohne den neuen letzten Parameter (aushaertung, planer und kette_nachstellen rufen lies ohne
Stack). baue_stufe liest den Stack aus werkbank.toml, bevor es den Auftrag liest. Projekt unter tmp_path wie die
Aufgabe dauer des Prüfstands; ohne Modell und ohne dart, der Ablauf von bau ist eine Attrappe."""
import inspect

import pytest

import bau
import bauauftrag

# Vom Finder geschrieben (Entscheid des Owners 2026-11-30); rot bis zum Fix, Frank nimmt die Marke beim Auftrag ab.

PLAN = "plans/echt.md"


def _projekt(wurzel, ziel, aendern="lib/zusammenfassung.dart"):
    """Ein Plan mit einer Stufe wie die Aufgabe dauer, Abnahmeziel ziel, die Quelle unter plans/echt/stufe-1/."""
    (wurzel / aendern).parent.mkdir(parents=True, exist_ok=True)
    (wurzel / aendern).write_text("// vorher\n", encoding="utf-8")
    (wurzel / "plans").mkdir(exist_ok=True)
    (wurzel / PLAN).write_text(
        "# Echter Bau\n\n## Stufe 1 — Lesbare Dauer in der Zusammenfassung\n\nDie Dauer lesbar zeigen.\n\n"
        f"```bauauftrag\naendern: {aendern}\nabnahme: {ziel}\n```\n", encoding="utf-8")
    quelle = wurzel / "plans" / "echt" / "stufe-1" / ziel
    quelle.parent.mkdir(parents=True, exist_ok=True)
    quelle.write_text("// Abnahme\n", encoding="utf-8")


def _stack_am_ende():
    """Zusage: Ein neuer Parameter von lies steht am Ende, mit Vorgabe python; was nur mit Namen geht (text, Welle
    S96), zählt nicht."""
    parameter = [p for p in inspect.signature(bauauftrag.lies).parameters.values() if p.kind is not p.KEYWORD_ONLY]
    assert len(parameter) == 4 and parameter[-1].default == "python", (
        "lies braucht einen neuen letzten Parameter für den Stack mit Vorgabe python, heute: "
        f"lies{inspect.signature(bauauftrag.lies)}")


@pytest.mark.parametrize("stack", ["dart"])
def test_dart_nimmt_das_ziel_unter_test(tmp_path, stack):
    _stack_am_ende()
    _projekt(tmp_path, "test/bau_dauer_test.dart")
    auftrag = bauauftrag.lies(tmp_path, PLAN, 1, stack)
    assert [(a.ziel, a.quelle) for a in auftrag.abnahme] == [
        ("test/bau_dauer_test.dart", "plans/echt/stufe-1/test/bau_dauer_test.dart")]


@pytest.mark.parametrize("stack", ["dart"])
@pytest.mark.parametrize("ziel", ["tests/bau_dauer_test.dart", "lib/bau_dauer_test.dart"])
def test_dart_lehnt_ein_ziel_ausserhalb_von_test_ab(tmp_path, stack, ziel):
    _stack_am_ende()
    _projekt(tmp_path, ziel)
    with pytest.raises(bauauftrag.AuftragFalsch) as fehler:
        bauauftrag.lies(tmp_path, PLAN, 1, stack)
    assert str(fehler.value) == f"abnahme: Ziel muss unter test/ liegen: {ziel}"


def test_flutter_nimmt_das_ziel_unter_tests(tmp_path):
    """Welle S92 (Kit-BL-396): Die Tests einer App sind pytest über die Brücke, wie in PHP und JavaScript."""
    _projekt(tmp_path, "tests/test_dauer.py", aendern="src/logik/dauer.dart")
    assert [a.ziel for a in bauauftrag.lies(tmp_path, PLAN, 1, "flutter").abnahme] == ["tests/test_dauer.py"]
    _projekt(tmp_path, "test/bau_dauer_test.dart", aendern="src/logik/dauer.dart")
    with pytest.raises(bauauftrag.AuftragFalsch, match="Ziel muss unter tests/ liegen: test/bau_dauer_test.dart"):
        bauauftrag.lies(tmp_path, PLAN, 1, "flutter")


def test_python_bleibt_wie_bisher(tmp_path):
    _stack_am_ende()
    _projekt(tmp_path, "tests/test_dauer.py", aendern="src/dauer.py")
    for stack in ((), ("python",)):
        assert [a.ziel for a in bauauftrag.lies(tmp_path, PLAN, 1, *stack).abnahme] == ["tests/test_dauer.py"]
    _projekt(tmp_path, "test/test_dauer.py", aendern="src/dauer.py")
    for stack in ((), ("python",)):
        with pytest.raises(bauauftrag.AuftragFalsch) as fehler:
            bauauftrag.lies(tmp_path, PLAN, 1, *stack)
        assert str(fehler.value) == "abnahme: Ziel muss unter tests/ liegen: test/test_dauer.py"


@pytest.mark.parametrize("stack", ["dart"])
def test_baue_stufe_liest_den_stack_vor_dem_auftrag(git_repo, monkeypatch, stack):
    """Der Auftrag mit dem Ziel unter test/ kommt beim Ablauf an, statt vor dem ersten Versuch mit Exit 2 zu enden."""
    (git_repo / "werkbank.toml").write_text(f'[techstack]\nstack = "{stack}"\n', encoding="utf-8")
    _projekt(git_repo, "test/bau_dauer_test.dart")
    angekommen = []

    def ablauf(wurzel, auftrag, lauf, trocken):
        angekommen.append(([a.ziel for a in auftrag.abnahme], lauf.stack))
        return bau.EXIT_OK

    monkeypatch.setattr(bau, "_ablauf", ablauf)
    code = bau.baue_stufe(PLAN, 1, trocken=True, wurzel=git_repo)
    assert (code, angekommen) == (bau.EXIT_OK, [(["test/bau_dauer_test.dart"], stack)])
