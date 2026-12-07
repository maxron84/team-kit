"""Abnahme K21, Stufe 4 (BL-25): Der Fund wird zum Ein-Stufen-Plan, den bau liest; ein Test des Red Teams
verliert seine xfail-Marken. Unter tmp_path."""
import bauauftrag
import frank

F = {"hm": "HM-7", "titel": "`rechner`: add zieht ab", "status": "an Frank übergeben",
     "block": "- **Angreifer**: Marv\n- **Erwartung**: add(2, 3) ist 5.\n- **Reproducer-Test**: `tests/test_hm7_add.py`",
     "dateien": ["src/rechner.py", "tests/test_alt.py", "tests/test_hm7_add.py"], "reproducer": "tests/test_hm7_add.py"}


def _plan(wurzel, lesen):
    plan = frank.plan_pfad("HM-7")
    (wurzel / plan).parent.mkdir(parents=True)
    (wurzel / plan).write_text(frank.plan_text(F, ["src/rechner.py"], lesen), encoding="utf-8")
    return bauauftrag.lies(wurzel, plan, 1)


def test_pfade():
    assert frank.plan_pfad("HM-7") == "plans/frank/hm-7.md"
    assert frank.quelle_pfad("HM-7", "tests/test_hm7_add.py") == "plans/frank/hm-7/stufe-1/tests/test_hm7_add.py"


def test_bau_liest_den_plan(tmp_path):
    a = _plan(tmp_path, ["tests/test_alt.py"])
    assert a.titel == "`rechner`: add zieht ab (HM-7)"
    assert a.aendern == ["src/rechner.py"] and a.neu == [] and a.lesen == ["tests/test_alt.py"]
    assert [(x.ziel, x.quelle) for x in a.abnahme] == [
        ("tests/test_hm7_add.py", "plans/frank/hm-7/stufe-1/tests/test_hm7_add.py")]
    assert "Behebe den Fund" in a.aufgabe and "add(2, 3) ist 5." in a.aufgabe
    assert "bauauftrag" not in a.aufgabe


def test_ohne_lesen(tmp_path):
    assert _plan(tmp_path, []).lesen == []


def test_ohne_xfail():
    text = ("import pytest\n\npytestmark = pytest.mark.xfail(strict=True)\n\n\n"
            "@pytest.mark.xfail(\n    strict=True, reason=\"HM-7\")\n"
            "@pytest.mark.parametrize(\"x\", [1])\n"
            "def test_a(x):\n    assert x == 2\n\n\n"
            "class TestB:\n    @pytest.mark.xfail(strict=True)\n    def test_b(self):\n        assert False\n")
    neu = frank.ohne_xfail(text)
    assert "xfail" not in neu
    assert "@pytest.mark.parametrize(\"x\", [1])\ndef test_a(x):\n    assert x == 2\n" in neu
    assert "class TestB:\n    def test_b(self):\n        assert False\n" in neu
    compile(neu, "t.py", "exec")


def test_ohne_xfail_unlesbar_unveraendert():
    assert frank.ohne_xfail("def (:\n") == "def (:\n"
