"""Abnahme K20, Stufe 1 (BL-9): interview.fragen legt die Fragen-Datei an: sechs Abschnitte, die
abschluss.antworten liest (alle leer), dazu Plattformen, Stacks und was die Werkbank traegt."""
import abschluss
import interview


def test_sechs_leere_antworten():
    assert abschluss.antworten(interview.fragen()) == {1: "", 2: "", 3: "", 4: "", 5: "", 6: ""}


def test_kopf_und_abschnitte():
    text = interview.fragen()
    assert text.startswith(interview.KOPF) and text.startswith("# Interview Techstack\n")
    for titel in ("## 1. Aufgabe", "## 2. Zielplattform", "## 3. Sprachen und Kenntnis",
                  "## 4. Vorlieben und Konzepte", "## 5. Gewicht", "## 6. Entscheid"):
        assert f"\n{titel}\n" in text, titel
    assert text.endswith("Antwort:\n") and "\r" not in text


def test_nennt_plattformen_stacks_und_gewicht():
    text = interview.fragen()
    assert ", ".join(interview.PLATTFORMEN) in text
    assert ", ".join(interview.STACKS) in text
    assert "wenig, mittel oder stark" in text


def test_liste_und_regeln():
    assert interview.DATEI == "plans/techstack.md"
    assert interview.PLATTFORMEN == ("kommandozeile", "server", "browser", "desktop", "mobil", "daten")
    # alt oder neu: bis K39 traegt die Werkbank nur python, ab K40 auch dart und flutter (BL-9 Teil 2)
    assert interview.GETRAGEN in (("python",), ("python", "dart", "flutter")) and interview.BONUS_GETRAGEN == 3
    assert interview.GEWICHT == {"wenig": 1, "mittel": 2, "stark": 3}
    assert interview.PFLICHT == (1, 2, 3, 5)
    # bis K39 ein Eintrag dart, ab K40 dart und flutter (BL-9 Teil 2)
    assert len([n for n in interview.STACKS if n not in ("dart", "flutter")]) == 9 and "dart" in interview.STACKS
    assert list(interview.STACKS)[0] == "python"
    for name, (anzeige, plattformen) in interview.STACKS.items():
        assert name.isascii() and name.isalnum() and name.islower(), name
        assert anzeige and plattformen and set(plattformen) <= set(interview.PLATTFORMEN), name
    for plattform in interview.PLATTFORMEN:
        assert any(plattform in p for _, p in interview.STACKS.values()), plattform
    assert interview.ANDERE_NAMEN == {"c#": "csharp", "c++": "cpp"}
    assert issubclass(interview.InterviewFalsch, Exception)
