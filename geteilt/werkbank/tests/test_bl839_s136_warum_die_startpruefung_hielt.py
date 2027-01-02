"""BL-839 (Skizze H, Welle S136): Hält die Startprüfung eine Sequenz an, erfährt der Berater, warum.

WAS DIE PROBE ZEIGTE (2027-01-02, das Update von `Feld Q` an einer Kopie)
    Auf das A des Menschen startete die Sequenz und endete nach einer Sekunde mit Exit 3. Der Grund, zwei geänderte Dateien
    des Kits, stand im Terminal. Der Hinweis nannte nur „etwa ein Baum, der nicht leer ist“, und der Baum war leer. Der
    Berater suchte sieben Minuten und 27 Schritte lang und schrieb dann nichts.

DER FIX
    Die Startprüfung schreibt nach stdout und nicht ins Protokoll; den Mitschnitt gibt es nur von stderr. Darum fragt das
    Kit sie nach so einem Halt noch einmal, denn sie startet nichts, und nennt ihre Gründe. Nur im Hinweis half das nicht:
    Den trägt eine einzige Anfrage, und ab der nächsten suchte er wieder, 38-mal, bis die Probe ihn anhielt. Jetzt stehen
    sie in jeder Anfrage bis zur nächsten Antwort des Menschen, mit dem, was er tun kann."""
import os

import pytest

import aushaertung
import consultant
from test_bl579_s77c_meldung_im_terminal import LAGE, _Halter

NUR_BASH = pytest.mark.skipif(os.name != "posix", reason="die Attrappe ist ein bash-Skript")
# Wort für Wort aus dem Terminal der Probe, nur die Dateien sind erfunden
TERMINAL = """[18:02:58] Deckel: Der Plan empfiehlt 0 USD, gefahren wird mit 50 USD.
[18:02:58]   Grund: Eine Empfehlung senkt den Deckel nie, sie hebt ihn nur an.
[18:02:58] ⚠ Kit-Stand: 2 Kit-Datei(en) weichen von team/.kit-stand ab — eine Aenderung am Kit gehoert ans Kit (Skizze H, Welle S6):
[18:02:58]     geaendert  team/werkbank/eins.py
[18:02:58]     geaendert  team/werkbank/zwei.py
[18:02:58]   Ohne Meldung ersetzt das naechste Update die Aenderung (gesichert unter backups/).
[18:02:58] Wege beim Start: alle lokal (Konfiguration) — Bau, Harry, Marv, Frank, Axel
[18:02:58] Prüfung ohne Start (--pruefen): Warnungen, siehe oben — ein Start liefe trotzdem, ab Phase 1 (Ralph).
"""
GRUENDE = ("⚠ Kit-Stand: 2 Kit-Datei(en) weichen von team/.kit-stand ab — eine Aenderung am Kit gehoert ans Kit (Skizze H, "
           "Welle S6): geaendert team/werkbank/eins.py geaendert team/werkbank/zwei.py Ohne Meldung ersetzt das naechste "
           "Update die Aenderung (gesichert unter backups/).")


def _pruefung(ordner, text=TERMINAL, exit_=3):
    """Eine Vollautomatik, die nur prüfen kann: Jeder Aufruf steht danach in aufrufe.txt."""
    (ordner / "aus.txt").write_text(text, encoding="utf-8")
    pfad = ordner / "vollautomatik.sh"
    pfad.write_text(f'#!/usr/bin/env bash\necho "$*" >> aufrufe.txt\ncat aus.txt\nexit {exit_}\n', encoding="utf-8")
    pfad.chmod(0o755)


def _aufrufe(ordner):
    return (ordner / "aufrufe.txt").read_text(encoding="utf-8") if (ordner / "aufrufe.txt").exists() else ""


@NUR_BASH
@pytest.mark.parametrize("text, gruende", [
    (TERMINAL, GRUENDE),
    ("[9:00:01] ✗ plans/x.md ist nicht im Git.\n[9:00:01]   Erst committen.\n[9:00:01] ⚠ Noch etwas\nKein Lauf gestartet\n",
     "✗ plans/x.md ist nicht im Git. Erst committen. ⚠ Noch etwas"),
    ("[18:02:58] Prüfung ohne Start (--pruefen): nichts zu melden — ein Start begänne bei Phase 1.\n", "")])
def test_die_gruende_ohne_den_rest(tmp_path, text, gruende):
    _pruefung(tmp_path, text)
    assert consultant.startgruende(tmp_path) == gruende
    assert _aufrufe(tmp_path) == "--pruefen\n", "sie startet nichts"


@NUR_BASH
def test_eine_lange_liste_behaelt_ihren_anfang(tmp_path):
    _pruefung(tmp_path, "⚠ Der Arbeitsbaum ist NICHT sauber:\n" + "    src/datei.py\n" * 200)
    text = consultant.startgruende(tmp_path)
    assert text.startswith("⚠ Der Arbeitsbaum ist NICHT sauber: src/datei.py") and text.endswith("…")
    assert len(text) == consultant.MELDUNG_ZEICHEN + 1


def test_ohne_vollautomatik_bleibt_es_still(tmp_path):
    assert consultant.startgruende(tmp_path) == "" and consultant.startgruende(tmp_path / "gibt-es-nicht") == ""


def _anfragen(ordner, art, ende, freigabe="A", mal=1):
    """Was die nächste Anfrage des Beraters nach mal Läufen trägt (der Hinweis) und was die übernächste (die Erinnerung)."""
    fahrer = consultant.Fahrer(ordner)
    fahrer.lage = lambda: dict(LAGE)
    fahrer.eingabe = (3, freigabe)
    for _ in range(mal):
        code = fahrer.ein_lauf(_Halter(), {"zeile": f'echo "werkbank: etwas" >&2; exit {ende}; echo "Exit $?"',
                                           "freigabe": freigabe, "kaskade": 2, "eingabe": (3, freigabe), "art": art})
        assert code == ende
    return fahrer.hinweise_abholen()[-1], fahrer.erinnerung_abholen()


@NUR_BASH
def test_hinweis_und_erinnerung_nennen_den_grund(tmp_path, capfd):
    _pruefung(tmp_path)
    for text in _anfragen(tmp_path, "sequenz", 3):
        assert f"Der ganze Grund (Kit-BL-839): „{GRUENDE}“" in text, text
        assert "Schon eine Warnung (⚠) hält eine Sequenz an" in text and "such nicht weiter" in text
        assert "schreib ihm jetzt in zwei Sätzen, was den Start anhielt und was hilft" in text
        assert "Die stellt das nächste Update des Kits wieder her, und das fährt er" in text
        assert "Such die Ursache" not in text and "Lies sie zuerst" not in text and "„werkbank: etwas“" not in text
        assert not text.endswith("sagt werkbank.py stand."), "stand weiß davon nichts"
    assert "Kit-Stand" not in capfd.readouterr().out, "der Mensch liest es nicht zweimal"


@NUR_BASH
@pytest.mark.parametrize("freigabe, mal, gleich", [("A", 1, True), ("A", 2, True), ("A", 3, False), ("B", 1, False)])
def test_ob_er_danach_von_selbst_faehrt(tmp_path, freigabe, mal, gleich):
    """Wie nach jedem Halt (Kit-BL-479, BL-571): mit A zweimal, mit B erst nach der neuen Antwort."""
    _pruefung(tmp_path)
    for text in _anfragen(tmp_path, "sequenz", 3, freigabe, mal):
        assert ("fahr denselben Befehl ohne neue Frage mit werkbank.py fahren" in text) == gleich, text
        assert ("denselben Befehl fährt das Kit erst nach seiner neuen Antwort" in text) != gleich, text


@NUR_BASH
@pytest.mark.parametrize("art, ende, fragt", [("sequenz", 2, True), ("sequenz", 47, False), ("sequenz", 130, False),
                                              ("plan", 3, False)])
def test_nur_nach_einem_halt_der_startpruefung(tmp_path, art, ende, fragt):
    _pruefung(tmp_path)
    hinweis, erinnerung = _anfragen(tmp_path, art, ende)
    assert (GRUENDE in hinweis) == (GRUENDE in erinnerung) == bool(_aufrufe(tmp_path)) == fragt
    assert fragt or ende == 130 or "„werkbank: etwas“" in hinweis, "sonst wie vorher"
    assert fragt or erinnerung.endswith("Was jetzt gilt, sagt werkbank.py stand.")


@NUR_BASH
def test_findet_sie_nichts_mehr_gilt_die_meldung_von_vorher(tmp_path):
    _pruefung(tmp_path, "nichts zu melden\n", 0)
    hinweis, erinnerung = _anfragen(tmp_path, "sequenz", 3)
    assert "„werkbank: etwas“" in hinweis and "Such die Ursache" in hinweis
    assert "Kit-BL-839" not in hinweis + erinnerung


def test_der_befehl_ist_der_aus_der_sequenz():
    """Mit denselben Worten, damit er dasselbe sieht; ohne den Schlüssel, wie jeder Lauf des local kit."""
    for bahn, ohne in (("bash", "env -u OPENROUTER_API_KEY "), ("pwsh", aushaertung.OHNE_SCHLUESSEL_PWSH)):
        zeile = aushaertung.befehl_startpruefung(bahn)
        assert zeile.startswith(ohne)
        assert zeile[len(ohne):] + " && " in aushaertung.sequenz("plans/team-kaskade-2-neu.md", "Fokus", bahn)
