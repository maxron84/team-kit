import inspect

import pytest

import bauauftrag
from bauauftrag import lies

ZAUN = "```bauauftrag\naendern: src/a.py\nlesen: src/b.dart\nabnahme: tests/test_x.py\n```\n"


def _plan(tmp_path, text, name="plans/p.md"):
    pfad = tmp_path / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(text, encoding="utf-8")
    return name


def _stufe(zaun=ZAUN, nummer=1):
    return f"# Plan\n\n## Stufe {nummer} — Test\n\nAufgabe.\n\n{zaun}\nMehr.\n"


@pytest.fixture
def auftrag(tmp_path):
    plan = _plan(tmp_path, _stufe())
    return lies(tmp_path, plan, 1)


INHALTE = {"src/a.py": "a = 1\n", "src/b.dart": "class A {}\n", "tests/test_x.py": "pass\n"}


def _baue_stack(auftrag, inhalte, ausgabe, stack):
    sig = inspect.signature(bauauftrag.baue)
    assert "stack" in sig.parameters
    return bauauftrag.baue(auftrag, inhalte, ausgabe, stack)


def test_auftrag_text_bleibt_python():
    assert bauauftrag.AUFTRAG.startswith("Du setzt einen Bauschritt in einem Python-Projekt um.")


def test_baue_python_default(auftrag):
    text = bauauftrag.baue(auftrag, INHALTE, "x")
    assert text.startswith("Du setzt einen Bauschritt in einem Python-Projekt um.")


def test_baue_dart(auftrag):
    text = _baue_stack(auftrag, INHALTE, "x", "dart")
    assert text.startswith("Du setzt einen Bauschritt in einem Dart-Projekt um.")


def test_baue_flutter(auftrag):
    text = _baue_stack(auftrag, INHALTE, "x", "flutter")
    assert text.startswith("Du setzt einen Bauschritt in einem Flutter-Projekt um.")


def test_dart_marke_im_zaun(auftrag):
    text = _baue_stack(auftrag, INHALTE, "x", "dart")
    assert "src/b.dart (nur lesen) ---\n```dart\nclass A {}\n```\n" in text


def test_baue_stack_parameter_am_ende():
    sig = inspect.signature(bauauftrag.baue)
    params = list(sig.parameters)
    assert params[-1] == "stack" and sig.parameters["stack"].default == "python"
