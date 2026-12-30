"""Welle S118 (Kit-BL-757 bis Kit-BL-760): was Kaskade 2 des Feldprojekts in PowerShell zeigte, nachgelesen im Gespräch
mit dem Berater am 2026-12-30.

(1) Kit-BL-757: Jede gebaute Sequenz endet mit Exit 46, weil danach die Fragen für den Abschluss offen sind. Die
    Erinnerung an jeder weiteren Anfrage nannte nur die Zahl; der Berater suchte ein Dutzend Aufrufe lang.
(2) Kit-BL-758: Elf Suchen nach mehreren Wörtern mit git grep fanden nichts, weil -E fehlte. Er hielt das für die
    Antwort. Die nächste Anfrage sagt ihm jetzt, woran es lag.
(3) Kit-BL-759: Der Mensch las in Schritt 1, LM Studio laufe dabei an; das Programm hat damit nichts zu tun.
(4) Kit-BL-760: Der Text für Menschen zitierte eine Meldung mit „zwölf“, auf dem Bildschirm steht 12.
"""
import types

import pytest

import abschluss
import consultant
import handabnahme
import openrouter
from modellwahl import MODELL_GROSS
from test_bl430_s19_berater import MIT_TEXT, _gespraech
from test_bl487_s43_handabnahme import _commit, _kaskade, _schreibe
from test_bl507_bl512_s50_was_die_handabnahme_von_k11_zeigte import _befehle

AUFTRAG = {"zeile": "x", "freigabe": "A", "kaskade": 2, "eingabe": (3, "A"), "halte": 1}


# --- (1) Exit 46 -----------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("art", ["sequenz", "abschluss"])
def test_die_erinnerung_sagt_was_exit_46_hier_heisst(art):
    text = consultant.Fahrer.erinnern(dict(AUFTRAG, art=art), "pwsh sequenz.ps1", 46, False, "17:56")
    assert ("mit Exit 46. Das ist hier das normale Ende: 46 heißt nur, dass danach noch Fragen für den Abschluss offen "
            "waren. Ein Fund, der den Menschen braucht, ist es nicht; den nennt stand (Kit-BL-757). Es läuft nichts "
            "mehr, und du wartest auf keinen Lauf. Die Freigabe A des Menschen gilt weiter") in text, text
    assert "Halt" not in text


@pytest.mark.parametrize("art, code, abgebrochen", [("sequenz", 0, False), ("plan", 46, False), ("frankfix", 0, False),
                                                    ("sequenz", 44, False), ("sequenz", 130, True)])
def test_sonst_bleibt_die_erinnerung_wie_sie_ist(art, code, abgebrochen):
    text = consultant.Fahrer.erinnern(dict(AUFTRAG, art=art), "bash x", code, abgebrochen, "17:56")
    assert f"mit Exit {code}. Es läuft nichts mehr, und du wartest auf keinen Lauf." in text and "BL-757" not in text


# --- (2) git grep mit | ----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("zeile, woertlich", [
    ("git grep -n -e 'offen|HM-' plans/beutebuch.md | Select-Object -First 20", True),
    ("git grep -n \"Eingabe|Ausgabe\" -- src", True),
    ("cd projekt && git grep -ln 'eins|zwei'; ls", True),
    ("git grep -nE 'eins|zwei' -- src", False),
    ("git grep -n -E 'eins|zwei'", False),
    ("git grep -nP 'eins|zwei'", False),
    ("git grep --extended-regexp 'eins|zwei'", False),
    ("git grep -nF 'a|b' -- src", False),
    ("git grep -n '^## Stufe\\|^- ' -- plans", False),
    ("git grep -n '| Prüfbefehl |' -- doku", False),
    ("git grep -n 'eins' -- src | Select-String -Pattern 'zwei|drei'", False),
    ("git log --oneline | grep 'eins|zwei'", False),
    ("python team/werkbank/werkbank.py stand", False),
])
def test_eine_suche_die_nichts_finden_kann(zeile, woertlich):
    assert consultant.sucht_woertlich(zeile) is woertlich, zeile


def test_die_naechste_anfrage_sagt_wie_man_mehrere_woerter_sucht(monkeypatch):
    monkeypatch.setenv("WERKBANK_BERATER_DENKSTUFE", "aus")
    gesehen = _gespraech([_befehle("git grep -n -e 'eins|zwei' -- src", "git grep -n 'drei|vier'"), MIT_TEXT, MIT_TEXT],
                         ["eins", "zwei", "drei"])
    assert [g["messages"][-1]["content"] for g in gesehen] == ["eins", "zwei\n\n" + consultant.SUCHE_WOERTLICH, "drei"]
    assert "git grep -nE 'eins|zwei' -- <Datei>" in consultant.SUCHE_WOERTLICH
    assert not consultant.sucht_woertlich(consultant.SUCHE_WOERTLICH), "der Rat selbst sucht richtig"


# --- (3) LM Studio nur, wo das Programm es braucht -------------------------------------------------------------------

def test_ohne_lm_studio_im_programm_steht_nichts_davon_in_der_anleitung(git_repo, capsys):
    _kaskade(git_repo, 1)
    assert handabnahme.main([], git_repo) == 0
    aus = capsys.readouterr().out
    assert "und sehen soll es der Mensch.\n" in aus and "LM Studio" not in aus, aus


@pytest.mark.parametrize("zeile, braucht", [
    ("curl -s http://localhost:1234/v1/models", True), ("$url = 'http://127.0.0.1:1234'", True),
    ("import lmstudio", True), ("# spricht mit LM Studio", True), ("lms load modell", True),
    ("echo Filmstudio", False), ("echo helms", False), ("curl http://localhost:12345", False), ("echo 1234", False),
])
def test_woran_das_kit_lm_studio_erkennt(git_repo, zeile, braucht):
    _kaskade(git_repo, 1)
    _schreibe(git_repo, "src/frage.sh", zeile + "\n")
    _commit(git_repo, "feat: fragen")
    assert handabnahme.braucht_lm_studio(git_repo) is braucht


# --- (4) ein Zitat bleibt, wie es ist --------------------------------------------------------------------------------

MATERIAL = "Meldung „Zu viele Namen: maximal 12.“ in Rot; »Noch 3 Versuche« bleibt.\n"


@pytest.mark.parametrize("text, erwartet", [
    ("Es kommt »Zu viele Namen: maximal zwölf.« in Rot.", "Es kommt »Zu viele Namen: maximal 12.« in Rot."),
    ("Es kommt „Zu viele Namen: maximal zwölf.“ und zwölf Zeilen.",
     "Es kommt „Zu viele Namen: maximal 12.“ und zwölf Zeilen."),
    ("Dort steht »Noch drei Versuche«.", "Dort steht »Noch 3 Versuche«."),
    ("Dort steht »Zu viele Namen: maximal 12.«.", "Dort steht »Zu viele Namen: maximal 12.«."),
    ("Das Wort »zwei Dinge« steht dort nicht.", "Das Wort »zwei Dinge« steht dort nicht."),
])
def test_ein_zitat_behaelt_seine_ziffern(text, erwartet):
    assert abschluss.zitate_richten(text, MATERIAL) == erwartet


def test_der_text_fuer_menschen_kommt_mit_dem_zitat_wie_es_ist(monkeypatch):
    antwort = "Es ging um zwölf Namen. Darüber kommt »Zu viele Namen: maximal zwölf.« in Rot. Offen bleibt nichts."
    monkeypatch.setattr(openrouter, "auftrag", lambda *a, **k: types.SimpleNamespace(
        text=antwort, prompt_token=1, ausgabe_token=1, denk_token=0, einlesen_s=0.0, erzeugen_s=0.0))
    anfrage = abschluss.auftrag_menschen("T", "A", "", MATERIAL)
    erg = abschluss.menschen("http://probe.example", MODELL_GROSS, anfrage, belege=MATERIAL)
    assert erg["versuche"] == 1 and erg["fehler"] == []
    assert erg["text"] == antwort.replace("maximal zwölf", "maximal 12")
    assert "übernimmst du wörtlich, auch seine Zahlen." in abschluss.AUFTRAG_MENSCHEN
