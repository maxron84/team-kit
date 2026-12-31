"""Welle S121 (Kit-BL-773): Das A des Menschen zählt, wie er es schreibt, und sobald es da ist; danach weiß der Berater,
was er ruft.

DER ANLASS (2026-12-31)
    `Feld Q`, vier Stellen in einer Sitzung:
    (1) „Okay, verstehe. A“ lehnte das Kit ab; er musste A noch einmal schreiben.
    (2) Gleich nach einem A verdichtete Cline das Gespräch. Die Zusammenfassung ist Englisch, das Kit hielt sie für eine
        Nachricht an den Menschen und hängte „Schreib wieder Deutsch“ an sein A. Der Berater entschuldigte sich, tippte
        den Befehl selbst und lief in die Sperre, die er selbst hält.
    (3) Die Meldung dort galt zuerst dem Menschen. Der Berater gab sie weiter: ihn beenden, die Zeile abtippen, ihn neu
        starten. Der Owner: „Negativ, du versuchst es nochmal.“ Das galt nicht als Freigabe, denn sein A hatte das Kit
        noch nicht gesehen: Es merkte sich eins erst, wenn der Berater fahren rief.
    (4) Vor jedem Lauf nach einem Halt lag die Buchung offen, und das Kit lehnte ab, bis der Berater sie committet hatte.
"""
import subprocess

import pytest

import aushaertung
import consultant
import lmsteuerung
import stand
from test_bl637_s91_die_frage_vor_jeder_kaskade import (ANFANG, FRAGE, PLAN, _berater, _fahrer, _mensch, _werkzeug)

FRAGE_4 = [_berater("## Der Auftrag für Kaskade 4 steht\n\n" + stand.FRAGE_BLOCK)]
VERDICHTET = [{"role": "system", "content": "Summarize the provided coding session into a concise continuation note."},
              {"role": "user", "content": consultant.VERDICHTUNG + ". Be concise. …"}]


# --- (1) wie er es schreibt --------------------------------------------------------------------------------------------

@pytest.mark.parametrize("text, art", [
    ("Okay, verstehe. A", "A"), ("Alles klar, A", "A"), ("Gut, dann nehme ich A.", "A"), ("Danke. Ja", "A"),
    ("Sieht gut aus. A", "A"), ("Jo, passt, B", "B"), ("Ja, mach das", "A"), ("A danke", "A"),
    ("Was heißt das? A", None), ("Noch nicht. A", None), ("A, aber ohne die Striche", None), ("Erst die Farbe ändern. A", None),
    ("C", None), ("Okay, verstehe.", None), ("Mach das so", None), ("Nein, du fährst ihn selbst", None),
    ("Der Fuß ist zu groß und die Schrift im Kopf passt nicht zum Rest der Seite. A", None)])
def test_seine_antwort_zaehlt(text, art):
    assert consultant.freigabe(text) == art


@pytest.mark.parametrize("text, ja", [
    ("Negativ, du versuchst es nochmal.", True), ("Versuch es noch einmal.", True), ("Nochmal bitte", True),
    ("Nein, du versuchst es erneut", True), ("Nein, nochmal", False), ("Nochmal?", False), ("Nein, du fährst ihn selbst", False),
    ("Nochmal die Farben ändern", False), ("du", False)])
def test_nochmal_heisst_weiter(text, ja):
    assert consultant.sagt_weiter(text) is ja


# --- (2) der Hinweis an seinem A ----------------------------------------------------------------------------------------

def test_an_seinem_a_haengt_was_der_berater_ruft(git_repo, monkeypatch):
    fahrer = _fahrer(git_repo, monkeypatch)
    verlauf = [*ANFANG, *FRAGE_4, _mensch("A")]
    fahrer.eingabe_merken(verlauf)
    assert "werkbank.py fahren auf, allein in einem Aufruf" in consultant.FREIGABE_DA
    assert fahrer.freigabe_abholen() == consultant.FREIGABE_DA and fahrer.freigabe_abholen() is None
    fahrer.eingabe_merken(verlauf)
    assert fahrer.freigabe_abholen() == consultant.FREIGABE_DA, "Cline schickt eine Anfrage nach einem Fehler noch einmal"
    fahrer.eingabe_merken([*verlauf, *_werkzeug("w1", "run_commands", "{}", "ok")])
    assert fahrer.freigabe_abholen() is None, "ist er schon dran, hängt nichts mehr an"


@pytest.mark.parametrize("frage, antwort", [
    ([_berater("**Wie soll die Liste sein?**\n- **A** — nach Datum\n- **B** — nach Name")], "A"), (FRAGE_4, "Wie lange dauert das?"),
    (FRAGE_4, "C"), (FRAGE_4, "Der Fuß ist noch zu groß. A"), (FRAGE_4, "Warte noch")])
def test_ohne_reine_freigabe_kein_hinweis(git_repo, monkeypatch, frage, antwort):
    """Schreibt er etwas dazu, liest der Berater es zuerst; das A gilt trotzdem."""
    fahrer = _fahrer(git_repo, monkeypatch)
    fahrer.eingabe_merken([*ANFANG, *frage, _mensch(antwort)])
    assert fahrer.freigabe_abholen() is None


def test_die_option_aus_der_frage_zaehlt_auch(git_repo, monkeypatch):
    fahrer = _fahrer(git_repo, monkeypatch)
    fahrer.eingabe_merken([*ANFANG, *FRAGE_4, _mensch("A — ja, und die Kaskade weiter bis zum Ende; ich halte nur an, "
                                                      "wenn ich dich brauche.")])
    assert fahrer.freigabe_abholen() == consultant.FREIGABE_DA


def test_clines_zusammenfassung_ist_keine_nachricht_an_den_menschen():
    englisch = {"text": "The goal is to build the site and this will be the plan for it, now with the files you have.",
                "aus_token": 20, "denk_token": 0, "denken": 0, "aufrufe": [], "grund": "stop"}
    assert consultant.ist_englisch(englisch["text"])

    class Halb:
        sperre, zustand, wurzel = consultant.threading.Lock(), {"leer": False, "hinweise": []}, None

    halb = Halb()
    consultant._Vermittler._melden(halb, 200, englisch, 1.0, {"messages": VERDICHTET}, None, "LM Studio")
    assert halb.zustand["hinweise"] == []
    consultant._Vermittler._melden(halb, 200, englisch, 1.0, {"messages": [_mensch("Hallo")]}, None, "LM Studio")
    assert halb.zustand["hinweise"] == [consultant.ENGLISCH], "eine Nachricht an ihn bleibt Deutsch (Kit-BL-714)"


# --- (3) die Sperre und das Nochmal --------------------------------------------------------------------------------------

def test_ruft_der_berater_nennt_die_sperre_nur_seinen_weg(monkeypatch):
    monkeypatch.setattr(lmsteuerung, "berater_laeuft", lambda port=None: True)
    monkeypatch.setenv("CLINE_ACTIVE", "true")
    text = lmsteuerung.belegt("s.lock")
    assert "der Mensch muss nichts beenden und nichts abtippen: Ruf jetzt " in text and "werkbank.py fahren auf" in text
    assert "Strg+C" not in text and "Beende ihn" not in text
    monkeypatch.delenv("CLINE_ACTIVE")
    assert "Beende ihn mit Strg+C in seinem Terminal" in lmsteuerung.belegt("s.lock"), "der Mensch liest seinen Weg"
    monkeypatch.setenv("CLINE_ACTIVE", "true")
    monkeypatch.setattr(lmsteuerung, "berater_laeuft", lambda port=None: False)
    assert "ein anderer Werkbank-Lauf nutzt LM Studio" in lmsteuerung.belegt("s.lock")


def test_wie_im_feld_a_dann_der_eigene_befehl_dann_nochmal(git_repo, monkeypatch):
    fahrer = _fahrer(git_repo, monkeypatch)
    verlauf = [*ANFANG, *FRAGE_4, _mensch("A")]
    fahrer.eingabe_merken(verlauf)
    verlauf += [*_werkzeug("w1", "run_commands", "{}", "Exit 42"), _berater("Du musst den Lauf selbst fahren."),
                _mensch("Negativ, du versuchst es nochmal.")]
    fahrer.eingabe_merken(verlauf)
    ok, text = fahrer.annehmen()
    assert ok and "(Freigabe A, bis Kaskade 4 durch ist)" in text, text


def test_ohne_a_davor_reicht_nochmal_nicht(git_repo, monkeypatch):
    fahrer = _fahrer(git_repo, monkeypatch)
    fahrer.eingabe_merken([*ANFANG, *FRAGE_4, _mensch("Versuch es nochmal")])
    assert fahrer.annehmen() == (False, consultant.OHNE_FREIGABE)
    fahrer.eingabe_merken([*ANFANG, *FRAGE, _mensch("A"), _berater("Es klemmt."), _mensch("Versuch es nochmal")])
    assert fahrer.annehmen() == (False, consultant.OHNE_FREIGABE), "ohne Nummer in der Frage bleibt es wie bisher"


def test_das_a_gilt_nur_fuer_die_kaskade_aus_der_frage(git_repo, monkeypatch):
    fahrer = _fahrer(git_repo, monkeypatch, kaskade=5)
    fahrer.eingabe_merken([*ANFANG, *FRAGE_4, _mensch("A")])
    fahrer.eingabe_merken([*ANFANG, *FRAGE_4, _mensch("A"), _berater("Kaskade 4 ist fertig."), _mensch("Weiter")])
    assert fahrer.annehmen() == (False, consultant.OHNE_FREIGABE)


@pytest.mark.parametrize("texte, n", [
    ([FRAGE_4[0]["content"]], 4), (["Kaskade 3 ist zu. Kaskade 4 steht.\n" + stand.FRAGE_BLOCK], 4),
    ([stand.FRAGE_BLOCK], None), (["Kaskade 4 steht."], None)])
def test_welche_kaskade_die_frage_meint(texte, n):
    assert consultant.kaskade_der_frage(texte) == n


# --- (4) die Buchung ----------------------------------------------------------------------------------------------------

def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8").stdout


def test_die_buchung_committet_das_kit_selbst(git_repo, monkeypatch):
    fahrer = _fahrer(git_repo, monkeypatch)
    (git_repo / ".budget-ledger").write_text("3|architekt|0\n", encoding="utf-8")
    fahrer.eingabe_merken([*ANFANG, *FRAGE_4, _mensch("A")])
    ok, text = fahrer.annehmen()
    assert ok, text
    assert _git(git_repo, "status", "--porcelain") == ""
    assert _git(git_repo, "log", "-1", "--format=%s").strip() == "chore(budget): Buchungen bis hierher, Kaskade 4"


def test_liegt_noch_etwas_offen_bleibt_es_beim_berater(git_repo, monkeypatch):
    fahrer = _fahrer(git_repo, monkeypatch, aushaertung.befehl(PLAN))
    vorher = _git(git_repo, "rev-parse", "HEAD")
    for name in (".budget-ledger", "notiz.txt"):
        (git_repo / name).write_text("x\n", encoding="utf-8")
    fahrer.eingabe_merken([*ANFANG, *FRAGE_4, _mensch("A")])
    ok, text = fahrer.annehmen()
    assert not ok and "Im Baum liegt noch etwas offen: .budget-ledger, notiz.txt." in text
    assert _git(git_repo, "rev-parse", "HEAD") == vorher
