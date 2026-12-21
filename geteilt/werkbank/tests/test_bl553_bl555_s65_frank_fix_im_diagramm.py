"""Skizze H, Welle S65 (Kit-BL-553 bis Kit-BL-555): der Frank-Fix im Diagramm, seine eigene Frage, kein Fehler doppelt.

DER ANLASS (2026-12-21)
    Der Owner nach S64: „Ist das Diagramm jetzt zu 100% wie von mir erwartet befüllt und formatiert? Bzw wird es
    das?“ Frank-Fixes kamen darin nicht vor, und nach einem Frank-Fix schrieb es das Kit nicht neu (BL-553). Vor dem
    ersten Frank-Fix in `Feld L` fragte der Berater mit „ja, und die Kaskade weiter bis zum Ende“; der Owner: „Die
    Antwort muss schon Frankfix spezifisch sein und nicht einfach generisch "Kaskade"“ (BL-554). Und der Berater
    schrieb zu jeder Zeile Aus: ihren Block noch einmal; stand nannte „6 Fehler“ statt drei (BL-555). Auf die Frage,
    ob der Frank-Fix genau wie die Fix-Phase des Kits mit Claude Code arbeiten soll (A so lassen, B angleichen),
    antwortete der Owner: „A“.

WAS HIER GEPRUEFT WIRD
    (1) BL-555: Ein Block gleich unter einer Zeile Aus: gehört zu dieser Vermutung; er gilt statt des Blocks der Notiz.
    (2) BL-553: Jeder Frank-Fix ohne Kaskade steht als Kasten mit runden Ecken in der Linie, hinter der Kaskade, nach
        der er kam; ein Fix aus der Fix-Phase einer Kaskade nicht. Nach dem Frank-Fix schreibt frankfix das Diagramm
        neu und committet es.
    (3) BL-554: Vor dem Frank-Fix fragt stand mit Frank-Fix in Frage und Antworten; der Vermittler spricht danach vom
        Frank-Fix, nicht von der Kaskade.
    (4) Briefing und Anleitung sagen es.
"""
import inspect
import subprocess
from pathlib import Path

import pytest

import consultant
import diagramm
import frankfix
import stand
from test_bl487_s43_handabnahme import _antworten, _kaskade
from test_bl536_s58_das_diagramm import _commit, _schreibe
from test_bl552_s64_spontane_frank_fixes import (GEMELDET, MENSCH, _frankfix, _notiz, _stand,  # noqa: F401
                                                attrappen, projekt)

WURZEL = Path(__file__).resolve().parents[3]
# So schrieb ihn der Berater im Feld: zu jeder Zeile Aus: der Block noch einmal, ohne Zeile Gemeldet
FELD = ("# Frank-Fix\n\nAus: notizen/harry/team-kaskade-3-datenbank-in-data-punkt-1.md\n\n"
        "### Hilfe-Text nennt alten Standardpfad\n- **Schweregrad**: klein\n- **Reproschritte**:\n"
        "  1. `python3 src/liga.py stand --help`\n"
        '- **Erwartung**: Zusicherung "der Standardpfad liegt unter data/liga.db": Die Hilfe nennt data/liga.db.\n'
        "- **Realität**: Die Hilfe nennt liga.db im Projektordner.\n- **Ort des Fixes**: `src/liga.py`\n\n"
        "Aus: notizen/marv/team-kaskade-1-cli-skelett-punkt-1.md\n\n"
        "### start mit Verzeichnispfad stürzt ab\n- **Schweregrad**: mittel\n- **Reproschritte**:\n"
        "  1. `python3 src/liga.py start --datenbank /tmp/x`\n"
        '- **Erwartung**: Zusicherung "ein Ordner als Datenbank endet mit Exit 1": Meldung statt Traceback.\n'
        "- **Realität**: Traceback mit sqlite3.OperationalError.\n- **Ort des Fixes**: `src/liga.py`\n\n"
        "Aus: notizen/marv/team-kaskade-2-ohne-lm-studio-punkt-1.md\n")


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


# --- (1) BL-555: kein Fehler doppelt --------------------------------------------------------------------------------

def test_ein_block_unter_der_zeile_aus_gehoert_zu_ihr():
    liste = frankfix.eintraege(FELD)
    assert [e["art"] for e in liste] == ["notiz", "notiz", "notiz"], "drei Fehler, nicht sechs"
    assert liste[0]["block"].startswith("### Hilfe-Text nennt alten Standardpfad\n") and "block" not in liste[2]
    assert liste[1]["text"].startswith("Aus: notizen/marv/team-kaskade-1-cli-skelett-punkt-1.md\n### start mit ")


def test_mit_zeile_gemeldet_bleibt_es_ein_eigener_fehler():
    inhalt = f"Aus: notizen/harry/a-punkt-1.md\nGemeldet: {GEMELDET}\n{MENSCH}"
    assert [e["art"] for e in frankfix.eintraege(inhalt)] == ["notiz", "block"]


def test_der_block_des_beraters_gilt_fuer_die_vermutung(projekt):
    notiz = _notiz()
    eintrag = frankfix.eintraege(f"Aus: {notiz}\n{MENSCH}")[0]
    block, rolle = frankfix.quelle(projekt, eintrag)
    assert rolle == "harry" and block == MENSCH.strip()
    assert frankfix.quelle(projekt, frankfix.eintraege(f"Aus: {notiz}\n")[0])[0].startswith(
        "### HM-2 — Falsche Vorgabe im Hilfe-Text"), "ohne Block der aus der Notiz"


def test_stand_zaehlt_drei_fehler(git_repo):
    _schreibe(git_repo, frankfix.pfad(), FELD)
    assert stand.frankfix_satz(git_repo).startswith("Frank-Fix ohne Kaskade, 3 Fehler:")


def test_die_datei_ohne_den_ersten_behaelt_den_block_des_zweiten(projekt, attrappen, monkeypatch):
    notiz_1, notiz_2 = _notiz(), _notiz("b-punkt-1.md", rolle="marv")
    zweiter = MENSCH.replace("### Die Hilfe nennt den alten Ort", "### Zweiter Fehler").replace(
        '"die Hilfe nennt data/liga.db"', '"start meldet den Ordner"')
    _frankfix(projekt, f"# Frank-Fix\n\nAus: {notiz_1}\n\nAus: {notiz_2}\n{zweiter}")
    gesehen = []
    echt = frankfix.beheben

    def beheben(wurzel, hm):
        gesehen.append((Path(wurzel) / frankfix.pfad()).read_text(encoding="utf-8"))
        return echt(wurzel, hm)
    monkeypatch.setattr(frankfix, "beheben", beheben)
    assert frankfix.main([], projekt) == 0
    assert gesehen[1] == f"# Frank-Fix\n\nAus: {notiz_2}\n{zweiter.strip()}\n"


def test_derselbe_fehler_zweimal_kostet_keinen_zweiten_lauf(projekt, attrappen, capsys):
    """Gleiche Zusage, gleicher Ort: Der zweite ist ein Doppel des ersten und wird übersprungen, ohne Testschreiber."""
    notiz = _notiz()
    zweiter = MENSCH.replace("### Die Hilfe nennt den alten Ort", "### Noch einmal die Hilfe")
    _frankfix(projekt, f"# Frank-Fix\n\nGemeldet: {GEMELDET}\n{MENSCH}\nGemeldet: {GEMELDET}\n{zweiter}\n"
              f"Aus: {notiz}\n")
    assert frankfix.main([], projekt) == 0
    aus = capsys.readouterr().out
    assert ("Fehler 2 (Noch einmal die Hilfe): Doppel von Fehler 1 (HM-8), in diesem Lauf schon behandelt; "
            "übersprungen (Kit-BL-555).") in aus, aus
    assert [hm for hm, _, _ in attrappen["anlegen"]] == ["HM-8", "HM-9"], "Harrys Notiz hat eine andere Zusage"
    assert not (projekt / frankfix.pfad()).exists()


# --- (2) BL-553: der Frank-Fix im Diagramm --------------------------------------------------------------------------

def _frank_fix_im_buch(repo, hm="HM-8", titel="Die Hilfe nennt den alten Ort", angreifer="Mensch (Frank-Fix)"):
    """Ein Frank-Fix, wie frankfix ihn hinterlässt: ein Fix-Commit am Produktivcode, dann der Fund mit erledigt."""
    _schreibe(repo, "src/werkzeug.sh", f"# Frank-Fix {hm}\n")
    _commit(repo, f"fix(frank): {hm}")
    commit = _git(repo, "rev-parse", "--short", "HEAD").strip()
    buch = Path(repo) / "plans" / "beutebuch.md"
    alt = buch.read_text(encoding="utf-8") if buch.exists() else "# Beutebuch\n\n## Funde\n"
    _schreibe(repo, "plans/beutebuch.md", alt + f"\n### {hm} — {titel}\n- **Angreifer**: {angreifer}\n"
              f"- **Status**: erledigt (Frank-Fix, {commit})\n- **Reproducer-Test**: `tests/test_x.py`\n")
    _commit(repo, f"docs(beute): {hm}")
    return commit


def test_der_frank_fix_steht_als_kasten_hinter_seiner_kaskade(git_repo):
    _kaskade(git_repo, 1)
    _antworten(git_repo, 1, "A")
    commit = _frank_fix_im_buch(git_repo)
    _frank_fix_im_buch(git_repo, "HM-9", "aus der Fix-Phase", angreifer="Harry (lokal)")
    _kaskade(git_repo, 2, name="mehr")
    fixes = diagramm.frank_fixes(git_repo)
    assert [(f["hm"], f["commit"], f["dateien"]) for f in fixes] == [("HM-8", commit, ["src/werkzeug.sh"])]
    knoten, kanten = diagramm.kaskaden(git_repo)
    assert knoten["fx8"] == ("<b>Frank-Fix HM-8</b><br/>Die Hilfe nennt den alten Ort<br/><i>geändert: "
                             "src/werkzeug.sh</i>", '("{}")', None)
    assert kanten == [("z", "k1", "-.->"), ("k1", "fx8", "-.->"), ("fx8", "k2", "-.->")], kanten
    assert "fx9" not in knoten, "ein Fix aus der Fix-Phase gehört zu seiner Kaskade"


def test_das_diagramm_nennt_den_frank_fix_gruen_und_in_worten(git_repo):
    _kaskade(git_repo, 1)
    diagramm.schreiben(git_repo, 1)
    _commit(git_repo, "docs(plan): Diagramm")
    _frank_fix_im_buch(git_repo)
    ergebnis = diagramm.schreiben(git_repo, 1, "und dem Frank-Fix HM-8")
    text = (git_repo / diagramm.pfad()).read_text(encoding="utf-8")
    assert "Stand: nach Kaskade 1 und dem Frank-Fix HM-8." in text
    assert "Kästen mit runden Ecken sind Frank-Fixes ohne Kaskade." in text
    assert '    fx8("<b>Frank-Fix HM-8</b><br/>Die Hilfe nennt den alten Ort' in text
    assert "    class fx8 neu" in text and ergebnis["neu"] == ["Frank-Fix HM-8: Die Hilfe nennt den alten Ort"]


def test_nach_dem_frank_fix_schreibt_frankfix_das_diagramm(projekt, attrappen, capsys):
    _frankfix(projekt, f"Gemeldet: {GEMELDET}\n{MENSCH}")
    assert frankfix.main([], projekt) == 0
    aus = capsys.readouterr().out
    text = (projekt / diagramm.pfad()).read_text(encoding="utf-8")
    assert "Stand: auf Zuruf und dem Frank-Fix HM-8." in text and "fx8(" in text
    assert "docs(plan): Diagramm nach dem Frank-Fix HM-8" in _git(projekt, "log", "--format=%s")
    assert _git(projekt, "status", "--short") == ""
    assert "Anzeigen: codium plans/diagramm.md, dann Strg+K V; zeig es dem Menschen." in aus


def test_ohne_behobenen_fehler_kein_neues_diagramm(projekt, attrappen):
    attrappen["antworten"]["anlegen"] = [(6, "HM-8: kein roter Test")]
    _frankfix(projekt, f"Gemeldet: {GEMELDET}\n{MENSCH}")
    assert frankfix.main([], projekt) == 6
    assert not (projekt / diagramm.pfad()).exists()


# --- (3) BL-554: die Frage und die Hinweise sprechen vom Frank-Fix --------------------------------------------------

def test_stand_fragt_nach_dem_frank_fix(git_repo, capsys):
    _kaskade(git_repo, 1)
    _antworten(git_repo, 1, "A")
    _frankfix(git_repo, f"Gemeldet: {GEMELDET}\n{MENSCH}")
    aus = _stand(git_repo, capsys)
    assert "**Soll ich den Frank-Fix selbst im Terminal fahren?**" in aus
    assert ("- **A** — ja, fahr den Frank-Fix; ich halte nur an, wenn ich dich brauche, und sage dir danach je Fehler, "
            "was herauskam.") in aus
    assert "Kaskade weiter bis zum Ende" not in aus, aus


def test_die_buchstaben_bedeuten_fuer_den_vermittler_dasselbe():
    for antwort, art in zip(stand.ANTWORTEN_FRANKFIX, ("A", "B", None)):
        assert consultant.freigabe(antwort) == art, antwort


def test_der_vermittler_spricht_vom_frank_fix():
    auftrag = {"zeile": frankfix.zeile("bash"), "freigabe": "A", "kaskade": 3, "eingabe": (5, "A"), "art": "frankfix"}
    lage = {"kaskade": 3, "plan": "plans/team-kaskade-3-x.md", "schritt": "Schritt 1: …", "zeile": "", "text": ""}
    for code in (0, 6):
        text = consultant.Fahrer.hinweis(auftrag, "python3 frankfix", code, 600, False, [], lage)
        assert consultant.FRANKFIX_ENDE in text and "bis Kaskade" not in text, text
    assert "Bei Exit 6 legst du ihm je Fehler ohne Fix vor" in consultant.Fahrer.hinweis(
        auftrag, "x", 6, 60, False, [], lage)
    erinnerung = consultant.Fahrer.erinnern(auftrag, "python3 frankfix", 0, False, "14:30")
    assert consultant.FRANKFIX_ENDE in erinnerung and "bis Kaskade" not in erinnerung
    quelle = inspect.getsource(consultant.Fahrer.annehmen)
    assert 'weiter = "für den Frank-Fix" if art == "A" else "für diesen einen Lauf"' in quelle


# --- (4) Briefing und Anleitung -------------------------------------------------------------------------------------

def test_briefing_und_anleitung_sagen_es():
    briefing, howto = WURZEL / "bootstrap" / "consultant.md", WURZEL / "doku" / "howto-lokal-mit-cline.md"
    if not briefing.is_file():
        pytest.skip("Briefing und Anleitung liegen nur im Kit.")
    b = " ".join(briefing.read_text(encoding="utf-8").split())
    for satz in ("und keinen Block dazu: Der Fehler steht in der Notiz.",
                 "mit der Frage, die `stand` für den Frank-Fix nennt (Kit-BL-554)",
                 "und das Diagramm des Programms schreibt es neu, mit jedem Frank-Fix als Kasten",
                 "und du zeigst ihm das Diagramm."):
        assert satz in b, satz
    h = " ".join(howto.read_text(encoding="utf-8").replace("\n> ", "\n").split())
    for satz in ("Was Frank ohne Kaskade repariert hat (Frank-Fix, unten), steht als Kasten mit runden Ecken zwischen "
                 "den Kaskaden",
                 "**Soll ich den Frank-Fix selbst im Terminal fahren?**",
                 "Danach zeigt er dir das Diagramm; der Frank-Fix steht dort als eigener Kasten."):
        assert satz in h, satz
