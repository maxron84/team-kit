"""Welle S45 (Kit-BL-491 bis Kit-BL-493): Was nach dem Update auf S43 und S44 in `Feld K` geschah. Der Owner:
„Feldprojekt angehalten, analysieren und mich fragen ob Handlungsbedarf vorhanden.“ und auf die Frage: „A“.

(1) BL-491: Der Berater gab dem Menschen werkbank.py handabnahme zum Abtippen: „das Programm fährst du nicht selbst“
    passte für ihn auch auf den Befehl des Kits. Den fährt er jetzt ausdrücklich selbst; nur das Programm des
    Projekts startet er nicht.
(2) BL-492: Nach dem Zurücknehmen von Kaskade 8 nannte er die nächste 9 und benannte sie in 10 um, weil stand
    schrieb „Die nächste Kaskade trägt die 10“. Eine zurückgenommene Kaskade hält ihre Nummer jetzt mit
    zurueckgenommen.md, und der Satz zur Lücke sagt: nicht umbenennen.
(3) BL-493: Nach dem Neustart handelte er aus seinem alten Verlauf und las den Stand erst später. Die erste Anfrage
    nach dem Start trägt jetzt den Hinweis, zuerst stand zu fahren.
"""
import json
import sys
import types
from datetime import date
from pathlib import Path

import pytest

import consultant
import handabnahme
import planer
import stand
import test_bl463_s37_der_berater_faehrt as s37
import test_bl487_s43_handabnahme as s43
import test_bl488_bl490_s44_was_kaskade_8_zeigte as s44

WURZEL = Path(__file__).resolve().parents[3]
lm_studio = s37.lm_studio  # die Attrappe von LM Studio aus Welle S37


# --- BL-491: den Befehl der Handabnahme fährt der Berater -------------------------------------------------------------

def test_den_befehl_der_handabnahme_faehrt_der_berater_selbst(git_repo, capsys):
    s43._kaskade(git_repo, 1)
    schritt = s43._schritt(s43._stand(git_repo, capsys))
    assert ("Dann fährst du selbst werkbank.py handabnahme, wie stand, ohne Freigabe; dem Menschen gibst du diesen "
            "Befehl nicht (Kit-BL-491).") in schritt, schritt
    assert "Nur das Programm des Projekts startest du nicht: Ausprobieren tut es der Mensch." in schritt, schritt
    assert "das Programm fährst du nicht selbst" not in schritt, "der alte, mehrdeutige Satz"
    assert handabnahme.main([], git_repo) == 0
    aus = capsys.readouterr().out
    assert "Das Programm des Projekts startest du nicht selbst" in aus and "ohne Befehl für das Kit" in aus, aus


# --- BL-492: die Nummer einer zurückgenommenen Kaskade ----------------------------------------------------------------

def test_eine_zurueckgenommene_nummer_bleibt_vergeben(git_repo, capsys, monkeypatch):
    s44._projekt(git_repo)
    r = s44._verwerfen(git_repo, s44.AUFTRAG)
    assert r.returncode == 0, r.stderr
    assert ("Die Nummer 8 bleibt vergeben (plans/team-kaskade-8-werte/zurueckgenommen.md hält sie): Die nächste "
            "Kaskade trägt die 9, und umbenannt wird keine (Kit-BL-492)") in r.stdout, r.stdout
    stein = git_repo / "plans" / "team-kaskade-8-werte" / planer.ZURUECK
    assert stein.read_text(encoding="utf-8") == planer.zurueck_text(8, date.today().isoformat())
    assert planer.zurueck_text(8, "2026-12-16") == (
        "# Kaskade 8 — zurückgenommen\n\nDer Auftrag war hinfällig und wurde am 2026-12-16 zurückgenommen, keine Stufe "
        "gebaut (Kit-BL-490). Die Nummer 8 bleibt vergeben: Ihre Zeilen in .budget-ledger gehören zu ihr, und die "
        "nächste Kaskade trägt die 9; umbenannt wird keine (Kit-BL-492).\n")
    assert stand.kaskaden_nummern(git_repo) == [8] and stand.plan_zum_auftrag(git_repo) == ""
    s44._schreibe(git_repo, "plans/team-kaskade-9-suche/auftrag.md", s44._auftrag())
    s44._commit(git_repo, "docs(plan): Auftrag Kaskade 9")
    aus = s44._stand(git_repo, capsys, monkeypatch)
    assert aus.startswith("Kaskade 9: Plan plans/team-kaskade-9-suche.md"), aus
    assert "Nummern dazwischen fehlen" not in aus, "die 8 ist vergeben, die 9 folgt ohne Lücke"


def test_eine_luecke_heisst_nicht_umbenennen(git_repo, capsys, monkeypatch):
    """Der Stand im Feld nach dem Update: die Kaskade 8 ohne zurueckgenommen.md, die 9 schon in 10 umbenannt."""
    s44._schreibe(git_repo, "plans/team-kaskade-7-a.md", "# Kaskade 7\n\n## Stufe 1 — a\n")
    s44._schreibe(git_repo, "plans/team-kaskade-7-a/auftrag.md", "## Lage\n")
    s44._schreibe(git_repo, "plans/team-kaskade-10-suche/auftrag.md", "## Lage\n")
    s44._commit(git_repo, "kaskaden")
    aus = s44._stand(git_repo, capsys, monkeypatch)
    assert ("Kaskade 10 folgt auf Kaskade 7, die Nummern dazwischen fehlen. Das bleibt so und ist in Ordnung: "
            "Benenne keine Kaskade um, auch diese nicht (Kit-BL-492). Erst eine neue Kaskade nach ihr trägt die 11, "
            "nie eine kleinere: stand folgt immer der höchsten Nummer (Kit-BL-476).") in aus, aus


# --- BL-493: nach dem Neustart erst stand -----------------------------------------------------------------------------

def test_der_neustart_bringt_den_hinweis_einmal(git_repo):
    klasse = type("Vermittler", (consultant._Vermittler,), {})
    server = types.SimpleNamespace(RequestHandlerClass=klasse, server_address=("127.0.0.1", 4711))
    fahrer = consultant.Fahrer(git_repo)
    pfad = consultant._fahrer_anbinden(server, fahrer, git_repo)
    try:
        assert fahrer.hinweise_abholen() == [consultant.NEU_GESTARTET]
        assert fahrer.hinweise_abholen() == [], "nur die erste Anfrage nach dem Start"
    finally:
        consultant._fahrer_abbauen(pfad, fahrer)
    assert consultant.NEU_GESTARTET == (
        "[Hinweis des Kits] Der Berater ist eben neu gestartet, etwa nach einem Update des Kits (Kit-BL-493): Was in "
        "deinem Verlauf über den Stand steht, kann veraltet sein. Fahr zuerst werkbank.py stand, dann handelst du auf "
        "die Nachricht des Menschen, mit dem nächsten Schritt, den stand nennt.")


@pytest.mark.skipif(sys.platform == "win32", reason="der Vermittler mit Fahrer läuft nur unter Linux (Kit-BL-387)")
def test_die_erste_anfrage_traegt_ihn(git_repo, lm_studio, monkeypatch):
    monkeypatch.setenv("WERKBANK_BERATER_DENKSTUFE", "aus")
    fahrer = consultant.Fahrer(git_repo)
    server = consultant.starte(lm_studio, None, port=0, wurzel=git_repo)
    pfad = None
    try:
        pfad = consultant._fahrer_anbinden(server, fahrer, git_repo)
        port, ergebnis = server.server_address[1], []
        s37._anfrage(port, s37._mensch("A"), ergebnis)
        s37._anfrage(port, s37._mensch("A"), ergebnis)
    finally:
        fahrer.beenden()
        consultant._fahrer_abbauen(pfad, fahrer)
        server.shutdown()
        server.server_close()
    assert [status for status, _ in ergebnis] == [200, 200]
    erste, zweite = (json.dumps(g["messages"][-1], ensure_ascii=False) for g in s37._LmStudio.gesehen)
    assert "Der Berater ist eben neu gestartet" in erste and "Der Berater ist eben neu gestartet" not in zweite


# --- Briefing ---------------------------------------------------------------------------------------------------------

def test_das_briefing_sagt_es():
    pfad = WURZEL / "bootstrap" / "consultant.md"
    if not pfad.is_file():
        pytest.skip("Briefing liegt hier nicht (Installation des Projekts)")
    text = " ".join(pfad.read_text(encoding="utf-8").split())
    assert ("Die Stützen ohne Modell (`stand`, `fakten`, `handabnahme`, `doppel`, `verwerfen`) fährst du selbst; einen "
            "ihrer Befehle gibst du ihm nie zum Abtippen.") in text
    assert "`{{PYTHON}} team/werkbank/werkbank.py handabnahme` fährst du selbst, wie `stand`" in text
    assert ("Eine zurückgenommene Kaskade behält ihre Nummer (ihr Ordner mit `zurueckgenommen.md` bleibt); eine "
            "Kaskade benennst du nie um.") in text
