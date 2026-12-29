import interview


def test_stacks_enthaelt_flutter():
    """STACKS enthält den Eintrag für flutter mit den richtigen Werten."""
    assert interview.STACKS["flutter"] == ("Flutter", ("browser", "desktop", "mobil"))


def test_stacks_dart_bleibt_unchanged():
    """Der dart-Eintrag bleibt unverändert."""
    assert interview.STACKS["dart"] == ("Dart (Flutter)", ("browser", "desktop", "mobil"))


def test_flutter_kommt_unmittelbar_nach_dart():
    """In der Reihenfolge der STACKS-Tasten steht flutter direkt hinter dart."""
    tasten = list(interview.STACKS.keys())
    assert tasten.index("flutter") == tasten.index("dart") + 1


def test_getragen_enthaelt_python_powershell_dart_flutter():
    """GETRAGEN ist (python, powershell, dart, flutter); PowerShell seit Welle S111 (Kit-BL-387)."""
    assert interview.GETRAGEN == ("python", "powershell", "dart", "flutter")


def test_empfehlung_gibt_flutter_bonus():
    """Flutter erhält in der Empfehlung den Bonus BONUS_GETRAGEN."""
    daten = {
        "aufgabe": "Testprojekt",
        "plattform": "browser",
        "kenntnis": {"flutter": 2},
        "unbekannt": [],
        "vorlieben": "",
        "gewicht": "mittel",
        "entscheid": "flutter",
    }
    liste = interview.empfehlung(daten)
    punkte = next(p for n, p, _ in liste if n == "flutter")
    assert punkte == 2 * 2 + interview.BONUS_GETRAGEN


def test_empfehlung_gibt_dart_bonus():
    """Dart erhält in der Empfehlung den Bonus BONUS_GETRAGEN."""
    daten = {
        "aufgabe": "Testprojekt",
        "plattform": "desktop",
        "kenntnis": {"dart": 1},
        "unbekannt": [],
        "vorlieben": "",
        "gewicht": "stark",
        "entscheid": "dart",
    }
    liste = interview.empfehlung(daten)
    punkte = next(p for n, p, _ in liste if n == "dart")
    assert punkte == 1 * 3 + interview.BONUS_GETRAGEN
