"""Skizze H, Welle S63 (Kit-BL-549 bis Kit-BL-551): Was Kaskade 3 in `Feld L` zeigte.

DER ANLASS (2026-12-20)
    Der Owner nach Kaskade 3, mit einem Bild der Vorschau: „Bitte um Analyse, aus meiner Sicht lief es ziemlich gut,
    Deutsche Schulnote 2- , das Diagramm könnte besser formatiert sein und am Ende unten reißt der Text unerwartet ab
    mit ...“

WAS HIER GEPRUEFT WIRD
    (1) BL-549: Die Kaskaden stehen in einer Linie, je Kasten fett der Titel, die ganze Zusage und kursiv die
        geänderten Dateien; Mermaid bricht erst bei diagramm.BREITE Pixeln um. Nichts ist gekürzt, auch nicht der Zweck
        und nicht die Liste „Neu seit dem letzten Diagramm“; # & " < > stehen als Code von Mermaid da.
    (2) BL-550: Ein Test, den ein Modell schreibt, lädt das Programm auch ohne pythonpath im Projekt: Die Werkbank setzt
        dann den Pfad oben in den Test, so wie die Tests im Feld es selbst tun. Mit pythonpath oder einer conftest, die
        sys.path setzt, bleibt der Test, wie er ist. Im Feld lud Harrys Reproducer liga nicht.
    (3) BL-551: Eine Vermutung, deren Test nie bis zu einer Prüfung lief, ist ungeprüft, nicht widerlegt: fakten lässt
        den Berater ihre Reproschritte ausprobieren und empfiehlt nicht mehr, sie nicht weiter zu verfolgen. Alle drei
        Vermutungen der Kaskaden 1 bis 3 waren so ungeprüft und echte Fehler.
"""
import inspect
import os
import re
from pathlib import Path

import pytest

import abnahmetest
import bausteine
import diagramm
import fakten
import test_bl438_bl439_s22_abschluss as s22
from attrappe_server import Attrappe
from modellwahl import MODELL_TURBO
from test_bl28_schreiben import _strom
from test_bl487_s43_handabnahme import AGENTS, _auftrag, _kaskade
from test_bl536_s58_das_diagramm import _commit, _schreibe

LANG = ('Die Liga-Datenbank liegt standardmäßig in einem eigenen Datenordner: `start` legt die Datenbank unter '
        '`data/liga.db` im Projektordner an und meldet „Liga bereit.", `stand` liest denselben Ort; die Option '
        '`--datenbank=<Pfad>` übersteuert beide weiterhin. Punkt #3 & mehr.')
LANG_IM_KASTEN = ("Die Liga-Datenbank liegt standardmäßig in einem eigenen Datenordner: start legt die Datenbank unter "
                  "data/liga.db im Projektordner an und meldet „Liga bereit.#quot;, stand liest denselben Ort; die "
                  "Option --datenbank=#lt;Pfad#gt; übersteuert beide weiterhin. Punkt #35;3 #38; mehr.")
ERLAUBT = re.compile(r"</?b>|<br/>|</?i>")


def _drei_kaskaden(repo):
    """Drei Kaskaden wie im Feld; die dritte sagt LANG zu."""
    _kaskade(repo, 1)
    _kaskade(repo, 2, name="mehr")
    _kaskade(repo, 3, name="daten")
    _schreibe(repo, "plans/team-kaskade-3-daten/auftrag.md", _auftrag(3, titel="database in data", zusage=LANG))
    _commit(repo, "docs(plan): Auftrag von Kaskade 3 genauer")


def _bloecke(text):
    return re.findall(r"```mermaid\n(.*?)\n```", text, re.S)


# --- (1) BL-549: das Diagramm ---------------------------------------------------------------------------------------

def test_die_kaskaden_stehen_ganz_in_einer_linie(git_repo):
    _drei_kaskaden(git_repo)
    knoten, kanten = diagramm.kaskaden(git_repo)
    assert knoten["k3"][0] == ("<b>Kaskade 3 — database in data</b><br/>" + LANG_IM_KASTEN
                               + "<br/><i>geändert: src/werkzeug.sh</i>")
    assert kanten == [("z", "k1", "-.->"), ("k1", "k2", "-.->"), ("k2", "k3", "-.->")], "keine Kante zu einer Datei"
    assert not any(k.startswith("d__") for k in knoten), "kein Knoten je Datei: das gab die Treppe"


def test_der_block_der_kaskaden_ist_breit_und_sicher(git_repo):
    _drei_kaskaden(git_repo)
    diagramm.schreiben(git_repo, 3)
    text = (git_repo / diagramm.pfad()).read_text(encoding="utf-8")
    kaskaden_teil = text.split("## Kaskaden", 1)[1]
    block = _bloecke(kaskaden_teil)[0]
    assert block.startswith("---\nconfig:\n  flowchart:\n    wrappingWidth: 440\n---\nflowchart TB\n"), block[:120]
    assert diagramm.KOPF_BREIT in block and diagramm.BREITE == 440
    assert "…" not in kaskaden_teil, "nichts gekürzt"
    beschriftungen = re.findall(r'^    \w+\["(.*)"\]$', block, re.M)
    assert len(beschriftungen) == 4, block
    for b in beschriftungen:
        rest = ERLAUBT.sub("", b)
        assert not re.search(r'[<>"`]', rest), b
        assert "#" not in re.sub(r"#(?:\d+|quot|lt|gt);", "", rest), b


def test_der_zweck_steht_ganz_da(git_repo):
    zweck = ("Ein Python-Programm mit einer sqlite-Datenbank und dem Terminal als Oberfläche, soll eine einzige "
             "Liga simulieren mit echten Daten als Grundlage, welche über eine REST API bezogen und abgeglichen "
             "werden sollen, Tag für Tag.")
    assert len(zweck) > 200, "handabnahme.agents kürzt auf 200 Zeichen"
    _schreibe(git_repo, "AGENTS.md", AGENTS.replace("Ein Werkzeug im Terminal", zweck))
    _commit(git_repo, "start")
    _kaskade(git_repo, 1)
    knoten, _ = diagramm.kaskaden(git_repo)
    assert knoten["z"][0] == f"<b>Zweck</b><br/>{zweck}"


def test_neu_nennt_jede_zusage_ganz(git_repo):
    _kaskade(git_repo, 1)
    _kaskade(git_repo, 2, name="mehr")
    diagramm.schreiben(git_repo, 2)
    _commit(git_repo, "docs(plan): Diagramm nach Kaskade 2")
    _kaskade(git_repo, 3, name="daten")
    _schreibe(git_repo, "plans/team-kaskade-3-daten/auftrag.md", _auftrag(3, titel="database in data", zusage=LANG))
    _commit(git_repo, "docs(plan): Auftrag von Kaskade 3 genauer")
    ergebnis = diagramm.schreiben(git_repo, 3)
    satz = f"Kaskade 3 — database in data: {LANG}"
    assert ergebnis["neu"] == [satz], ergebnis
    text = (git_repo / diagramm.pfad()).read_text(encoding="utf-8")
    assert text.endswith(f"## Neu seit dem letzten Diagramm\n\n- {satz}\n"), text[-400:]
    assert LANG in diagramm.zusammenfassung(ergebnis)
    kaskaden_teil = text.split("## Kaskaden", 1)[1]
    assert "    class k3 neu" in kaskaden_teil and "    linkStyle 2 stroke:#2e7d32,stroke-width:3px" in kaskaden_teil
    assert "class k1" not in kaskaden_teil and "class z" not in kaskaden_teil
    assert diagramm.schreiben(git_repo, 3) == ergebnis, "der Kopf des Blocks zählt nicht als Knoten"
    assert (git_repo / diagramm.pfad()).read_text(encoding="utf-8") == text


def test_sicher_kuerzt_nicht_und_setzt_die_codes():
    assert diagramm.sicher('a "b" <c> & #1 `d`\n  e' + "x" * 300) == ("a #quot;b#quot; #lt;c#gt; #38; #35;1 d e"
                                                                       + "x" * 300)


# --- (2) BL-550: der Test lädt das Programm --------------------------------------------------------------------------

LIGA_PY = '"""liga: die Liga."""\n\n\ndef punkte():\n    """Die Punkte."""\n    return 3\n'
HARRY = "import pytest\n\nimport liga\n\n\ndef test_punkte():\n    assert liga.punkte() == 3\n"
KOPF = ('import sys\nfrom pathlib import Path\n\nsys.path.insert(0, str(Path(__file__).resolve().parents[{}] / "src"))'
        "\n\n")


@pytest.fixture
def liga_projekt(git_repo):
    _schreibe(git_repo, "src/liga.py", LIGA_PY)
    _commit(git_repo, "liga")
    return git_repo


def test_ohne_pythonpath_setzt_der_test_den_pfad_selbst(liga_projekt):
    """Der Fall aus dem Feld: Harrys Test lud liga nicht (ModuleNotFoundError beim Sammeln); mit dem Kopf läuft er."""
    ziel = "tests/test_hm2_liga.py"
    neu = abnahmetest.mit_suchpfad(HARRY, liga_projekt, ziel)
    assert neu == "import pytest\n\n" + KOPF.format(1) + "import liga\n\n\ndef test_punkte():\n    assert liga.punkte() == 3\n"
    _schreibe(liga_projekt, ziel, HARRY)
    vorher = bausteine.abnahme(liga_projekt, [ziel])
    assert vorher["code"] != 0 and "No module named 'liga'" in vorher["ausgabe"], vorher
    _schreibe(liga_projekt, ziel, neu)
    nachher = bausteine.abnahme(liga_projekt, [ziel])
    assert nachher["code"] == 0 and nachher["bestanden"] == 1, nachher


@pytest.mark.parametrize("datei, inhalt", [
    ("pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'),
    ("pyproject.toml", '[tool.pytest.ini_options]\npythonpath = [\n    "src",\n]\n'),
    ("pytest.ini", "[pytest]\npythonpath = src\n"),
    ("setup.cfg", "[tool:pytest]\npythonpath = lib src\n"),
    ("tests/conftest.py", "import sys\n\nsys.path.insert(0, 'src')\n"),
    ("conftest.py", "import sys\n\nsys.path.append('src')\n"),
])
def test_setzt_das_projekt_den_pfad_bleibt_der_test(liga_projekt, datei, inhalt):
    _schreibe(liga_projekt, datei, inhalt)
    assert abnahmetest.pfad_gesetzt(liga_projekt)
    assert abnahmetest.mit_suchpfad(HARRY, liga_projekt, "tests/test_hm2_liga.py") == HARRY


@pytest.mark.parametrize("inhalt", ['[tool.pytest.ini_options]\npythonpath = ["."]\n',
                                    '[tool.pytest.ini_options]\npythonpath = ["srcneu"]\n', "[project]\nname = 'x'\n"])
def test_ein_pythonpath_ohne_den_ordner_zaehlt_nicht(liga_projekt, inhalt):
    _schreibe(liga_projekt, "pyproject.toml", inhalt)
    assert not abnahmetest.pfad_gesetzt(liga_projekt)
    assert "sys.path.insert(0" in abnahmetest.mit_suchpfad(HARRY, liga_projekt, "tests/test_hm2_liga.py")


@pytest.mark.parametrize("text", [
    "import sys\nfrom pathlib import Path\n\nsys.path.insert(0, str(Path(__file__).parents[1] / 'src'))\n\nimport liga\n",
    "import json\n\nimport pytest\n\n\ndef test_x():\n    assert json.loads('1') == 1\n",
    "import liga\n\ndef test_x(:\n",
])
def test_eigener_pfad_kein_import_des_programms_oder_kein_python_bleibt(liga_projekt, text):
    assert abnahmetest.mit_suchpfad(text, liga_projekt, "tests/test_x.py") == text


def test_die_tiefe_folgt_der_testdatei(liga_projekt):
    assert KOPF.format(2) in abnahmetest.mit_suchpfad(HARRY, liga_projekt, "tests/einheit/test_x.py")
    assert KOPF.format(1) in abnahmetest.mit_suchpfad(HARRY, liga_projekt, None), "ohne ziel: Tiefe des Testordners"


def test_ein_import_nur_in_einer_funktion(liga_projekt):
    text = ('"""Doc."""\nfrom __future__ import annotations\n\nimport pytest\n\n\ndef test_x():\n'
            "    import liga\n    assert liga.punkte() == 3\n")
    neu = abnahmetest.mit_suchpfad(text, liga_projekt, "tests/test_x.py")
    assert neu == ('"""Doc."""\nfrom __future__ import annotations\n\n' + KOPF.format(1)
                   + "import pytest\n\n\ndef test_x():\n    import liga\n    assert liga.punkte() == 3\n")
    _schreibe(liga_projekt, "tests/test_x.py", neu)
    assert bausteine.abnahme(liga_projekt, ["tests/test_x.py"])["code"] == 0


def test_der_testschreiber_setzt_den_pfad(liga_projekt):
    """Durch test_schreiben: Das Modell schreibt from src import liga (S61 macht import liga daraus), die Werkbank
    setzt den Pfad nach dem Namen der Testdatei aus der Anfrage."""
    anfrage = "Schreib den Abnahmetest.\n\n=== TESTDATEI ===\ntests/einheit/test_liga.py\n"
    with Attrappe("drehbuch", drehbuch=[_strom("from src import liga\n\n\ndef test_p():\n    assert liga.punkte() == 3\n")]) as a:
        erg = abnahmetest.test_schreiben(a.url, MODELL_TURBO, anfrage, wurzel=liga_projekt)
    assert erg["fehler"] == [] and erg["text"] == (KOPF.format(2) + "import liga\n\n\ndef test_p():\n"
                                                   "    assert liga.punkte() == 3\n"), erg
    assert "mit_suchpfad(test, wurzel, _testdatei(anfrage), neu)" in inspect.getsource(abnahmetest.test_schreiben)


def test_die_karte_sagt_es():
    karte = (Path(abnahmetest.__file__).resolve().parent / "wissen" / "python" / "tests.md").read_text(encoding="utf-8")
    assert ('Fehlt der Eintrag, setzt ihn jeder\n  Test oben selbst: `sys.path.insert(0, str(Path(__file__).resolve()'
            '.parents[1] / "src"))` vor `import status`.') in karte


# --- (3) BL-551: ungeprüft ist nicht widerlegt ----------------------------------------------------------------------

NICHT_GESAMMELT = ("Grund: kein roter Test (Code 6): HM-2: kein Test geschrieben (Code 6): Der Test sammelt nicht oder "
                   "scheitert im Setup: Er muss laufen und an einer Prüfung scheitern.\n\n"
                   "_____ ERROR collecting tests/test_hm2_liga.py _____\nE   ModuleNotFoundError: No module named "
                   "'liga'\n1 error in 0.03s\n")
GRUEN = ("Grund: kein roter Test (Code 6): HM-3: kein Test geschrieben (Code 6): Der Test schlägt ohne Fix nicht "
         "fehl (Code 0): Er zeigt den Fehler aus dem Fund nicht.\n")


@pytest.mark.parametrize("grund, ungeprueft", [
    (NICHT_GESAMMELT, True),
    ("Grund: kein roter Test (Code 6): HM-1: kein Test geschrieben (Code 6): Unbekanntes Modul: src\n", True),
    ('Grund: kein roter Test (Code 6): HM-2: kein Test geschrieben (Code 6): fehlt: "liefert 0" Der assert prüft '
     "nur isinstance\n", True),
    ("Grund: Antwort nicht in Form: keine Zeile Erwartung\n", True),
    (GRUEN, False),
    ("Grund: kein roter Test (Code 6): HM-4: der Test schlägt ohne Fix nicht fehl oder sammelt nicht, Fund nicht "
     "nachgestellt; Test: plans/x.py\n.\n1 passed in 0.01s\n", False),
    ("Grund: kein roter Test (Code 6): HM-4: der Test schlägt ohne Fix nicht fehl oder sammelt nicht, Fund nicht "
     "nachgestellt; Test: plans/x.py\nERROR at setup of test_b\n1 passed, 1 error in 0.02s\n", True),
])
def test_ungeprueft_heisst_der_test_lief_nie(grund, ungeprueft):
    notiz = f"# Vermutung Harry lokal: Punkt 1\n\n{grund}\n## Punkt\n\n1 passed, sagt der Punkt\n"
    assert fakten.ungeprueft(notiz) is ungeprueft


def _vermutung(repo, capsys, grund, antwort):
    s22._projekt(repo)
    stamm = Path(s22.PLAN).stem
    notiz = Path(os.environ["WERKBANK_NOTIZEN"]) / "harry" / f"{stamm}-punkt-1.md"  # conftest: eigene Notizen
    notiz.parent.mkdir(parents=True, exist_ok=True)
    notiz.write_text(f"# Vermutung Harry lokal: Punkt 1\n\n{grund}\n## Punkt\n\nx\n\n## Antwort\n\n"
                     "### HM-9 — Falsche Vorgabe im Hilfe-Text\n- **Status**: an Frank übergeben\n"
                     "- **Reproschritte**: 1. `python3 src/liga.py stand --help`\n", encoding="utf-8")
    aus = s22._fakten(repo, capsys, antwort)
    return aus, f"- harry/{stamm}-punkt-1.md: "


def test_antwort_5_laesst_die_ungepruefte_vermutung_ausprobieren(git_repo, capsys):
    aus, vorn = _vermutung(git_repo, capsys, NICHT_GESAMMELT, "5")
    zeile = next(z for z in aus.split("\n") if z.startswith(vorn))
    assert zeile.endswith("nicht im Beutebuch; Reproschritte: 1. `python3 src/liga.py stand --help`. "
                          + fakten.UNGEPRUEFT_FRAGE), zeile
    assert "als A empfohlen: Frank behebt sie gleich, ohne Kaskade (Frank-Fix" in fakten.UNGEPRUEFT_FRAGE  # seit S64
    assert fakten.VERMUTUNG_FRAGE not in zeile


def test_antwort_3_nennt_sie_ungeprueft(git_repo, capsys):
    aus, vorn = _vermutung(git_repo, capsys, NICHT_GESAMMELT, "3")
    zeilen = aus.split("\n")
    i = next(i for i, z in enumerate(zeilen) if z.startswith(vorn))
    assert zeilen[i + 1] == ("  ungeprüft: Ihr Test lief nie bis zu einer Prüfung, sie ist also nicht widerlegt; was "
                             "zu tun ist, sagt Antwort 5 (Kit-BL-551)"), zeilen[i:i + 3]


def test_ein_gruener_test_bleibt_bei_nicht_weiter_verfolgen(git_repo, capsys):
    aus, vorn = _vermutung(git_repo, capsys, GRUEN, "5")
    zeile = next(z for z in aus.split("\n") if z.startswith(vorn))
    assert zeile.endswith(f"nicht im Beutebuch. {fakten.VERMUTUNG_FRAGE}"), zeile
    assert "ungeprüft:" not in s22._fakten(git_repo, capsys, "3")


# --- die Anleitung --------------------------------------------------------------------------------------------------

def test_die_anleitung_sagt_es_mit_beispielen():
    """Der Owner: „Sowas muss im howto ausreichend verständlich und ausführlich mit Beispielen hinterlegt sein!“"""
    howto = Path(__file__).resolve().parents[3] / "doku" / "howto-lokal-mit-cline.md"
    if not howto.is_file():
        pytest.skip("Die Anleitung liegt nur im Kit.")
    text = " ".join(howto.read_text(encoding="utf-8").replace("\n> ", "\n").split())  # ohne die Zeichen des Zitats
    for satz in ("Du öffnest es mit `codium plans/diagramm.md` und drückst Strg+K V.",
                 ("Darunter stehen die Kaskaden in einer Linie, von oben nach unten: je Kasten fett der Titel, "
                  "darunter ganz, was sie zusagte, und kursiv die Dateien, die sie geändert hat."),
                 "Kaskade 2 — ohne-lm-studio Das Programm läuft auch, wenn LM Studio ganz aus ist",
                 "Lief ihr Test gar nicht erst, ist die Vermutung ungeprüft, nicht widerlegt.",
                 ("Ausprobiert: `python3 src/liga.py stand --help` zeigt „Vorgabe: liga.db im Projektordner“, gilt "
                  "aber `data/liga.db`."),
                 # seit Welle S64 (Kit-BL-552) der Frank-Fix statt der nächsten Kaskade
                 "**A** — Frank behebt es gleich, ohne Kaskade (Empfehlung); **B** — nicht weiter verfolgen."):
        assert satz in text, satz
