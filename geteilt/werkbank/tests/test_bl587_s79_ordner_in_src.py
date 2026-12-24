"""Skizze H, Welle S79 (Kit-BL-587): Ordner in src/ nach Aufgabe, für ein Projekt in JavaScript.

DER ANLASS
    Der Owner am 2026-12-23, während Kaskade 5 im ersten Projekt in JavaScript: „… mir ist aufgefallen dass nicht
    organisiert wird im source Ordner: […] Das sollte spätestens beim nächsten Update passieren.“ Der Schnitt legte jede
    Datei direkt in src/; nach vier Kaskaden lagen dort Regeln, Ansicht, Start, Seite und Stil nebeneinander.

WAS HIER GEPRUEFT WIRD
    (1) ordnen.zuege: Module ohne DOM nach src/logik/, am DOM (oder mit einem import davon) nach src/oberflaeche/, der
        Stil nach src/stil/; die Seite, main.js und jedes Modul, das eine Seite lädt, bleiben oben; ein Kommentar mit
        document macht kein Modul am DOM; liegt am Ziel schon eine Datei, bleibt sie stehen; Python ordnet nichts.
    (2) ordnen.texte: die Pfade in import, in der Seite, im Stil (url, @import) und in den Tests, als ganze
        Zeichenkette, in Teilen und als Schnipsel (from "./spiel.js", href="style.css"); die Brücke bleibt.
    (3) werkbank.py ordnen: erst in einer Kopie, dann im Projekt mit eigenem Commit, die Tests grün, das Diagramm ohne
        Grün; rot in der Kopie ändert nichts; mit offenem Baum, laufender Kaskade, offener Handabnahme oder einem
        Frank-Fix wartet es (Exit 3); --pruefen zeigt nur.
    (4) Der Schnitt: Eine neue Datei liegt in ihrem Ordner, sonst ein Satz mit dem Ort; eine Datei, die es gibt,
        ändert die Stufe, wo sie liegt; in Python bleibt alles, wie es war. Die Vorgaben nennen die Ordner.
    (5) Frank, Axel und bau finden Module in den Ordnern; die Texte für Testschreiber und Handabnahme nennen sie.
    (6) stand nennt ordnen zwischen zwei Kaskaden, vor dem nächsten Auftrag.
"""
import shutil
import subprocess
from pathlib import Path

import pytest
from test_bau import PLAN, Umg, _commit, _git, _schreibe, eigen
from test_bl395_s75a_stack_und_bau_in_js import _bruecken_projekt, _toml
from test_bl487_s43_handabnahme import _kaskade

import abnahmetest
import axel
import diagramm
import frank
import handabnahme
import ordnen
import planer
import stand
import wege
import werkbank

NODE = pytest.mark.skipif(shutil.which("node") is None, reason="Node.js fehlt")
JS = wege.SPRACHEN["js"]
S = planer.STRICH

REGELN = ("// regeln.js: Zustand und Regeln, ohne DOM; kein document hier\n"
          "export const GROESSE = 3;\n\n"
          "export function anfang() {\n  return { stand: 0 };\n}\n")
ANSICHT = ('import { GROESSE } from "./regeln.js";\n\n'
           "export function zeige(zustand, anzeige) {\n"
           "  anzeige.textContent = `Stand ${zustand.stand} von ${GROESSE}`;\n}\n")
SPIEL = ('import { anfang } from "./regeln.js";\nimport { zeige } from "./ansicht.js";\n\n'
         "export function starte(anzeige) {\n  const zustand = anfang();\n  zeige(zustand, anzeige);\n"
         "  return zustand;\n}\n")
MAIN = 'import { starte } from "./spiel.js";\n\nstarte(document.getElementById("stand"));\n'
SEITE = ('<!doctype html>\n<html lang="de">\n<head>\n  <meta charset="utf-8">\n  <title>T</title>\n'
         '  <link rel="stylesheet" href="style.css">\n</head>\n<body>\n  <p id="stand"></p>\n'
         '  <script type="module" src="main.js"></script>\n</body>\n</html>\n')
STIL = ':root { --farbe: #222; }\n\nbody { background: url("bild.png"); color: var(--farbe); }\n'
TESTS = {
    "tests/test_regeln.py": ("from jsbruecke import rufe\n\n\ndef test_anfang():\n"
                             "    assert rufe(\"src/regeln.js\", \"anfang\") == {\"stand\": 0}\n"),
    "tests/test_seite.py": ("from pathlib import Path\n\nfrom jsbruecke import im_seite\n\n"
                            "WURZEL = Path(__file__).resolve().parents[1]\n\n\n"
                            "def test_seite_zeigt_den_stand():\n"
                            "    lauf = im_seite(\"src/index.html\")\n"
                            "    assert \"Stand 0 von 3\" in str(lauf.dom)\n\n\n"
                            "def test_die_seite_laedt_den_stil():\n"
                            "    html = (WURZEL / \"src\" / \"index.html\").read_text(encoding=\"utf-8\")\n"
                            "    assert 'href=\"style.css\"' in html\n\n\n"
                            "def test_main_laedt_spiel():\n"
                            "    text = (WURZEL / \"src\" / \"main.js\").read_text(encoding=\"utf-8\")\n"
                            "    assert 'import { starte } from \"./spiel.js\"' in text\n\n\n"
                            "def test_der_stil():\n"
                            "    stil = (WURZEL / \"src\" / \"style.css\").read_text(encoding=\"utf-8\")\n"
                            "    assert \"--farbe\" in stil\n"),
}


def _projekt(wurzel, mehr=None):
    """Ein Projekt in JavaScript mit allem flach in src/: Regeln, Ansicht, Spiel, Start, Seite, Stil, Bild."""
    wurzel = Path(wurzel)
    _toml(wurzel, "js")
    dateien = {"src/regeln.js": REGELN, "src/ansicht.js": ANSICHT, "src/spiel.js": SPIEL, "src/main.js": MAIN,
               "src/index.html": SEITE, "src/style.css": STIL, "src/bild.png": "kein Bild\n", "src/.gitkeep": "",
               "pyproject.toml": '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n', **TESTS, **(mehr or {})}
    _bruecken_projekt(wurzel, dateien)
    return wurzel


ERWARTET = [("src/ansicht.js", "src/oberflaeche/ansicht.js"), ("src/regeln.js", "src/logik/regeln.js"),
            ("src/spiel.js", "src/oberflaeche/spiel.js"), ("src/style.css", "src/stil/style.css")]


# --- (1) die Züge ------------------------------------------------------------------------------------------------------

def test_die_zuege_nach_aufgabe(tmp_path):
    _projekt(tmp_path)
    assert ordnen.zuege(tmp_path) == ERWARTET
    assert ordnen.am_dom(ANSICHT) and not ordnen.am_dom(REGELN), "der Kommentar mit document zählt nicht"
    assert not ordnen.am_dom(SPIEL), "spiel.js kommt nur über den import von ansicht.js zur Oberfläche"


def test_ein_modul_das_die_seite_laedt_bleibt_oben(tmp_path):
    _projekt(tmp_path, {"src/index.html": SEITE.replace('src="main.js"', 'src="start.js"'), "src/start.js": MAIN})
    zuege = dict(ordnen.zuege(tmp_path))
    assert "src/start.js" not in zuege and "src/main.js" not in zuege and "src/index.html" not in zuege


def test_ein_import_aus_einem_ordner_der_oberflaeche_zaehlt(tmp_path):
    _projekt(tmp_path, {"src/oberflaeche/knopf.js": "export function knopf(e) {\n  e.textContent = 'x';\n}\n",
                        "src/menue.js": 'import { knopf } from "./oberflaeche/knopf.js";\n\nexport const M = 1;\n'})
    assert dict(ordnen.zuege(tmp_path))["src/menue.js"] == "src/oberflaeche/menue.js"


def test_am_ziel_liegt_schon_eine_datei(tmp_path):
    _projekt(tmp_path, {"src/logik/regeln.js": "export const A = 1;\n"})
    assert "src/regeln.js" not in dict(ordnen.zuege(tmp_path))


def test_ohne_stack_js_nichts(tmp_path, capsys):
    _projekt(tmp_path)
    _toml(tmp_path, "python")
    assert ordnen.zuege(tmp_path) == []
    assert ordnen.main([], tmp_path) == 0 and "gelten für ein Projekt in JavaScript" in capsys.readouterr().out


# --- (2) die Texte -----------------------------------------------------------------------------------------------------

def test_die_texte_nach_dem_ordnen(tmp_path):
    _projekt(tmp_path)
    (tmp_path / "tests" / "test_esc.py").write_text(
        "TEXT = \"<link rel=\\\"stylesheet\\\" href=\\\"style.css\\\">\"\nP = ('src', 'style.css')\n"
        "Q = __import__('os').path.join(\"src\", \"style.css\")\n", encoding="utf-8")
    texte = ordnen.texte(tmp_path, ordnen.zuege(tmp_path))
    assert 'import { starte } from "./oberflaeche/spiel.js";' in texte["src/main.js"]
    assert texte["src/oberflaeche/spiel.js"].startswith(
        'import { anfang } from "../logik/regeln.js";\nimport { zeige } from "./ansicht.js";\n')
    assert texte["src/oberflaeche/ansicht.js"].startswith('import { GROESSE } from "../logik/regeln.js";')
    assert '<link rel="stylesheet" href="stil/style.css">' in texte["src/index.html"]
    assert '<script type="module" src="main.js">' in texte["src/index.html"]
    assert 'url("../bild.png")' in texte["src/stil/style.css"]
    assert 'rufe("src/logik/regeln.js", "anfang")' in texte["tests/test_regeln.py"]
    seite = texte["tests/test_seite.py"]
    assert "'href=\"stil/style.css\"' in html" in seite
    assert "'import { starte } from \"./oberflaeche/spiel.js\"' in text" in seite
    assert '(WURZEL / "src" / "stil" / "style.css")' in seite and '(WURZEL / "src" / "main.js")' in seite
    esc = texte["tests/test_esc.py"]
    assert 'href=\\"stil/style.css\\"' in esc and "('src', 'stil', 'style.css')" in esc
    assert 'join("src", "stil", "style.css")' in esc
    assert "src/regeln.js" not in "".join(texte.values())
    assert not any(Path(p).name.startswith("jsbruecke") for p in texte), "die Brücke gehört dem Kit"


def test_ein_schnipsel_mit_zwei_zielen_bleibt_im_test(tmp_path):
    """Lädt ein Modul im selben Ordner "./ansicht.js" weiter so, ein anderes aber neu, ist der Schnipsel nicht
    eindeutig: Im Test bleibt er, die Kopie zeigt dann, ob es reicht."""
    _projekt(tmp_path, {"src/zweit.js": 'import { zeige } from "./ansicht.js";\n\nexport const Z = 1;\n',
                        "tests/test_zweit.py": "T = 'from \"./ansicht.js\"'\n"})
    zuege = ordnen.zuege(tmp_path)
    assert dict(zuege)["src/zweit.js"] == "src/oberflaeche/zweit.js"
    assert "tests/test_zweit.py" not in ordnen.texte(tmp_path, zuege)


def test_crlf_bleibt_crlf(tmp_path):
    _projekt(tmp_path, {"src/main.js": MAIN.replace("\n", "\r\n")})
    text = ordnen.texte(tmp_path, ordnen.zuege(tmp_path))["src/main.js"]
    assert text == MAIN.replace("./spiel.js", "./oberflaeche/spiel.js").replace("\n", "\r\n")


# --- (3) der Befehl ----------------------------------------------------------------------------------------------------

def _closed(repo):
    """Kaskade 1 abgeschlossen, Handabnahme mit A und Diagramm, alles committet (wie im Feld)."""
    _kaskade(repo, 1)
    _schreibe(repo, handabnahme.datei(1), "# Handabnahme nach Kaskade 1\n\n## Ergebnis\n\nAntwort: A — passt.\n")
    diagramm.schreiben(repo, 1)
    _commit(repo, "docs(plan): Handabnahme nach Kaskade 1")


@NODE
def test_ordnen_im_projekt(git_repo, capsys):
    _projekt(git_repo)
    _commit(git_repo, "flach")
    _closed(git_repo)
    vorher = _git(git_repo, "rev-parse", "HEAD").strip()
    assert ordnen.main(["--pruefen"], git_repo) == 0
    assert _git(git_repo, "rev-parse", "HEAD").strip() == vorher and (git_repo / "src" / "regeln.js").is_file()
    assert ordnen.main([], git_repo) == 0, capsys.readouterr()
    aus = capsys.readouterr().out
    assert "In einer Kopie geordnet, sind die Tests grün" in aus and "geordnet und committet" in aus
    assert _git(git_repo, "log", "-1", "--format=%s").strip() == ordnen.COMMIT
    assert _git(git_repo, "status", "--porcelain").strip() == ""
    for alt, neu in ERWARTET:
        assert not (git_repo / alt).exists() and (git_repo / neu).is_file()
    assert (git_repo / "src" / ".gitkeep").is_file() and (git_repo / "src" / "bild.png").is_file()
    lauf = subprocess.run(["python3", "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], cwd=git_repo,
                          capture_output=True, text=True, check=False)
    assert lauf.returncode == 0, lauf.stdout[-1500:]
    text = (git_repo / diagramm.pfad()).read_text(encoding="utf-8")
    assert "src/oberflaeche/spiel.js" in text and "classDef neu" not in text and "Nichts grün" in text
    assert ordnen.main([], git_repo) == 0 and "src/ ist geordnet" in capsys.readouterr().out


@NODE
def test_rot_in_der_kopie_aendert_nichts(git_repo, capsys):
    _projekt(git_repo, {"tests/test_fest.py": "from pathlib import Path\n\n\ndef test_fest():\n"
                                              "    assert Path('src/' + 'regeln.js').is_file()\n"})
    _commit(git_repo, "flach")
    _closed(git_repo)
    vorher = _git(git_repo, "rev-parse", "HEAD").strip()
    assert ordnen.main([], git_repo) == 1
    assert "im Projekt bleibt alles, wie es ist" in capsys.readouterr().err
    assert _git(git_repo, "rev-parse", "HEAD").strip() == vorher and (git_repo / "src" / "regeln.js").is_file()
    assert _git(git_repo, "status", "--porcelain").strip() == "" and not (git_repo / "src" / "logik").exists()


@pytest.mark.parametrize("lage, satz", [
    ("baum", "der Arbeitsbaum ist nicht sauber"),
    ("kaskade", "Kaskade 2 läuft noch"),
    ("handabnahme", "die Handabnahme nach Kaskade 1 ist offen"),
    ("frankfix", "ein Frank-Fix liegt an"),
])
def test_ordnen_wartet(git_repo, capsys, lage, satz):
    import frankfix
    _projekt(git_repo)
    _commit(git_repo, "flach")
    if lage == "handabnahme":
        _kaskade(git_repo, 1)
    else:
        _closed(git_repo)
    if lage == "baum":
        _schreibe(git_repo, "notiz.txt", "offen\n")
    elif lage == "kaskade":  # seit Welle S81 (Kit-BL-589) mit Plan; ein Auftrag allein wartet nicht mehr
        _schreibe(git_repo, "plans/team-kaskade-2-mehr/auftrag.md", "# Auftrag\n")
        _schreibe(git_repo, "plans/team-kaskade-2-mehr.md", "# Kaskade 2\n")
        _commit(git_repo, "Auftrag und Plan 2")
    elif lage == "frankfix":
        _schreibe(git_repo, frankfix.pfad(), "# Frank-Fix\n")
        _commit(git_repo, "Frank-Fix")
    assert ordnen.main([], git_repo) == 3
    assert satz in capsys.readouterr().err
    assert (git_repo / "src" / "regeln.js").is_file()


def test_das_verb(tmp_path, monkeypatch, capsys):
    _projekt(tmp_path)
    monkeypatch.chdir(tmp_path)
    assert werkbank.main(["ordnen", "--pruefen"]) == 0
    assert "src/regeln.js -> src/logik/regeln.js" in capsys.readouterr().out
    assert werkbank.main(["ordnen", "weiter"]) == 2


# --- (4) der Schnitt ---------------------------------------------------------------------------------------------------

def _schnitt(*stufen):
    return "\n".join(f"## Stufe {i} {S} T{i}\n{zeile}\ninhalt: macht etwas.\n" for i, zeile in enumerate(stufen, 1))


def test_der_schnitt_kennt_die_ordner(tmp_path):
    _projekt(tmp_path)
    for zeile in ("neu: src/logik/zaehlen.js", "neu: src/oberflaeche/knopf.js", "neu: src/hilfe.html",
                  "neu: src/stil/druck.css", "aendern: src/regeln.js\nfunktion: anfang"):
        assert planer.schnitt_lesen(_schnitt(zeile), tmp_path, JS)
    for zeile, satz in (("neu: src/zaehlen.js", ("ein Modul ohne DOM gehört nach src/logik/, eines am DOM nach "
                                                 "src/oberflaeche/, der Start ist src/main.js (Kit-BL-587)")),
                        ("neu: src/druck.css", "ein Stil gehört nach src/stil/ (Kit-BL-587)"),
                        ("neu: src/stil/hilfe.html", "eine Seite liegt direkt in src/ (Kit-BL-587)"),
                        ("neu: src/logik/tief/x.js", "ein Modul ohne DOM gehört nach src/logik/")):
        with pytest.raises(planer.NichtInForm, match=satz.replace("(", r"\(").replace(")", r"\)")):
            planer.schnitt_lesen(_schnitt(zeile), tmp_path, JS)


def test_eine_datei_die_woanders_liegt(tmp_path):
    _projekt(tmp_path)
    shutil.move(tmp_path / "src" / "ansicht.js", tmp_path / "src" / "oberflaeche.js")
    (tmp_path / "src" / "oberflaeche").mkdir()
    shutil.move(tmp_path / "src" / "oberflaeche.js", tmp_path / "src" / "oberflaeche" / "ansicht.js")
    with pytest.raises(planer.NichtInForm, match=r"aendern: src/ansicht\.js, die Datei gibt es nicht; sie liegt unter "
                                                 r"src/oberflaeche/ansicht\.js"):
        planer.schnitt_lesen(_schnitt("aendern: src/ansicht.js\nfunktion: zeige"), tmp_path, JS)
    assert planer.schnitt_lesen(_schnitt("aendern: src/oberflaeche/ansicht.js\nfunktion: zeige"), tmp_path, JS)
    zwei = _schnitt("neu: src/logik/neu.js", "aendern: src/logik/neu.js\nfunktion: f")
    assert [s["datei"] for s in planer.schnitt_lesen(zwei, tmp_path, JS)] == ["src/logik/neu.js"] * 2


def test_in_python_bleibt_der_schnitt(tmp_path):
    (tmp_path / "src").mkdir()
    with pytest.raises(planer.NichtInForm, match="Unterordner erst ab der gestaffelten Übersicht"):
        planer.schnitt_lesen(_schnitt("neu: src/logik/zaehlen.py"), tmp_path)


def test_die_vorgaben_nennen_die_ordner():
    assert "src/logik/<name>.js" in planer.SCHNITT_JS and "src/oberflaeche/<name>.js" in planer.SCHNITT_JS
    assert "src/stil/<name>.css" in planer.SCHNITT_JS and "Kit-BL-587" in planer.SCHNITT_JS
    assert '"../logik/regeln.js"' in planer.VORLAGE_JS and 'href=\\"stil/' not in planer.VORLAGE_JS
    assert 'href="stil/<name>.css"' in planer.VORLAGE_JS
    assert "src/logik/<name>.js" not in planer.SCHNITT and "src/logik" not in planer.SCHNITT_BASH


# --- (5) Frank, Axel, bau, Texte ---------------------------------------------------------------------------------------

def test_frank_findet_module_in_ordnern(tmp_path):
    _projekt(tmp_path)
    (tmp_path / "src" / "logik").mkdir()
    shutil.move(tmp_path / "src" / "regeln.js", tmp_path / "src" / "logik" / "regeln.js")
    (tmp_path / "src" / "logik" / "regeln.js").write_text(
        REGELN + "\nexport function setze(z) {\n  if (z < 0) throw new RangeError('Feld');\n  return z;\n}\n",
        encoding="utf-8")
    assert frank.js_modul(tmp_path, "regeln") == "src/logik/regeln.js"
    assert frank.js_modul(tmp_path, "fehlt") == "src/fehlt.js"
    fund = {"block": "### HM-1 — x\n- **Erwartung**: `regeln.setze` wirft `RangeError`.\n"}
    assert "--- src/logik/regeln.js: setze ---" in frank.code_aus_erwartung(tmp_path, fund, set())
    assert any(z.startswith("src/logik/regeln.js:") for z in frank.raise_zeilen(tmp_path, fund).split("\n")), \
        frank.raise_zeilen(tmp_path, fund)


def test_axel_kennt_die_woerter_in_ordnern(tmp_path):
    _projekt(tmp_path, {"src/logik/tief.js": "export function tief() {\n  return { nurHier: 1 };\n}\n"})
    test = "from jsbruecke import rufe\n\n\ndef test_a():\n    assert rufe('src/logik/tief.js', 'tief').nurHier\n"
    assert "nurHier" not in str(axel.fehlende_namen(tmp_path, test))
    assert "sonstNirgends" in str(axel.fehlende_namen(tmp_path, test.replace(").nurHier", ").sonstNirgends")))


def test_die_texte_fuer_testschreiber_und_handabnahme():
    assert 'rufe(\\"src/logik/<name>.js\\"' not in abnahmetest.REGELN_BRUECKE
    assert 'rufe("src/logik/<name>.js"' in abnahmetest.REGELN_BRUECKE
    assert 'im_dom("src/oberflaeche/<name>.js"' in abnahmetest.REGELN_BRUECKE
    assert 'WURZEL / "src" / "stil" / "<name>.css"' in abnahmetest.REGELN_BRUECKE
    befehl = "node -e 'import(\"./src/logik/<modul>.js\").then(m => console.log(m.<funktion>(<eingabe>)))'"
    assert befehl in handabnahme.MODUL.format(ordner="src", seite="src/index.html", zeichen=120)


GITTER_ORDNER = "src/logik/gitter.js"


@pytest.fixture
def js_ordner_projekt(git_repo):
    from test_bl395_s75a_stack_und_bau_in_js import ALT_JS, PLAN_JS, QUELLE, TEST_GITTER, TEST_NEU
    _schreibe(git_repo, "pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
    _toml(git_repo, "js")
    _bruecken_projekt(git_repo, {GITTER_ORDNER: ALT_JS,
                                 "tests/test_gitter.py": TEST_GITTER.replace("src/gitter.js", GITTER_ORDNER),
                                 PLAN: PLAN_JS.replace("src/gitter.js", GITTER_ORDNER),
                                 QUELLE: TEST_NEU.replace("src/gitter.js", GITTER_ORDNER)})
    _commit(git_repo, "projekt in js, in Ordnern")
    return git_repo


@NODE
def test_bau_baut_eine_stufe_in_einem_ordner(tmp_path, js_ordner_projekt):
    from test_bl395_s75a_stack_und_bau_in_js import GUT
    umg = Umg(tmp_path, js_ordner_projekt)
    with eigen(GUT.replace("src/gitter.js", GITTER_ORDNER)) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stderr[-2500:]
    assert "Array.from({ length: zeilen }" in (js_ordner_projekt / GITTER_ORDNER).read_text(encoding="utf-8")
    assert set(_git(js_ordner_projekt, "show", "--name-only", "--format=", "HEAD").split()) == {
        GITTER_ORDNER, "tests/test_leer.py"}


def test_das_diagramm_ohne_gruen(git_repo):
    _kaskade(git_repo, 1)
    _projekt(git_repo)
    _commit(git_repo, "flach")
    diagramm.schreiben(git_repo, 1)
    _commit(git_repo, "docs(plan): Diagramm")
    for alt, neu in ERWARTET:
        (git_repo / neu).parent.mkdir(parents=True, exist_ok=True)
        _git(git_repo, "mv", alt, neu)
    mit = diagramm.schreiben(git_repo, 1)
    assert mit["neu"], "mit Grün sind die neuen Pfade neu"
    ohne = diagramm.schreiben(git_repo, 1, gruen=False)
    text = (git_repo / diagramm.pfad()).read_text(encoding="utf-8")
    assert ohne["neu"] == [] and "classDef neu" not in text and "linkStyle" not in text
    assert "Nichts grün: Die Teile sind dieselben, nur ihre Pfade änderten sich." in text


# --- (6) stand ---------------------------------------------------------------------------------------------------------

def test_stand_nennt_ordnen_zwischen_zwei_kaskaden(git_repo, capsys):
    _projekt(git_repo)
    _commit(git_repo, "flach")
    _closed(git_repo)
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert "Ordner in src/ (Kit-BL-587): 4 Datei(en) liegen noch direkt dort" in aus
    assert ("Nächster Schritt laut Briefing: Vorher die Ordner (Kit-BL-587): Erst committen, was offen ist (auch einen "
            "neuen Auftrag); dann fährst du werkbank.py ordnen selbst") in aus


def test_stand_waehrend_einer_kaskade_nur_die_zeile(git_repo, capsys):
    _projekt(git_repo)
    _commit(git_repo, "flach")
    _kaskade(git_repo, 1)
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert "sobald diese Kaskade abgeschlossen ist" in aus and "Vorher die Ordner" not in aus


def test_stand_ohne_js_schweigt(git_repo, capsys):
    _closed(git_repo)
    assert stand.stand(git_repo) == 0
    assert "Kit-BL-587" not in capsys.readouterr().out


# --- (7) die Lehre aus Kaskade 5 (Kit-BL-588) --------------------------------------------------------------------------
# Im Feld zeigte die Seite das Passen nie: Der Auftrag fragte den Spieler am Zug, und den lässt der Zug nur am Zug, wenn
# er Züge hat. Die Tests bauten Spielstände von Hand, die das Spiel nie erzeugt; der Plan schrieb das Seltsame unter
# bewusst, und Marv prüfte nur kaputte Eingaben. In 2000 Zufallspartien kam 842-mal ein Pass, gezeigt nie.

def test_der_fokus_gibt_den_zweifel_an_marv():
    for vorgabe in (planer.FOKUS, planer.FOKUS_JS, planer.vorgaben(JS)["fokus"]):
        assert "Unter bewusst: steht nur, was der Auftrag ausdrücklich so will." in vorgabe
        assert "als Fall am echten Ablauf unter marv: erst die Funktion, die den Zustand erzeugt, dann die neue " \
               "(Kit-BL-588)" in vorgabe


def test_marv_prueft_auch_den_echten_ablauf():
    import sweep
    assert sweep.MARV.startswith("Du bist Marv") and "und der echte Ablauf: den Zustand so hergestellt, wie das " \
                                                     "Programm ihn erzeugt" in sweep.MARV
    assert "(Kit-BL-588)" in sweep.MARV and "(Kit-BL-588)" not in sweep.HARRY


def test_testschreiber_und_reproducer_bauen_zustaende_wie_das_programm():
    satz = "Ein Zustand, den der Test von Hand baut, ist einer, den das Programm selbst erzeugen kann."
    assert satz in abnahmetest.REGELN_BRUECKE and satz in abnahmetest.AUFTRAG_TEST_JS
    assert satz in frank.TESTSCHREIBER_JS and satz not in abnahmetest.AUFTRAG_TEST, "Python bleibt, wie es war"


def test_der_berater_prueft_die_zusage_an_der_funktion():
    briefing = Path(planer.__file__).resolve().parents[2] / "bootstrap" / "consultant.md"
    if not briefing.is_file():
        pytest.skip("Das Briefing liegt hier nicht (Installation des Projekts)")
    text = briefing.read_text(encoding="utf-8")
    assert "Hängt eine Zusage der Schnittstelle an einem Zustand (etwa wer am Zug ist), liest du die Funktion" in text
    assert "erst die Handabnahme zeigt den Fehler (Kit-BL-588)" in text
