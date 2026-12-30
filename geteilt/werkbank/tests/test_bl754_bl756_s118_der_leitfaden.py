"""Welle S118 (Kit-BL-754 bis Kit-BL-756): Der Leitfaden zum Ausprobieren liegt immer am selben Ort, geht von selbst
auf und kommt jederzeit wieder; das Diagramm, das bleibt, wie es ist, lässt auch unter Windows nichts offen; und zu
einem gemeldeten Fehler fragt der Berater erst, ob Frank ihn gleich behebt.

DER ANLASS
    Der Owner am 2026-12-30: „Bei den Handabnahmen ist häufig bis immer das Problem, dass ich keinen Leitfaden bekomme,
    oder nicht weiß wo ich ihn finde.“ Die Schritte standen im Chat, in einer Nachricht über mehrere Bildschirme, und in
    einer Datei, deren Namen ihm niemand sagte. Bei der Probe dazu fiel auf: Unter Windows galt der Baum nach einer
    zweiten Handabnahme als geändert, ohne dass Git einen Unterschied zeigte.
    Am selben Tag: „Warum wurde jetzt eine K2 gestartet statt einem Frankfix?“ Gemeldet hatte der Owner einen Fehler.
    Die Regel dazu stand im Briefing; stand nannte als Nächstes nur die Kaskade, und daran hielt sich der Berater.

WAS HIER GEPRUEFT WIRD
    (1) Der Text: je Schritt eine Überschrift, was er tippt in einem Kasten, was er sieht, am Ende A, B und C.
    (2) handabnahme schreibt ihn erst, wenn die Schritte passen, öffnet ihn einmal und gibt dem Berater eine kurze
        Nachricht; jeder Pfad darin lässt sich in Cline anklicken.
    (3) werkbank.py leitfaden: bereit, noch nicht fertig, nichts Neues, noch gar nichts.
    (4) stand nennt ihn; Git kennt ihn nicht.
    (5) Der Aufruf einer Datei ohne Startblock ist kein Schritt.
    (6) Das Diagramm und die Zeilenenden.
    (7) Zwischen zwei Kaskaden und nach einem B nennt stand die Frage nach Frank.
    (8) Berater und Howto sagen, wo der Leitfaden liegt.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

import diagramm
import handabnahme
import kitpfade
import leitfaden
import stand
from test_bl487_s43_handabnahme import (_antworten, _commit, _git, _kaskade, _schreibe, _schritt, _schritte,
                                        _stand)

WERKBANK = Path(__file__).resolve().parents[1]
KIT = Path(__file__).resolve().parents[3]
# So erkennt Cline 4.1.30 einen Pfad, den es anklickbar macht: allein in Backticks
ANKLICKBAR = re.compile(r"^(?!/)[\w\-./]+(?<!/)$", re.ASCII)
START = "1. So startest du es:\n\n   ```\n   bash src/werkzeug.sh --hilfe\n   ```\n\n   Du siehst die Hilfe.\n"
ZWEI = START + "2. Ein leerer Wert, `bash src/werkzeug.sh \"\"`, endet mit einer Meldung.\n"


@pytest.fixture
def notizen(monkeypatch):
    """Der Notizordner, wie ihn ein Projekt hat: notizen/ in seiner Wurzel."""
    monkeypatch.delenv("WERKBANK_NOTIZEN")


@pytest.fixture
def editor(tmp_path, monkeypatch):
    """Ein Editor, der nur aufschreibt, womit und wo er gerufen wurde; liefert eine Funktion, die es liest."""
    zettel, skript = tmp_path / "geoeffnet.txt", tmp_path / "editor.py"
    skript.write_text("import os, sys\nwith open(sys.argv[1], 'a', encoding='utf-8') as f:\n"
                      "    f.write(' '.join(sys.argv[2:]) + ' in ' + os.path.basename(os.getcwd()) + '\\n')\n",
                      encoding="utf-8")
    if os.name == "nt":
        start = tmp_path / "editor.cmd"
        start.write_text(f'@"{sys.executable}" "{skript}" "{zettel}" %*\n', encoding="utf-8")
    else:
        start = tmp_path / "editor"
        start.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{skript}" "{zettel}" "$@"\n', encoding="utf-8")
        start.chmod(0o755)
    monkeypatch.setenv(leitfaden.EDITOR, str(start))
    monkeypatch.setattr(leitfaden, "OEFFNEN_S", 60)
    return lambda: zettel.read_text(encoding="utf-8").splitlines() if zettel.exists() else []


def _nachricht(aus):
    """Was der Berater dem Menschen schreiben soll: zwischen Punkt 3 und Punkt 4."""
    return aus.split("keine Frage zum Selbst-Fahren:\n", 1)[1].split("\n4. ", 1)[0]


# --- (1) der Text ----------------------------------------------------------------------------------------------------

def test_was_er_tippt_steht_in_einem_kasten():
    assert leitfaden.punkt("4. Ein Tippfehler beendet nichts.\n   Du tippst: `1`, dann `drei`\n"
                           "   Du siehst: „Keine Zahl“\n   Du tippst: `3`\n   Du siehst: „Es sind 3 Kisten.“\n") == (
        "Ein Tippfehler beendet nichts.\n\nDu tippst, nach jeder Zeile Enter:\n\n```text\n1\ndrei\n```\n\n"
        "Du siehst: „Keine Zahl“\n\nDu tippst, dann Enter:\n\n```text\n3\n```\n\nDu siehst: „Es sind 3 Kisten.“")


def test_nur_enter_und_eine_zweite_zeile():
    assert "Du drückst nur Enter." in leitfaden.punkt("2. Leer.\n   Du tippst: Enter\n   Du siehst: „Nichts“")
    zwei = leitfaden.punkt("2. Viel.\n   Du tippst: `1`,\n   `2`, Enter\n   Du siehst: „3“")
    assert f"```text\n1\n2\n{leitfaden.NUR_ENTER}\n```" in zwei or "```text\n1\n2\n```" in zwei, zwei


def test_steht_mehr_dabei_bleibt_die_zeile_wie_sie_ist():
    satz = "Du tippst: `1` für die Liste, bei schlechtem Netz `2`"
    assert leitfaden.punkt(f"2. Wahl.\n   {satz}\n   Du siehst: „Liste“") == f"Wahl.\n\n{satz}\n\nDu siehst: „Liste“"


def test_ein_befehl_im_satz_steht_noch_einmal_zum_kopieren():
    assert leitfaden.punkt('2. Ein leerer Wert, `bash src/werkzeug.sh ""`, endet mit einer Meldung.') == (
        'Ein leerer Wert, `bash src/werkzeug.sh ""`, endet mit einer Meldung.\n\n```text\nbash src/werkzeug.sh ""\n```')
    eigener = leitfaden.punkt(START.replace("startest du es:", "startest du es, mit `bash src/werkzeug.sh`:"))
    assert eigener.count("```") == 2, "steht der Befehl schon in einem Kasten, kommt kein zweiter dazu"
    assert "\nbash src/werkzeug.sh --hilfe\n" in eigener, "ohne den Einzug der Liste"


def test_der_ganze_leitfaden(git_repo, notizen):
    _kaskade(git_repo, 1)
    _schritte(git_repo, ZWEI)
    text = leitfaden.text(git_repo, handabnahme.lage(git_repo))
    folge = ["# Leitfaden: Kaskade 1 ausprobieren\n",
             "**Das ist neu:**\n\n- **Kaskade 1 — Hilfe:** Der Befehl --hilfe zeigt die Hilfe. Ein leerer Wert endet",
             "## So geht es\n\n1. Öffne ein neues Terminal: in ", "Das Terminal des Beraters lässt du laufen.\n",
             "## Schritt 1 von 2\n\nSo startest du es:\n", "## Schritt 2 von 2\n\nEin leerer Wert, ",
             "## Wie war es?\n\nSchreib dem Berater in Cline einen Buchstaben:\n\n- **A** — passt",
             "- **B** — etwas stimmt nicht: schreib ihm in einem Satz, was.\n- **C** — jetzt nicht, später",
             "Dieser Leitfaden liegt immer hier: `notizen/leitfaden.md`.", f"```text\n{leitfaden.BEFEHL}\n```\n"]
    orte = [text.find(teil) for teil in folge]
    assert -1 not in orte and orte == sorted(orte), list(zip(orte, folge))
    assert "Schon erledigt" not in text and "Beim letzten Mal" not in text and "Kit-BL" not in text


# --- (2) handabnahme -------------------------------------------------------------------------------------------------

def test_erst_wenn_die_schritte_passen(git_repo, notizen, editor, capsys):
    _kaskade(git_repo, 1)
    datei = _schritte(git_repo, "1. Fahr `bash -c 'echo x'`.\n")
    erster = capsys.readouterr().out
    assert "Passen sie, macht es daraus den Leitfaden, öffnet ihn dem Menschen im Editor und gibt dir die" in erster
    assert handabnahme.main([], git_repo) == 0
    falsch = capsys.readouterr().out
    for aus in (erster, falsch):
        assert "So gehst du vor:\n1. Schreib unter" in aus and "Dein Leitfaden" not in aus and "Wie war es?" not in aus
    assert not leitfaden.pfad(git_repo).exists() and editor() == []
    datei.write_text(datei.read_text(encoding="utf-8").replace("1. Fahr `bash -c 'echo x'`.\n", ZWEI), encoding="utf-8")
    assert handabnahme.main([], git_repo) == 0
    aus = capsys.readouterr().out
    assert "Leitfaden: notizen/leitfaden.md — eben geschrieben und beim Menschen im Editor geöffnet" in aus, aus
    assert "So gehst du vor:" not in aus and "\n3. Schreib ihm genau diese Nachricht." in aus
    assert editor() == ["-r notizen/leitfaden.md in repo"], "einmal, im Fenster mit dem Projekt"
    assert "## Schritt 2 von 2" in (git_repo / "notizen/leitfaden.md").read_text(encoding="utf-8")


def test_die_nachricht_ist_kurz_und_jeder_pfad_laesst_sich_anklicken(git_repo, notizen, editor, capsys):
    _kaskade(git_repo, 1)
    _schritte(git_repo, ZWEI)
    capsys.readouterr()
    handabnahme.main([], git_repo)
    text = _nachricht(capsys.readouterr().out)
    zeilen = [z for z in text.splitlines() if z]
    assert zeilen[0] == "**Kaskade 1 ist fertig: Probier aus, was gebaut ist, bevor die nächste beginnt.**"
    assert zeilen[1].startswith("**Dein Leitfaden:** `notizen/leitfaden.md` (2 Schritte). Er ist in deinem Editor "
                                "schon offen.")
    assert len(zeilen) <= 8 and "bash src/werkzeug.sh" not in text, "alles auf einmal zu sehen, ohne die Schritte"
    pfade = re.findall(r"`([^`]+)`", text)
    assert pfade == ["notizen/leitfaden.md", "plans/diagramm.md"]
    for p in pfade:
        assert ANKLICKBAR.match(p) and (git_repo / p).is_file(), p
    assert "Kit-BL" not in text and "werkbank.py" not in text


def test_geht_er_nicht_von_selbst_auf_sagt_sie_es_nicht(git_repo, notizen, capsys):
    """Im Test öffnet sich nichts (conftest: WERKBANK_EDITOR=aus); so ist es auch ohne Editor."""
    _kaskade(git_repo, 1)
    _schritte(git_repo)
    capsys.readouterr()
    handabnahme.main([], git_repo)
    aus = capsys.readouterr().out
    assert "Leitfaden: notizen/leitfaden.md — eben geschrieben (Kit-BL-754)." in aus, aus
    assert "`notizen/leitfaden.md` (1 Schritt). Klick den Namen an, dann geht er auf." in _nachricht(aus)


def test_kein_test_oeffnet_den_editor_der_maschine(git_repo, monkeypatch):
    def nie(*_, **__):
        raise AssertionError("hier darf kein Programm starten")
    _schreibe(leitfaden.pfad(git_repo).parent, leitfaden.DATEINAME, "x\n")
    monkeypatch.setattr(leitfaden.subprocess, "run", nie)
    monkeypatch.setattr(leitfaden.shutil, "which", lambda name: name)
    assert os.environ[leitfaden.EDITOR] == "aus" and leitfaden.oeffnen(git_repo) is False
    monkeypatch.delenv(leitfaden.EDITOR)
    assert leitfaden.oeffnen(git_repo) is False


def test_ein_editor_der_nicht_antwortet_haelt_nichts_auf(git_repo, editor, monkeypatch):
    _schreibe(leitfaden.pfad(git_repo).parent, leitfaden.DATEINAME, "x\n")

    def zu_lang(befehl, **angaben):
        raise subprocess.TimeoutExpired(befehl, angaben["timeout"])
    monkeypatch.setattr(leitfaden.subprocess, "run", zu_lang)
    assert leitfaden.oeffnen(git_repo) is False
    monkeypatch.setenv(leitfaden.EDITOR, "gibt-es-nicht-754")
    assert leitfaden.oeffnen(git_repo) is False


@pytest.mark.parametrize("system, umgebung, offen", [
    ("linux", {"WAYLAND_DISPLAY": "wayland-0"}, True), ("linux", {"DISPLAY": ":0"}, True), ("linux", {}, False),
    ("linux", {"DISPLAY": ""}, False), ("darwin", {}, True), ("win32", {}, True)])
def test_ohne_bildschirm_behauptet_das_kit_nichts(git_repo, monkeypatch, system, umgebung, offen):
    """Welle S119 (Kit-BL-762), nachgesehen mit VSCodium 1.143 unter Linux: Ohne Bildschirm endet codium -r mit 0 und
    öffnet nichts. Der Berater schrieb dann „Er ist in deinem Editor schon offen“."""
    _schreibe(leitfaden.pfad(git_repo).parent, leitfaden.DATEINAME, "x\n")
    gerufen = []
    monkeypatch.setattr(leitfaden.sys, "platform", system)
    monkeypatch.setattr(leitfaden.shutil, "which", lambda name: name)
    monkeypatch.setattr(leitfaden.subprocess, "run",
                        lambda befehl, **_: gerufen.append(befehl[:2]) or subprocess.CompletedProcess(befehl, 0))
    for name in (leitfaden.EDITOR, "PYTEST_CURRENT_TEST", "WAYLAND_DISPLAY", "DISPLAY"):
        monkeypatch.delenv(name, raising=False)
    for name, wert in umgebung.items():
        monkeypatch.setenv(name, wert)
    assert leitfaden.oeffnen(git_repo) is offen
    assert gerufen == ([["codium", "-r"]] if offen else [])


def test_einen_eigenen_editor_ruft_das_kit_auch_ohne_bildschirm(git_repo, editor, monkeypatch):
    """Nennt der Mensch selbst ein Programm (WERKBANK_EDITOR), weiß er, was es kann."""
    _schreibe(leitfaden.pfad(git_repo).parent, leitfaden.DATEINAME, "x\n")
    for name in ("WAYLAND_DISPLAY", "DISPLAY"):
        monkeypatch.delenv(name, raising=False)
    assert leitfaden.oeffnen(git_repo) is True and len(editor()) == 1


def test_mit_der_probe_bleibt_es_unter_den_30_sekunden_von_cline():
    import handprobe
    assert handprobe.FRIST_S + leitfaden.OEFFNEN_S <= 20


# --- (3) das Verb ----------------------------------------------------------------------------------------------------

def test_das_verb_sagt_immer_wo_er_ist(git_repo, notizen, editor, capsys, monkeypatch):
    monkeypatch.setattr(leitfaden, "_am_bildschirm", lambda: True)

    def verb():
        assert leitfaden.main(git_repo) == 0
        return capsys.readouterr().out
    assert verb().startswith("Es gibt noch nichts auszuprobieren: Der Leitfaden kommt, wenn eine Kaskade gebaut")
    _kaskade(git_repo, 1)
    assert "ist noch nicht fertig" in (aus := verb()) and "schreib ihm in Cline: „Weiter mit K1.“" in aus, aus
    datei = _schritte(git_repo, ZWEI)
    capsys.readouterr()
    assert "ist noch nicht fertig" in verb() and editor() == [], "geprüft hat die Schritte noch niemand"
    handabnahme.main([], git_repo)
    capsys.readouterr()
    aus = verb()
    assert aus.startswith("Leitfaden: notizen/leitfaden.md — eben im Editor geöffnet.\n\n# Leitfaden: Kaskade 1"), aus
    assert len(editor()) == 2, "einmal von selbst, einmal auf Zuruf"
    leitfaden.pfad(git_repo).unlink()
    _antworten(git_repo, 1, "A — passt")
    aus = verb()
    assert aus.startswith("Gerade gibt es nichts Neues auszuprobieren. Das ist der letzte Leitfaden.\nLeitfaden: "), aus
    assert "**Schon erledigt.** Deine Antwort war: „A — passt“" in aus and leitfaden.pfad(git_repo).is_file()
    datei.write_text(datei.read_text(encoding="utf-8").replace("A — passt", "C — morgen"), encoding="utf-8")
    assert "**Auf später verschoben.** Du kannst es jederzeit nachholen." in verb()


def test_der_berater_bekommt_nur_den_ort(git_repo, notizen, editor, capsys):
    """Er liest die Ausgabe eines Befehls, kein Terminal; den ganzen Text schriebe er sonst wieder in den Chat."""
    _kaskade(git_repo, 1)
    _schritte(git_repo, ZWEI)
    handabnahme.main([], git_repo)
    capsys.readouterr()
    assert leitfaden.main(git_repo) == 0
    aus = capsys.readouterr().out
    assert aus.startswith("Leitfaden: notizen/leitfaden.md — eben im Editor geöffnet.\nSag dem Menschen in einem Satz")
    assert "`notizen/leitfaden.md`, zum Anklicken" in aus and "Schritt 1" not in aus and len(aus.splitlines()) == 2


@pytest.mark.parametrize("terminal, cline, mensch", [(True, None, True), (True, "true", False), (False, None, False)])
def test_wer_zusieht(monkeypatch, terminal, cline, mensch):
    """Cline startet Befehle ohne Terminal oder, je nach Einstellung, in einem eigenen mit CLINE_ACTIVE."""
    monkeypatch.setattr(sys, "stdout", type("Ausgabe", (), {"isatty": lambda self: terminal})())
    monkeypatch.delenv("CLINE_ACTIVE", raising=False)
    if cline:
        monkeypatch.setenv("CLINE_ACTIVE", cline)
    wer = leitfaden._am_bildschirm()
    monkeypatch.undo()
    assert wer is mensch


def test_das_verb_ueber_die_kommandozeile(git_repo):
    r = subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "leitfaden"], cwd=git_repo, capture_output=True,
                       text=True, encoding="utf-8", timeout=60)
    assert r.returncode == 0 and r.stdout.startswith("Es gibt noch nichts auszuprobieren"), r.stdout + r.stderr
    hilfe = subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "--hilfe"], capture_output=True, text=True,
                           encoding="utf-8", timeout=60).stdout
    assert "\n  leitfaden                     Fuer dich, jederzeit, ohne Modell (Welle S118)" in hilfe
    assert leitfaden.BEFEHL == f"{kitpfade.PYTHON} team/werkbank/werkbank.py leitfaden"


# --- (4) stand, die Antwort und Git ----------------------------------------------------------------------------------

def test_stand_nennt_ihn_solange_er_gilt(git_repo, notizen, capsys):
    _schreibe(git_repo, ".gitignore", "/notizen/\n", anhaengen=True)  # so trägt es install in jedes Projekt ein
    _kaskade(git_repo, 1)
    satz = "Leitfaden für den Menschen: notizen/leitfaden.md. Findet er ihn nicht, fährst du werkbank.py leitfaden"
    datei = _schritte(git_repo, ZWEI)
    capsys.readouterr()
    assert satz not in _stand(git_repo, capsys), "erst, wenn er daliegt"
    handabnahme.main([], git_repo)
    capsys.readouterr()
    assert satz in _stand(git_repo, capsys)
    assert "notizen" not in _git(git_repo, "status", "--short", "--untracked-files=all"), "er hält keinen Lauf an"
    datei.write_text(datei.read_text(encoding="utf-8").replace("Ein leerer Wert", "Kein Wert"), encoding="utf-8")
    assert satz not in _stand(git_repo, capsys), "die Schritte sind seitdem andere"


def test_nach_der_antwort_sagt_er_dass_es_erledigt_ist(git_repo, notizen, editor, capsys):
    _kaskade(git_repo, 1)
    _schritte(git_repo, ZWEI)
    handabnahme.main([], git_repo)
    _antworten(git_repo, 1, "B — Die Hilfe fehlt.")
    assert handabnahme.main([], git_repo) == 0
    text = leitfaden.pfad(git_repo).read_text(encoding="utf-8")
    assert "**Schon erledigt.** Deine Antwort war: „B — Die Hilfe fehlt.“" in text and len(editor()) == 1
    _kaskade(git_repo, 2, name="mehr")
    _schritte(git_repo, START, n=2)
    handabnahme.main([], git_repo)
    zweiter = leitfaden.pfad(git_repo).read_text(encoding="utf-8")
    assert zweiter.startswith("# Leitfaden: Kaskade 2 ausprobieren\n")
    assert "**Beim letzten Mal fandest du:** „Die Hilfe fehlt.“ Schau, ob das jetzt passt." in zweiter
    handabnahme.main(["1"], git_repo)
    assert leitfaden.pfad(git_repo).read_text(encoding="utf-8") == zweiter, "der einer anderen Kaskade bleibt"


# --- (5) der Startblock ----------------------------------------------------------------------------------------------

MAIN = "def main():\n    print('x')\n    return 0\n"


@pytest.mark.parametrize("aufruf", ["src/liste.py", "-m src.liste"])
def test_ein_aufruf_der_nichts_tut_ist_kein_schritt(git_repo, notizen, capsys, aufruf):
    _kaskade(git_repo, 1)
    _schreibe(git_repo, "src/liste.py", MAIN)
    _schritte(git_repo, f"1. Starten: `{kitpfade.PYTHON} {aufruf}`\n")
    capsys.readouterr()
    handabnahme.main([], git_repo)
    aus = capsys.readouterr().out
    assert "noch keine Handabnahme: src/liste.py tut beim Aufruf nichts, ihm fehlt der Startblock" in aus
    assert "Achtung (Kit-BL-544): src/liste.py" in aus and not leitfaden.pfad(git_repo).exists()
    assert "B mit diesem Satz und committest: git add plans/kaskade-1-handabnahme.md && git commit -m " in aus
    _schreibe(git_repo, "src/liste.py", MAIN + "\n\nif __name__ == \"__main__\":\n    raise SystemExit(main())\n")
    handabnahme.main([], git_repo)
    aus = capsys.readouterr().out
    assert "Die Schritte passen (Kit-BL-504)." in aus and "Achtung" not in aus, aus
    assert leitfaden.pfad(git_repo).is_file()


# --- (6) das Diagramm und die Zeilenenden ----------------------------------------------------------------------------

def test_das_diagramm_laesst_unter_windows_nichts_offen(git_repo, capsys):
    """core.autocrlf=true, wie es git unter Windows einrichtet: im Commit LF, auf der Platte CRLF."""
    _git(git_repo, "config", "core.autocrlf", "true")
    _kaskade(git_repo, 1)
    diagramm.schreiben(git_repo, 1)
    _commit(git_repo, "docs(plan): Diagramm")
    ziel = git_repo / diagramm.pfad()
    ziel.unlink()
    _git(git_repo, "checkout", "--", diagramm.pfad())
    assert b"\r\n" in ziel.read_bytes() and _git(git_repo, "status", "--short") == ""
    for vorher in (ziel.read_bytes(), ziel.read_bytes().replace(b"\r\n", b"\n"), b"ein anderer Text\n", None):
        if vorher is None:
            ziel.unlink()
        else:
            ziel.write_bytes(vorher)
        assert diagramm.schreiben(git_repo, 1)["gleich"]
        assert _git(git_repo, "status", "--short") == "", vorher
        assert b"\r\n" in ziel.read_bytes(), vorher


# --- (7) ein gemeldeter Fehler ist keine Kaskade ----------------------------------------------------------------------

FRAGE = ("A — Frank behebt es gleich (Frank-Fix); B — die nächste Kaskade behebt es; C — nicht weiter verfolgen")


def test_zwischen_zwei_kaskaden_nennt_stand_die_frage_nach_frank(git_repo, capsys):
    _kaskade(git_repo, 1)
    _antworten(git_repo, 1, "A")
    schritt = _schritt(_stand(git_repo, capsys))
    assert schritt.startswith("Schritt 4: Die Kosten von Kaskade 1 sind gebucht") and FRAGE in schritt, schritt
    assert "Meldet er einen Fehler, auch mit „es soll …“, fragst du ihn: A" in schritt
    assert schritt.index(FRAGE) < schritt.index("Will er etwas Neues, beginnt die nächste Kaskade"), "erst der Fehler"
    assert "Danach beginnt die nächste Kaskade" not in schritt


def test_nach_einem_b_kommt_erst_frank(git_repo, capsys):
    _kaskade(git_repo, 1)
    _antworten(git_repo, 1, "B — Die Summe stimmt nicht.")
    for aus in (_schritt(_stand(git_repo, capsys)), _aus(git_repo, capsys)):
        frank, kaskade = aus.find("schlägst du ihn als A vor (Frank-Fix)"), aus.find("Sonst beginnt der Auftrag der")
        assert 0 < aus.find("fand: „Die Summe stimmt nicht.“ Hat Frank es noch nicht behoben") < frank < kaskade, aus


def _aus(repo, capsys):
    assert handabnahme.main([], repo) == 0
    return capsys.readouterr().out


def test_dieselbe_frage_wie_im_briefing():
    satz = _text("bootstrap", "consultant.md")
    assert FRAGE in stand.WAS_KOMMT and f"Du fragst: {FRAGE}." in satz
    assert "**Er meldet einen Fehler,** auch mit „es soll …“: nie gleich ein Auftrag, erst die Frage aus" in satz


# --- (8) wo es steht -------------------------------------------------------------------------------------------------

def _text(*teile):
    pfad = KIT.joinpath(*teile)
    if not pfad.is_file():
        pytest.skip("liegt nur im Kit")
    return " ".join(pfad.read_text(encoding="utf-8").split())


def test_der_berater_weiss_es():
    satz = _text("bootstrap", "consultant.md")
    assert "Leitfaden" in satz and "`werkbank.py leitfaden`" in satz


def test_das_howto_sagt_wo_er_liegt():
    satz = _text("doku", "howto-lokal-mit-cline.md")
    assert "`notizen/leitfaden.md`" in satz and "team/werkbank/werkbank.py leitfaden" in satz
