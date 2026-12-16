"""Welle S46 (Kit-BL-494, Kit-BL-495): Was nach der Handabnahme in `Feld K` geschah. Der Owner schickte ein Bild der
Sitzung: Der Berater schrieb nur „Der Arbeitsbaum ist jetzt leer.“ und die Frage zum Selbst-Fahren, der Mensch fragte
„Wo stehen wir? Was kommt jetzt als nächstes?“, und an Claude: „Unschöne Benutzererfahrung, ich musste extra
nachfragen.“

(1) BL-494: stand verlangte die Frage „genau in diesen vier Zeilen“. Jetzt steht darüber der Satz, den der Berater
    dem Menschen vorher sagt: wo die Kaskade steht, was der Lauf tut und wie lange er etwa dauert.
(2) BL-495: Der Kopf des nächsten Auftrags begann mit „# Plan“ statt mit „**Plan:** Kaskade <N> — …“; plan hätte
    gleich angehalten, und stand nannte trotzdem den Befehl. Jetzt prüft stand den Auftrag vorher mit den Regeln von
    plan und nennt erst dann eine Zeile, wenn er in Form ist.
"""
import subprocess
from pathlib import Path

import pytest

import aushaertung
import stand

WURZEL = Path(__file__).resolve().parents[3]
PLAN = "plans/team-kaskade-3-suche.md"
AUFTRAG = "plans/team-kaskade-3-suche/auftrag.md"
IN_FORM = ("**Plan:** Kaskade 3 — Suche im Netz\n**Typ:** Bau\n**Auftrag:** Das Programm sucht im Netz.\n"
           "**Vorbild:** Kaskade 2\n---\n\n## Lage\n\n- Neu.\n")
AUSSER_FORM = ("# Plan\n\nKaskade 3 — Suche im Netz\n\n**Typ**: Produktivcode\n**Auftrag**: Das Programm sucht im "
               "Netz.\n**Vorbild**: Kaskade 2\n\n---\n\n## Lage\n\n- Neu.\n")


def _git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    return r.stdout


def _auftrag(repo, text):
    pfad = Path(repo) / AUFTRAG
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(text, encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "docs(plan): Auftrag Kaskade 3")


def _stand(repo, capsys, monkeypatch):
    monkeypatch.setattr(stand, "letzter_eintrag", lambda: None)
    assert stand.stand(repo) == 0
    return capsys.readouterr().out


# --- BL-494: der Satz vor der Frage ----------------------------------------------------------------------------------

def test_vor_der_frage_steht_was_jetzt_kommt(git_repo, capsys, monkeypatch):
    _auftrag(git_repo, IN_FORM)
    aus = _stand(git_repo, capsys, monkeypatch)
    satz = ("Was jetzt kommt, sag es dem Menschen vor der Frage wörtlich (Kit-BL-494): Kaskade 3 — Suche im Netz: Der "
            "Auftrag steht. Als Nächstes schreibt das Modell den Plan, je Stufe einen Abnahmetest, und prüft ihn; das "
            "dauert je nach Zahl der Stufen einige Minuten bis knapp eine Stunde.")
    assert aus.endswith(f"\n{satz}\n{stand.SELBST}\nBefehl für den Menschen, wörtlich: "
                        f"{aushaertung.befehl_plan(PLAN)}\n"), aus
    assert stand.lage_aus_text(aus)["zeile"] == aushaertung.befehl_plan(PLAN), "fahren liest die Zeile weiter"


def test_der_satz_je_lauf():
    name = "Kaskade 3 — Suche"
    assert stand.was_jetzt_kommt("sequenz", name, 0, 3).startswith(
        "Kaskade 3 — Suche: Der Plan steht, 3 Stufen. Als Nächstes baut das Team Stufe für Stufe, danach suchen Harry "
        "und Marv Fehler, Frank behebt sie, und der Abschluss legt seine Fragen an;")
    assert "Der Plan steht, 1 Stufe." in stand.was_jetzt_kommt("sequenz", name, 0, 1)
    assert stand.was_jetzt_kommt("sequenz", name, 1, 3).startswith(
        "Kaskade 3 — Suche: 1 von 3 Stufen sind gebaut. Als Nächstes baut das Team ab Stufe 2 weiter,")
    assert stand.was_jetzt_kommt("abschluss", name) == (
        "Kaskade 3 — Suche: Alle Stufen sind gebaut. Als Nächstes legt der Abschluss seine Fragen an; das dauert "
        "wenige Minuten.")
    assert stand.was_jetzt_kommt("abschluss", name, fragen=True).startswith(
        "Kaskade 3 — Suche: Die Antworten des Abschlusses stehen. Als Nächstes schreibt das Modell das Abschluss-Doc")
    assert stand.was_jetzt_kommt("buchen", name).startswith(
        "Kaskade 3 — Suche: Das Abschluss-Doc steht. Als Nächstes werden die Kosten der Kaskade gebucht")
    for zeile, art in ((aushaertung.befehl_plan(PLAN), "plan"), (aushaertung.befehl(PLAN), "sequenz"),
                       (aushaertung.befehl_abschluss(PLAN), "abschluss"),
                       (aushaertung.befehl_buchen(3, "produkt"), "buchen"), ("echo x", "?")):
        assert stand.art_der_zeile(zeile, PLAN) == art, zeile


def test_selbst_verlangt_den_satz():
    assert stand.SELBST.startswith("Selbst fahren (Kit-BL-463): Vor dem Befehl fragst du den Menschen, genau in "
                                   "diesen vier Zeilen:\n"), "der Wortlaut aus S39 bleibt"
    assert stand.SELBST.endswith(" Vor den vier Zeilen sagst du ihm, was jetzt kommt: den Satz aus der Zeile darüber "
                                 "(Kit-BL-494).")


# --- BL-495: der Auftrag in der Form von plan ------------------------------------------------------------------------

def test_ein_auftrag_ausser_form_wird_vor_dem_plan_gerichtet(git_repo, capsys, monkeypatch):
    _auftrag(git_repo, AUSSER_FORM)
    aus = _stand(git_repo, capsys, monkeypatch)
    assert (f"Der Auftrag ist nicht in der Form, die plan verlangt: {AUFTRAG}: im Kopf fehlt Plan. plan hielte "
            "gleich daran an (Kit-BL-495).") in aus, aus
    schritt = aus.split("Nächster Schritt laut Briefing: ", 1)[1].split("\n", 1)[0]
    assert schritt.startswith(f"Schritt 2: den Auftrag in die Form bringen, die plan verlangt ({AUFTRAG}: im Kopf "
                              "fehlt Plan): oben je eine Zeile **Plan:** Kaskade 3 — <Titel>, **Typ:** <Typ>"), schritt
    assert schritt.endswith(f"Erst dann der Mensch: architekt plan {AUFTRAG} (Kit-BL-495)."), schritt
    assert "Befehl für den Menschen" not in aus and "Was jetzt kommt" not in aus, "fahren hat nichts zu fahren"
    _auftrag(git_repo, IN_FORM)
    aus = _stand(git_repo, capsys, monkeypatch)
    assert "Kit-BL-495" not in aus and f"Befehl für den Menschen, wörtlich: {aushaertung.befehl_plan(PLAN)}" in aus


def test_stand_prueft_mit_den_regeln_von_plan(git_repo):
    _auftrag(git_repo, IN_FORM.replace("Kaskade 3 —", "Kaskade 4 —"))
    assert stand.kopf_fehler(git_repo, AUFTRAG) == f"{AUFTRAG}: Plan beginnt nicht mit Kaskade 3 und Gedankenstrich"
    _auftrag(git_repo, IN_FORM)
    assert stand.kopf_fehler(git_repo, AUFTRAG) == ""


# --- Briefing -----------------------------------------------------------------------------------------------------

def test_das_briefing_sagt_es():
    pfad = WURZEL / "bootstrap" / "consultant.md"
    if not pfad.is_file():
        pytest.skip("Briefing liegt hier nicht (Installation des Projekts)")
    text = " ".join(pfad.read_text(encoding="utf-8").split())
    assert ("Davor sagst du ihm, was jetzt kommt, mit dem Satz aus der Zeile „Was jetzt kommt“: wo die Kaskade steht, "
            "was der Lauf tut und wie lange er dauert; die vier Zeilen allein sagen ihm nicht, worum es geht.") in text
    assert "Du stellst sie wörtlich, in ihren vier Zeilen (die Frage fett, je Antwort eine Zeile)" in text
