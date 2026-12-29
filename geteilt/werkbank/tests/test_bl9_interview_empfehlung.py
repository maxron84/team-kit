"""Abnahme K20, Stufe 3 (BL-9): interview.empfehlung ordnet die Kandidaten der Zielplattform nach Punkten
(Kenntnis mal Gewicht, plus 3, wenn die Werkbank den Stack traegt); kopf_mit_empfehlung schreibt sie vor die
Zeile ## 1., kopf_ersetzen ersetzt nur diesen Teil. Die Familie Dart (bis K39 ein Eintrag, ab K40 dart und
flutter) bleibt bei den festen Listen aussen vor; ihre Eintraege prueft die Abnahme von K40. Dart bleibt auf
browser und mobil, flutter kommt dort dazu: je Plattform ein Eintrag mehr."""
import pytest

import abschluss
import interview

DART = ("dart", "flutter")


def _daten(plattform="kommandozeile", kenntnis=None, gewicht="stark", unbekannt=()):
    return {"aufgabe": "A", "plattform": plattform, "kenntnis": kenntnis or {}, "unbekannt": list(unbekannt),
            "vorlieben": "", "gewicht": gewicht, "entscheid": ""}


def _namen(liste):
    return [name for name, _, _ in liste]


def test_punkte_und_reihenfolge():
    liste = interview.empfehlung(_daten(kenntnis={"python": 3, "csharp": 2, "powershell": 2}))
    # Welle S111 (Kit-BL-387): PowerShell trägt die Werkbank jetzt auch (plus 3)
    assert [(n, p) for n, p, _ in liste if n not in DART] == [("python", 12), ("powershell", 9), ("csharp", 6),
                                                              ("typescript", 0), ("java", 0), ("go", 0),
                                                              ("rust", 0), ("cpp", 0)]
    assert liste[0][2] == "Kenntnis 3 mal Gewicht 3, die Werkbank trägt ihn (plus 3)"
    assert liste[2][2] == "Kenntnis 2 mal Gewicht 3, die Werkbank trägt ihn noch nicht (am Prüfstand ungemessen)"


def test_gewicht_verschiebt_die_reihenfolge():
    kenntnis = {"python": 1, "csharp": 3}
    assert _namen(interview.empfehlung(_daten(kenntnis=kenntnis, gewicht="wenig")))[:2] == ["python", "csharp"]
    assert _namen(interview.empfehlung(_daten(kenntnis=kenntnis, gewicht="stark")))[:2] == ["csharp", "python"]


def test_nur_kandidaten_der_plattform():
    assert _namen(interview.empfehlung(_daten(plattform="daten"))) == ["python"]
    flutter = "flutter" in interview.STACKS
    browser = _namen(interview.empfehlung(_daten(plattform="browser")))
    assert [n for n in browser if n not in DART] == ["typescript"] and len(browser) == 2 + flutter
    mobil = interview.empfehlung(_daten(plattform="mobil"))
    assert [p for n, p, _ in mobil if n not in DART] == [0, 0, 0] and len(mobil) == 4 + flutter


def test_kopf_steht_vor_abschnitt_1():
    daten = _daten(kenntnis={"python": 3}, unbekannt=["delphi"])
    kopf = interview.kopf_mit_empfehlung(daten, interview.empfehlung(daten))
    assert kopf.startswith(interview.KOPF + "## Empfehlung\n") and kopf.endswith("\n\n")
    assert "\n1. Python (`python`): 12 Punkte; Kenntnis 3 mal Gewicht 3, die Werkbank trägt ihn (plus 3).\n" in kopf
    assert "\nNicht in der Liste, zählt nicht: delphi.\n" in kopf
    text = interview.kopf_ersetzen(interview.fragen(), kopf)
    assert text == kopf + interview.fragen()[len(interview.KOPF):]
    assert abschluss.antworten(text) == abschluss.antworten(interview.fragen())


def test_kopf_ersetzen_laesst_antworten_stehen():
    alt = interview.fragen().replace("## 1. Aufgabe\n\n", "## 1. Aufgabe\n\nNotiz\n", 1).replace("\n", "\r\n")
    neu = interview.kopf_ersetzen(alt, "# neu\n\n")
    assert neu.startswith("# neu\n\n## 1. Aufgabe\n\nNotiz\n") and "\r" not in neu
    with pytest.raises(interview.InterviewFalsch):
        interview.kopf_ersetzen("# nur ein Kopf\n", "# neu\n\n")
