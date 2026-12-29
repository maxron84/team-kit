"""Skizze H, Welle S105 (Kit-BL-724): Der Mensch änderte sein Programm mit Absicht; der alte Test passt sich an.

Im Probelauf stellte ein Mensch seine Liste von „1. Anna“ auf „1: Anna“ um. Das Kit kannte nur den Weg zurück: Frank
stellte den Punkt wieder her, obwohl der Mensch geantwortet hatte, der Doppelpunkt bleibt, und der Berater meldete das
Gegenteil.

WAS HIER GEPRUEFT WIRD
    (1) Die Zeile Test anpassen: <Testdatei> in frankfix.md, und wer zuletzt am Programm war.
    (2) Welche neue Fassung gilt: jeder Fall bleibt, keine Prüfung fällt weg, kein Absturz wird zur Vorschrift; ein
        Kommentar im Programm, der noch das Alte sagt, geht mit, sonst ändert sich am Programm nichts.
    (3) Der Lauf mit einem Modell als Attrappe: angepasst, nicht in Form, kaputt statt geändert, kein Modell.
    (4) stand nennt die Frage statt des Befehls, solange die Tests rot sind; der Hinweis nach dem Lauf auch.
"""
import difflib
import json
import subprocess
import sys
from datetime import datetime
from types import SimpleNamespace

import pytest

import bausteine
import consultant
import frankfix
import planer
import stand
import testheute
from test_bl536_s58_das_diagramm import _commit, _schreibe
from test_bl552_s64_spontane_frank_fixes import _frankfix, _git

DATEI = "tests/test_k1_stufe1.py"
LISTE = '"""liste: zeigt."""\n\n\ndef zeile(nr, wer):\n    """Liefert 1. {wer}."""\n    return f"{nr}. {wer}"\n\n\n' \
        'def leer():\n    """Ohne Eintrag."""\n    return "Noch nichts da."\n'
HEUTE = LISTE.replace("{nr}. ", "{nr}: ")  # der Docstring sagt noch „Liefert 1. {wer}.“
STELLE = ('datei: src/liste.py\n<<<<<<< SEARCH\n    """Liefert 1. {wer}."""\n=======\n    """Liefert 1: {wer}."""\n'
          '>>>>>>> REPLACE\n')
TESTS = '''"""Tests der Stufe 1."""
import liste


def test_zeile():
    # mit Punkt
    assert liste.zeile(1, "Anna") == "1. Anna"


def test_zweite_zeile():
    assert liste.zeile(2, "Ben") == "2. Ben"


def test_leer():
    assert liste.leer() == "Noch nichts da."
'''
NEU = TESTS.replace("1. Anna", "1: Anna").replace("2. Ben", "2: Ben").replace("mit Punkt", "mit Doppelpunkt")


def _bloecke(neu, alt=TESTS, pfad=DATEI):
    """Die Änderung von alt nach neu, wie das Modell sie schreibt: je geänderte Stelle ein Block."""
    a, b, raus = alt.split("\n"), neu.split("\n"), []
    for art, i, j, k, m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if art != "equal":
            raus.append("\n".join([f"datei: {pfad}", "<<<<<<< SEARCH", *a[max(0, i - 1):j], "=======",
                                   *b[max(0, k - 1):m], ">>>>>>> REPLACE"]))
    return "\n".join(raus) + "\n"


ANTWORT = "Der Mensch wollte es so.\n\n" + _bloecke(NEU)


@pytest.fixture
def projekt(git_repo, monkeypatch):
    """Eine Liste, die jemand von Hand auf einen Doppelpunkt umstellte."""
    for name, text in (("src/liste.py", LISTE), (DATEI, TESTS),
                       ("tests/conftest.py", "import sys\nfrom pathlib import Path\n\nsys.path.insert(0, str(Path("
                                             "__file__).resolve().parents[1] / \"src\"))\n"),
                       ("plans/beutebuch.md", "# Beutebuch\n\n## Funde\n"), (".gitignore", "notizen/\n")):
        _schreibe(git_repo, name, text)
    _commit(git_repo, "feat: Liste\n\nWerkbank-Plan: plans/team-kaskade-1-start.md, Stufe 1")
    _schreibe(git_repo, "src/liste.py", HEUTE)
    _commit(git_repo, "Doppelpunkt statt Punkt")
    monkeypatch.chdir(git_repo)
    return git_repo


@pytest.fixture
def modell(monkeypatch):
    """Ein Modell, das der Reihe nach diese Antworten gibt; gefragt trägt, was es zu lesen bekam."""
    antworten, gefragt = [], []

    class Sitzung:
        def __enter__(self):
            return SimpleNamespace(modell=lambda _: None)

        def __exit__(self, *_):
            return False

    def auftrag(url, modell_, text, **_):
        gefragt.append(text)
        return SimpleNamespace(text=antworten.pop(0) if len(antworten) > 1 else antworten[0], modell="m",
                               prompt_token=1, ausgabe_token=1, denk_token=0, einlesen_s=0, erzeugen_s=0)
    monkeypatch.setattr(planer.openrouter, "sitzung", lambda *a, **k: Sitzung())
    monkeypatch.setattr(planer.openrouter, "auftrag", auftrag)
    monkeypatch.setattr(planer.bauauftrag, "max_tokens", lambda *a, **k: 1000)
    return SimpleNamespace(antworten=antworten, gefragt=gefragt)


def _suite(repo):
    return subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], cwd=repo,
                          capture_output=True, text=True, encoding="utf-8", timeout=120, check=False).returncode


# --- (1) die Zeile und wer zuletzt am Programm war ------------------------------------------------------------------

def test_die_zeile_sagt_welcher_weg():
    heute, frueher = frankfix.eintraege(f"# Frank-Fix\n\n- Test anpassen: `{DATEI}`\nRot: {DATEI}, src/liste.py\n")
    assert (heute["art"], heute["rot"], heute["heute"]) == ("rot", DATEI, True)
    assert (frueher["art"], frueher["code"], frueher["heute"]) == ("rot", ["src/liste.py"], False)


def test_was_nicht_stimmt_sagt_schon_stand(projekt):
    _frankfix(projekt, "# Frank-Fix\n\nTest anpassen: tests/test_gibt_es_nicht.py\n")
    assert "Test anpassen: tests/test_gibt_es_nicht.py gibt es nicht" in frankfix.vorpruefung(projekt)
    _frankfix(projekt, f"# Frank-Fix\n\nTest anpassen: {DATEI}\n")
    assert frankfix.vorpruefung(projekt) == ""


def test_von_hand_geaendert_heisst_das_programm_bleibt(projekt):
    commit = _git(projekt, "log", "-1", "--format=%h").strip()
    assert frankfix.von_hand(projekt, [DATEI]) == (commit, "Doppelpunkt statt Punkt")
    frage = frankfix.rot_frage(projekt, [DATEI])
    assert frage.index(f"Test anpassen: {DATEI}") < frage.index("; B — ") < frage.index(f"„Rot: {DATEI}“")
    assert f"git show {commit}" in frage and "Doppelpunkt statt Punkt" in frage and "das entscheidet nur er" in frage


@pytest.mark.parametrize("datei, nachricht", [
    ("src/liste.py", "fix: Liste\n\nWerkbank-Plan: plans/frank/hm-1.md, Stufe 1"),
    ("src/liste.py", "refactor: Ordner nach Aufgabe (Kit-BL-587)"),
    (DATEI, "Test von Hand")])
def test_war_es_das_kit_oder_der_test_empfiehlt_es_frank(projekt, datei, nachricht):
    _schreibe(projekt, datei, (projekt / datei).read_text(encoding="utf-8") + "# noch etwas\n")
    _commit(projekt, nachricht)
    assert frankfix.von_hand(projekt, [DATEI]) is None
    frage = frankfix.rot_frage(projekt, [DATEI])
    assert frage.index(f"„Rot: {DATEI}“") < frage.index("; B — ") < frage.index(f"„Test anpassen: {DATEI}“")


# --- (2) welche Fassung gilt ----------------------------------------------------------------------------------------

def test_nur_die_roten_faelle_sind_anders(projekt):
    neu = _lesen(projekt, ANTWORT)  # die Zeilenenden bleiben, wie sie im Projekt sind
    assert {p: roh.replace(b"\r\n", b"\n") for p, roh in neu.items()} == {DATEI: NEU.encode("utf-8")}


def _lesen(projekt, antwort, **mehr):
    return testheute.lesen(antwort, projekt, DATEI, TESTS, ["src/liste.py"], **mehr)


@pytest.mark.parametrize("neu, grund", [
    (NEU.replace("def test_leer", "def test_leere_liste"), "jeder Fall bleibt mit seinem Namen"),
    (NEU.replace('    assert liste.zeile(2, "Ben") == "2: Ben"\n', "    liste.zeile(2, 'Ben')\n"), "weniger assert"),
    (NEU.replace('"Noch nichts da."\n', '"Noch nichts da." != ""\n'), "ändere nur die Fälle"),
    (NEU.replace('assert liste.zeile(2, "Ben") == "2: Ben"', "import pytest\n    with pytest.raises(TypeError):\n"
                 "        liste.zeile()\n    assert liste.zeile(2, 'Ben')"), "kein neues pytest.raises"),
    (NEU.replace("2: Ben", "2 - Ben"), "noch rot: 1 rot")])
def test_was_nicht_gilt_geht_mit_dem_grund_zurueck(projekt, neu, grund):
    with pytest.raises(planer.NichtInForm, match=grund):
        _lesen(projekt, _bloecke(neu))


def test_ein_block_oder_eine_zeile_kaputt(projekt):
    with pytest.raises(planer.NichtInForm, match="kein Änderungsblock"):
        _lesen(projekt, "Es passt schon.")
    with pytest.raises(planer.NichtInForm, match=f"kein Block ändert {DATEI}"):
        _lesen(projekt, STELLE)
    assert _lesen(projekt, "KAPUTT: Der Name fehlt.") == {"kaputt": "Der Name fehlt."}


# --- (3) der Lauf ---------------------------------------------------------------------------------------------------

def test_der_test_passt_sich_an_und_das_programm_bleibt(projekt, modell, capsys):
    modell.antworten.append(ANTWORT + STELLE)
    _frankfix(projekt, f"# Frank-Fix\n\nTest anpassen: {DATEI}\n")
    assert frankfix.main([], projekt) == 0, capsys.readouterr().err
    aus = capsys.readouterr().out
    assert "ist angepasst (2 Fälle) und wieder grün" in aus and "Geändert ist der Test, nicht das, was das" in aus
    assert "In src/liste.py sagt der Kommentar jetzt dasselbe" in aus, aus
    assert (projekt / DATEI).read_text(encoding="utf-8") == NEU and _suite(projekt) == 0
    assert (projekt / "src/liste.py").read_text(encoding="utf-8") == HEUTE.replace("Liefert 1. ", "Liefert 1: ")
    assert not (projekt / frankfix.pfad()).exists() and _git(projekt, "status", "--short") == ""
    betreffe = _git(projekt, "log", "-2", "--format=%s").splitlines()
    assert betreffe == [f"docs(frank): Frank-Fix: {DATEI} ist wieder grün, keiner bleibt",
                        f"test: {DATEI} prüft, was das Programm heute tut"], betreffe
    frage, = modell.gefragt
    assert "=== src/liste.py ===" in frage and "Liefert 1. {wer}." in frage
    assert "Doppelpunkt statt Punkt" in frage and '+    return f"{nr}: {wer}"' in frage, "die Änderung des Menschen"
    assert "test_zeile, test_zweite_zeile" in frage and "=== DER TEST " + DATEI in frage


def test_ein_zweiter_versuch_mit_dem_grund(projekt, modell, capsys):
    modell.antworten += [_bloecke(NEU.replace("2: Ben", "2 - Ben")), ANTWORT]
    _frankfix(projekt, f"# Frank-Fix\n\nTest anpassen: {DATEI}\n")
    assert frankfix.main([], projekt) == 0, capsys.readouterr().err
    assert len(modell.gefragt) == 2 and "noch rot" in modell.gefragt[1]
    assert (projekt / "src/liste.py").read_text(encoding="utf-8") == HEUTE


def test_am_programm_aendern_sich_nur_docstrings_und_kommentare(projekt, modell, capsys):
    """Beim ersten Mal geht es mit dem Grund zurück, danach zählt der Test, und das Programm bleibt."""
    mehr = STELLE.replace('"""Liefert 1. {wer}."""', 'return f"{nr}: {wer}"').replace(
        '"""Liefert 1: {wer}."""', 'return f"{nr}: {wer}" + ""')
    with pytest.raises(planer.NichtInForm, match="in src/liste.py ändert sich mehr als Docstrings und Kommentare"):
        _lesen(projekt, ANTWORT + mehr)
    assert list(_lesen(projekt, ANTWORT + mehr, streng=False)) == [DATEI]
    assert list(_lesen(projekt, ANTWORT + STELLE)) == [DATEI, "src/liste.py"]
    with pytest.raises(planer.NichtInForm, match="Pfad nicht erlaubt"):
        _lesen(projekt, ANTWORT + STELLE.replace("src/liste.py", "src/andere.py"))
    modell.antworten.append(ANTWORT + mehr)
    _frankfix(projekt, f"# Frank-Fix\n\nTest anpassen: {DATEI}\n")
    assert frankfix.main([], projekt) == 0 and "Kommentar" not in capsys.readouterr().out
    assert len(modell.gefragt) == 2 and _suite(projekt) == 0
    assert (projekt / "src/liste.py").read_text(encoding="utf-8") == HEUTE


@pytest.mark.parametrize("pfad, alt, neu, gleich", [
    ("a.js", 'const a = "x // y"; // alt\n', 'const a = "x // y"; /* neu */\n', True),
    ("a.js", 'const a = "x // y"; // alt\n', 'const a = "x // z"; // alt\n', False),
    ("a.php", "<?php // alt\necho 'a';\n", "<?php // neu\necho 'a';\n", True),
    ("a.dart", "/// Liefert 1. Anna\nint a = 1;\n", "/// Liefert 1: Anna\nint a = 1;\n", True),
    ("a.sh", "# alt\necho \"# 1\"\n", "# neu\necho \"# 1\"\n", True),
    ("a.sh", "# alt\necho \"# 1\"\n", "# alt\necho \"# 2\"\n", False),
    ("a.html", "<p>1</p><!-- alt -->", "<p>1</p><!-- neu -->", True),
    ("a.py", 'def a():\n    """alt"""\n    return 1  # alt\n', 'def a():\n    """neu"""\n    return 1  # neu\n', True),
    ("a.py", 'def a():\n    return "alt"\n', 'def a():\n    return "neu"\n', False)])
def test_was_ein_kommentar_ist(pfad, alt, neu, gleich):
    assert (testheute.ohne_kommentare(pfad, alt) == testheute.ohne_kommentare(pfad, neu)) is gleich


@pytest.mark.parametrize("antwort, satz", [
    ("Das geht nicht.", "nach 3 Versuchen"),
    ("KAPUTT: Die Nummer fehlt.", "hält das Programm dort für kaputt, nicht für geändert: „Die Nummer fehlt.“")])
def test_gelingt_es_nicht_bleibt_alles_und_der_mensch_wird_gefragt(projekt, modell, capsys, antwort, satz):
    modell.antworten.append(antwort)
    _frankfix(projekt, f"# Frank-Fix\n\nTest anpassen: {DATEI}\n")
    assert frankfix.main([], projekt) == frankfix.EXIT_NICHT
    aus = capsys.readouterr().out
    assert satz in aus and "A (empfohlen)" in aus and f"Rot: {DATEI}" in aus, aus
    assert (projekt / DATEI).read_text(encoding="utf-8") == TESTS and _git(projekt, "status", "--short") == ""
    assert not (projekt / frankfix.pfad()).exists(), "sonst liefe er noch einmal, ohne dass jemand gefragt wurde"


def test_ohne_modell_bleibt_der_frank_fix_liegen(projekt, monkeypatch):
    def weg(*_, **__):
        raise planer.lmrest.ServerNichtErreichbar("LM Studio antwortet nicht")
    monkeypatch.setattr(planer.openrouter, "sitzung", weg)
    _frankfix(projekt, f"# Frank-Fix\n\nTest anpassen: {DATEI}\n")
    assert frankfix.main([], projekt) == frankfix.EXIT_LM
    assert (projekt / frankfix.pfad()).is_file() and _git(projekt, "status", "--short") == ""


def test_schon_gruen_ist_nichts_anzupassen(projekt, modell, capsys):
    _schreibe(projekt, DATEI, NEU)
    _commit(projekt, "selbst angepasst")
    _frankfix(projekt, f"# Frank-Fix\n\nTest anpassen: {DATEI}\n")
    assert frankfix.main([], projekt) == 0 and modell.gefragt == []
    assert "nichts anzupassen" in capsys.readouterr().out


# --- (4) stand und der Hinweis --------------------------------------------------------------------------------------

def _halt(projekt, art="plan"):
    grund = planer.bestand_vorher(projekt, planer.PY)()
    assert grund.startswith(planer.SCHON_ROT), grund
    if art == "bau":
        grund = f"Bestand rot (Code 1):\n2 rot: {DATEI}::test_zeile, {DATEI}::test_zweite_zeile; woran: x"
    return {"zeit": datetime.now().astimezone().isoformat(timespec="seconds"), "art": art, "quelle": "plans/x.md",
            "ergebnis": "fehler", "exit": 7, "grund": grund}


@pytest.mark.parametrize("art", ["plan", "bau"])
def test_nach_dem_halt_nennt_stand_die_tests_bis_sie_gruen_sind(projekt, art):
    halt = _halt(projekt, art)
    assert stand.schon_rot(projekt, halt) == [DATEI]
    _frankfix(projekt, f"# Frank-Fix\n\nTest anpassen: {DATEI}\n")
    assert stand.schon_rot(projekt, halt) == [], "der Frank-Fix liegt, er ist jetzt der nächste Schritt"
    assert "ein Test wird angepasst" in stand.frankfix_satz(projekt) and "Das Programm bleibt" in stand.frankfix_satz(
        projekt)
    (projekt / frankfix.pfad()).unlink()
    _schreibe(projekt, DATEI, NEU)
    assert stand.schon_rot(projekt, halt) == [], "wieder grün"


def test_ein_anderer_halt_ist_kein_roter_test(projekt):
    assert stand.schon_rot(projekt, None) == []
    assert stand.schon_rot(projekt, {**_halt(projekt), "grund": "Schnitt nach 3 Versuchen nicht in Form"}) == []
    assert stand.schon_rot(projekt, {**_halt(projekt), "art": "harry"}) == []


def test_stand_nennt_die_frage_und_keinen_befehl(projekt, monkeypatch, capsys):
    auftrag = "plans/team-kaskade-2-laenger/auftrag.md"
    _schreibe(projekt, auftrag, "**Plan:** Kaskade 2 — Länger\n**Typ:** Feature\n**Auftrag:** Zeigt, was fehlt.\n"
                                "**Vorbild:** keines\n\n---\n\n## Lage\nNeu.\n\n## Entscheide\nKeine.\n\n"
                                "## Schnittstelle\nEin neuer Befehl.\n")
    _commit(projekt, "docs(plan): Auftrag Kaskade 2")
    notizen = projekt / "notizen"
    notizen.mkdir(exist_ok=True)
    (notizen / "protokoll.jsonl").write_text(json.dumps(_halt(projekt)) + "\n", encoding="utf-8")
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(notizen))
    monkeypatch.setenv(stand.OHNE_BEWEIS, "1")
    stand.stand(projekt)
    aus = capsys.readouterr().out
    schritt = next(z for z in aus.splitlines() if z.startswith("Nächster Schritt laut Briefing: "))
    assert stand.ROTE_TESTS in schritt and f"Test anpassen: {DATEI}" in schritt, aus
    assert "Befehl für den Menschen" not in aus and "architekt plan" not in schritt
    _schreibe(projekt, DATEI, NEU)
    _commit(projekt, "angepasst")
    stand.stand(projekt)
    aus = capsys.readouterr().out
    assert stand.ROTE_TESTS not in aus and "architekt plan" in aus, aus


def test_der_hinweis_nach_dem_lauf_laesst_den_menschen_entscheiden():
    auftrag = {"art": "plan", "freigabe": "A", "kaskade": 2, "halte": 1}
    lage = {"schritt": f"{stand.ROTE_TESTS}: Lies den Test.", "zeile": ""}
    text = consultant.Fahrer.hinweis(auftrag, "architekt plan", 46, 20.0, False, [], lage)
    assert "den nur der Mensch löst" in text and "ohne neue Frage" not in text, text
    assert "ohne neue Frage" in consultant.Fahrer.hinweis(auftrag, "architekt plan", 46, 20.0, False, [],
                                                          {"schritt": "Schritt 2", "zeile": "x"})


def test_das_kit_faehrt_die_tests_in_einer_kopie(projekt, monkeypatch):
    """stand ändert nichts am Projekt, auch wenn es die roten Tests noch einmal fährt."""
    vorher = {p: p.stat().st_mtime_ns for p in projekt.rglob("*") if ".git" not in p.parts}
    assert stand.schon_rot(projekt, _halt(projekt)) and bausteine.unsauber(projekt) == []
    assert {p: p.stat().st_mtime_ns for p in projekt.rglob("*") if ".git" not in p.parts} == vorher
