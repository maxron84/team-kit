"""Reproducer für HM-139: drei Docstrings widersprechen ihrem Code (Rest von HM-134, HM-136 und HM-137)."""
import axel
import frank
import sweep


def test_aus_teilen_docstring_beschreibt_code():
    doc = " ".join(sweep.aus_teilen.__doc__.split())
    assert "Ein Fund in einem Teil gilt für den ganzen Punkt; sonst die erste Antwort nicht in Form, sonst der erste Teil." in doc
    assert "nicht in Form, sonst (None, Grund)" not in doc


def test_teile_docstring_beschreibt_code():
    doc = " ".join(axel._teile.__doc__.split())
    assert "Das erste Ergebnis, das eine Akte in Form ist, sonst das erste brauchbare, mit leerem Grund; ohne Teile oder ohne brauchbare Antwort (None, Grund)." in doc
    assert "ohne Akte in Form (None, Grund)" not in doc


def test_zusagen_docstring_nennt_gerade_anfuehrungszeichen():
    doc = " ".join(frank.zusagen.__doc__.split())
    assert "Den Namen der Zusicherung erkennt zusagen nur in geraden Anführungszeichen, wie in sweep.REGELN; mit anderen Anführungszeichen gilt die Erwartung als ohne Zusicherung." in doc
