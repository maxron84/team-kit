"""Skizze H, Welle S67 (Kit-BL-560 bis Kit-BL-562): Was Kaskade 4 in `Feld L` und ihre Handabnahme zeigten.

DER ANLASS (2026-12-21)
    Kaskade 4 holte Daten von einem Dienst im Netz. Der Auftrag beschrieb die Antworten aus dem Gedächtnis des
    Beraters, falsch; Plan, Code und Abnahmetests folgten ihm, die Attrappen antworteten, wie der Code es erwartete,
    und alles war grün. Erst die Handabnahme mit dem echten Schlüssel zeigte den Fehler, und laut der Doku des Dienstes
    an drei Stellen. Der Owner: „Wenn du fertig bist mit deinem aktuellen Lauf darfst du das Feldprojekt erneut
    analysieren.“ Dazu zwei Funde:
    (1) BL-560: Ein Auftrag, der einen Dienst im Netz nennt, trägt seine echte Antwort; ohne hält plan vor dem Modell
        an, und stand sagt es vorher.
    (2) BL-561: Der Berater probierte eine Vermutung aus, sie zeigte sich nicht, und stand nannte sie danach bei jedem
        Lauf wieder. Jetzt trägt werkbank.py frankfix --geprueft <notiz> den Befund ein, ohne Frage an den Menschen.
    (3) BL-562: werkbank.py frankfix --verwerfen <notiz> endete seit S64 an argparse („unrecognized arguments“, Exit
        2); die Tests riefen nur frankfix.main.
"""
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

import frankfix
import planer
import werkbank
from test_bl444_bl445_s25_testdatei_und_roter_plan import AUFTRAG, _projekt, _stand
from test_bl552_s64_spontane_frank_fixes import _abgeschlossen, _notiz
from test_bl552_s64_spontane_frank_fixes import _stand as _stand_zwischen

WERKBANK = Path(__file__).resolve().parents[1]
WURZEL = WERKBANK.parents[1]
DIENST = ("## Schnittstelle\n\n- Der Befehl `bezug` ruft `https://api.example.org/v4` ab, den Wettbewerb und den "
          "Tabellenstand.\n")
ANTWORT = ("## Lage\n\n- Die Antwort des Tabellenstands (Doku des Dienstes), gekürzt:\n\n```json\n"
           '{"standings": [{"table": [{"team": {"id": 5, "name": "Verein"}, "won": 3, "draw": 1, "lost": 0}]}]}\n'
           "```\n\n")


def _text(pfad):
    return " ".join(pfad.read_text(encoding="utf-8").replace("\n> ", "\n").split())


# --- (1) BL-560: der Dienst im Netz und seine echte Antwort --------------------------------------------------------

def test_dienst_adressen_nur_ausserhalb_der_zaeune_und_ohne_lokale():
    rumpf = ("- Abruf von `https://api.example.org/v4/competitions/BL1`, dann https://api.example.org/v4/x.\n"
             "- Test gegen http://127.0.0.1:8080/x und http://localhost/y.\n"
             "```json\n{\"crest\": \"https://bilder.example.org/5.png\"}\n```\n"
             "- Noch einmal: https://api.example.org/v4/competitions/BL1 und (https://doku.example.org/v4).\n")
    adressen, antwort = planer.dienst_adressen(rumpf)
    assert adressen == ["https://api.example.org/v4/competitions/BL1", "https://api.example.org/v4/x",
                        "https://doku.example.org/v4"]
    assert antwort is True


@pytest.mark.parametrize("zaun, zaehlt", [("json", True), ("JSON", True), ("xml", True), ("yaml", True),
                                          ("text", False), ("bash", False), ("", False), ("bauauftrag", False)])
def test_nur_ein_zaun_mit_einer_antwort_zaehlt(zaun, zaehlt):
    rumpf = f"- Abruf von https://api.example.org/v1.\n\n```{zaun}\n{{\"a\": 1}}\n```\n"
    assert planer.dienst_adressen(rumpf) == (["https://api.example.org/v1"], zaehlt)


def test_die_meldung_nennt_die_adresse_und_was_fehlt(git_repo):
    _projekt(git_repo, DIENST)
    satz = planer.dienst_meldung(git_repo, AUFTRAG)
    assert satz.startswith("Der Auftrag nennt einen Dienst im Netz (https://api.example.org/v4), aber keine echte "
                           "Antwort von ihm. Unter Lage gehört je Abruf die Antwort des Dienstes in einen Block "
                           "```json (antwortet er anders: ```xml, ```html, ```csv, ```yaml), gekürzt auf die Felder, "
                           "die das Programm liest"), satz
    assert satz.endswith("erst der echte Abruf zeigt den Fehler (Kit-BL-560)."), satz


def test_mit_der_antwort_oder_ohne_dienst_keine_meldung(git_repo):
    _projekt(git_repo, ANTWORT + DIENST)
    assert planer.dienst_meldung(git_repo, AUFTRAG) == ""
    (Path(git_repo) / AUFTRAG).write_text(
        "**Plan:** Kaskade 2 — Neu\n**Typ:** Bau\n**Auftrag:** Wie auf https://doku.example.org beschrieben.\n"
        "**Vorbild:** https://doku.example.org/v4\n---\n\n## Lage\n\n- Nur lokal: http://127.0.0.1:8080.\n",
        encoding="utf-8")
    assert planer.dienst_meldung(git_repo, AUFTRAG) == "", "der Kopf zählt nicht, lokale Adressen auch nicht"
    assert planer.dienst_meldung(git_repo, "plans/team-kaskade-9-fehlt/auftrag.md") == ""


def test_plan_haelt_vor_dem_modell_an(git_repo, monkeypatch, capsys):
    _projekt(git_repo, DIENST)

    def kein_modell(*_a, **_k):
        raise AssertionError("plan fragte das Modell")

    monkeypatch.setattr(planer, "lauf", kein_modell)
    monkeypatch.chdir(git_repo)
    assert werkbank.main(["plan", AUFTRAG]) == 7
    assert ("plan: Der Auftrag nennt einen Dienst im Netz (https://api.example.org/v4), aber keine echte Antwort "
            "von ihm.") in capsys.readouterr().err


def test_mit_der_antwort_fragt_plan_das_modell(git_repo, monkeypatch):
    _projekt(git_repo, ANTWORT + DIENST)
    gerufen = []
    monkeypatch.setattr(planer, "lauf", lambda _w, auftrag: gerufen.append(auftrag) or (0, "Plan geschrieben"))
    monkeypatch.chdir(git_repo)
    assert werkbank.main(["plan", AUFTRAG]) == 0
    assert gerufen == [AUFTRAG]


def test_stand_sagt_es_vor_dem_plan(git_repo, monkeypatch, capsys):
    _projekt(git_repo, DIENST)
    aus = _stand(git_repo, monkeypatch, capsys)
    assert "Der Auftrag nennt einen Dienst im Netz (https://api.example.org/v4), aber keine echte Antwort" in aus, aus
    assert ("Nächster Schritt laut Briefing: Schritt 1: die echte Antwort des Dienstes in den Auftrag, unter Lage je "
            "Abruf ein Block, wie das Briefing sagt: aus der Doku des Dienstes, sonst ruft der Mensch sie einmal ab; "
            f"committen, dann der Mensch: architekt plan {AUFTRAG} (Kit-BL-560).") in aus, aus
    assert "Befehl für den Menschen" not in aus


def test_mit_der_antwort_schweigt_stand(git_repo, monkeypatch, capsys):
    _projekt(git_repo, ANTWORT + DIENST)
    aus = _stand(git_repo, monkeypatch, capsys)
    assert "Dienst im Netz" not in aus and "Kit-BL-560" not in aus, aus


def test_briefing_und_karte_sagen_es():
    karte = " ".join((WERKBANK / "wissen" / "python" / "rest-client.md").read_text(encoding="utf-8").split())
    assert ("- Die Attrappe antwortet wie der Dienst: dieselben Felder in derselben Schachtelung wie die echte Antwort "
            "im Auftrag, jeder Name genau so geschrieben; ein Feld, das dort fehlt, denkt sie sich nicht aus.") in karte
    assert '- Eine Attrappe mit Feldern aus dem Gedächtnis (`"wins"`, wo der Dienst `"won"` schreibt)' in karte
    pfad = WURZEL / "bootstrap" / "consultant.md"
    if not pfad.is_file():
        pytest.skip("Das Briefing liegt nur im Kit; in einer Installation steht es unter .clinerules/.")
    briefing = " ".join(pfad.read_text(encoding="utf-8").split())
    for satz in ("Fragt das Programm einen Dienst im Netz ab, steht unter Lage je Abruf die Adresse und die echte "
                 "Antwort in einem Zaun json (antwortet er anders: xml, html, csv oder yaml), gekürzt auf die Felder, "
                 "die das Programm liest, jeder Name genau, wie der Dienst ihn schreibt.",
                 "Nie aus dem Gedächtnis: Sonst prüfen die Tests nur deine Annahme",
                 'curl -s -H "X-Auth-Token: DEIN_SCHLUESSEL" "<Adresse>" > notizen/antwort.json; echo "Exit $?"',
                 "Ohne Block hält `plan` vor dem Modell an."):
        assert satz in briefing, satz


def test_die_anleitung_zeigt_es_mit_beispiel():
    howto = WURZEL / "doku" / "howto-lokal-mit-cline.md"
    if not howto.is_file():
        pytest.skip("Die Anleitung liegt nur im Kit.")
    text = _text(howto)
    for satz in ("**Fragt dein Programm einen Dienst im Netz ab** (etwa eine REST-API für Wetter oder Sportdaten), "
                 "braucht der Auftrag eine echte Antwort dieses Dienstes.",
                 ('curl -s -H "X-Auth-Token: DEIN_SCHLUESSEL" "https://api.example.org/v1/wetter?ort=Bonn" > '
                  'notizen/antwort.json; echo "Exit $?"'),
                 "Statt `DEIN_SCHLUESSEL` trägst du deinen Schlüssel ein; er landet in keiner Datei des Projekts.",
                 '{"ort": "Bonn", "temperatur": 21.5, "einheit": "C"}',
                 "Fehlt die Antwort im Auftrag, hält `plan` an, bevor das Modell rechnet, und sagt, was fehlt."):
        assert satz in text, satz


# --- (2) BL-561: eine Vermutung, die sich nicht zeigt ---------------------------------------------------------------

def test_geprueft_nimmt_die_vermutung_aus_stand(git_repo, capsys):
    _abgeschlossen(git_repo)
    notiz = _notiz()
    aus = _stand_zwischen(git_repo, capsys)
    assert "Vermutungen ohne Prüfung" in aus, aus
    assert ("Zeigt er sich nicht, fragst du nicht: Du fährst werkbank.py frankfix --geprueft <Notiz> und sagst es dem "
            "Menschen in einem Satz (Kit-BL-561).") in aus, aus
    assert frankfix.main(["--geprueft", str(notiz)], git_repo) == 0
    assert "der Fehler zeigt sich nicht, so vermerkt; stand nennt sie nicht mehr (Kit-BL-561)" in (
        capsys.readouterr().out)
    assert (f"\nGeprüft: {date.today().isoformat()} — zeigt sich nicht: die Reproschritte zeigen das erwartete "
            "Verhalten\n") in notiz.read_text(encoding="utf-8")
    assert "Vermutungen ohne Prüfung" not in _stand_zwischen(git_repo, capsys)


@pytest.mark.parametrize("werte, code", [(["--geprueft"], 2), (["--geprueft", "a", "b"], 2),
                                         (["--geprueft", "notizen/fehlt.md"], 3)])
def test_geprueft_falsch_aufgerufen(git_repo, werte, code):
    assert frankfix.main(werte, git_repo) == code


def test_geprueft_nur_fuer_eine_vermutung(git_repo):
    keine = _notiz("frank-x.md", rolle="frank", text="# Frank lokal\n")
    assert frankfix.main(["--geprueft", str(keine)], git_repo) == 3
    assert "Geprüft:" not in keine.read_text(encoding="utf-8")


def test_briefing_und_anleitung_zur_vermutung():
    pfad = WURZEL / "bootstrap" / "consultant.md"
    if not pfad.is_file():
        pytest.skip("Briefing und Anleitung liegen nur im Kit.")
    briefing = " ".join(pfad.read_text(encoding="utf-8").split())
    assert ("Zeigt eine Vermutung beim Ausprobieren ihren Fehler nicht, fragst du nicht: `{{PYTHON}} "
            "team/werkbank/werkbank.py frankfix --geprueft <Notiz>`, und du sagst es dem Menschen in einem Satz "
            "(Kit-BL-561).") in briefing
    howto = WURZEL / "doku" / "howto-lokal-mit-cline.md"
    if howto.is_file():
        assert ("Zeigt sich der Fehler nicht, sagt er es dir in einem Satz und vermerkt es; fragen muss er dich dafür "
                "nicht, und das Kit nennt die Vermutung danach nicht mehr.") in _text(howto)


# --- (3) BL-562: die Schalter von frankfix auf der Kommandozeile ----------------------------------------------------

def _werkbank(repo, *werte):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("OPENROUTER", "CLAUDE", "TEAM_"))}
    return subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), *werte], cwd=repo, capture_output=True,
                          text=True, encoding="utf-8", timeout=60, env=env)


@pytest.mark.parametrize("schalter, marke", [("--verwerfen", "Verworfen:"), ("--geprueft", "Geprüft:")])
def test_die_schalter_kommen_durch_die_kommandozeile(git_repo, schalter, marke):
    notiz = _notiz()
    r = _werkbank(git_repo, "frankfix", schalter, str(notiz))
    assert r.returncode == 0, r.stderr
    assert "unrecognized arguments" not in r.stderr
    assert f"\n{marke} {date.today().isoformat()} — " in notiz.read_text(encoding="utf-8")


def test_ohne_notiz_oder_beide_schalter_falsch_aufgerufen(git_repo):
    notiz = _notiz()
    assert _werkbank(git_repo, "frankfix", "--geprueft").returncode == 2
    r = _werkbank(git_repo, "frankfix", "--verwerfen", str(notiz), "--geprueft", str(notiz))
    assert r.returncode == 2 and "Aufruf: werkbank.py frankfix [--verwerfen <notiz oder HM-n>] [--geprueft <notiz>]" in r.stderr
    assert "Verworfen:" not in notiz.read_text(encoding="utf-8")


def test_die_hilfe_nennt_beide():
    hilfe = subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "--hilfe"], capture_output=True, text=True,
                           encoding="utf-8", timeout=60).stdout
    assert "frankfix [--verwerfen <notiz oder HM-n>] [--geprueft <notiz>]" in hilfe
    assert "--geprueft <notiz>: Ausprobiert, ihr Fehler zeigt sich nicht" in hilfe
