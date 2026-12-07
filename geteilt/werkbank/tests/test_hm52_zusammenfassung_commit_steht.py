"""HM-52: Steht der Commit, nennt die Zusammenfassung ihn auch bei Exit 1 und 130."""
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import bau  # noqa: E402


def _lauf(committet):
    return SimpleNamespace(versuche=[], laden_s=None, eigener_kopf="abc1234def", committet=lambda: committet)


@pytest.mark.parametrize("code,wort", [(bau.EXIT_PROGRAMMFEHLER, "danach Fehler"),
                                       (bau.EXIT_ABGEBROCHEN, "danach abgebrochen")])
def test_commit_steht(code, wort):
    text = "\n".join(bau._zusammenfassung(_lauf(True), SimpleNamespace(stufe=2), code, "x", None))
    assert "Commit abc1234" in text and wort in text
    assert "nicht neu starten" in text and "wenn du willst" not in text and "Fehler melden" not in text


@pytest.mark.parametrize("code,wort", [(bau.EXIT_PROGRAMMFEHLER, "Programmfehler der Werkbank"),
                                       (bau.EXIT_ABGEBROCHEN, "abgebrochen (Strg+C)")])
def test_ohne_commit_unveraendert(code, wort):
    text = "\n".join(bau._zusammenfassung(_lauf(False), SimpleNamespace(stufe=2), code, "x", None))
    assert wort in text and "abc1234" not in text
