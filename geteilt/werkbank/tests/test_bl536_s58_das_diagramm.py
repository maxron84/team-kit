"""Skizze H, Welle S58 (Kit-BL-536): das Diagramm des Programms, nach jeder Kaskade ausgebaut.

DER ANLASS (2026-12-20)
    Der Owner: „Ich habe mal eine Frage, ist es dem lokalen teamkit möglich nach jeder Kaskade ein Fluss- oder
    ähnliches Diagramm anzulegen und immer weiter auszubauen und dieses dann nach Abschluss zu präsentieren?“ Auf die
    Wahl A (aus dem Code), B (das Modell zeichnet) oder C (beides): „A es geht mir genau darum, eher den technischen
    Teil, die Specs können in einem weiteren Diagramm gerne abgebildet werden, oder beides kombiniert.“

WAS HIER GEPRUEFT WIRD
    (1) Der Aufbau aus dem Code: Module als Gruppen, Funktionen und Klassen als Knoten, Aufrufe als Kanten, auch über
        imports mit Alias und aus Paketen; der Start im Startblock; die Quellen nach außen (Datenbank, REST-Dienst,
        Dateien, Terminal). Ein Aufruf über self zählt nicht, einer in einer Methode für ihre Klasse. Ohne Python stand
        ein Hinweis da (Kit-BL-538); seit Welle S76c zeigt es den Aufbau auch in Bash (test_bl538_s76c_…). Ein
        Syntaxfehler hält nichts auf, viele Funktionen werden zu Modulen.
    (2) Die Kaskaden: der Zweck, je Kaskade Zusage und die Dateien, die sie geändert hat.
    (3) Grün ist, was seit dem committeten Diagramm neu ist; ein zweiter Aufruf ohne Commit schreibt dasselbe.
    (4) Das Verb werkbank.py diagramm, und die Handabnahme schreibt das Diagramm und legt es vor.
"""
import re
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree

import pytest

import bau
import consultant
import diagramm
import einstellungen
import handabnahme
import kitpfade
import planer
from test_bl487_s43_handabnahme import _kaskade, _schritte

WERKBANK = Path(__file__).resolve().parents[1]
DATENBANK = '''"""datenbank: die Liga in sqlite."""
import sqlite3


def verbinden(pfad):
    """Die Verbindung."""
    return sqlite3.connect(pfad)


def speichern(verbindung, ergebnis):
    """Speichert ein Ergebnis."""
    with verbindung:
        verbindung.execute("INSERT INTO ergebnisse VALUES (?)", (ergebnis,))
'''
DIENST = '''"""dienst: holt Spiele von einer REST API."""
import json
from urllib.request import urlopen


def abrufen(url):
    """Das JSON unter url."""
    with urlopen(url, timeout=10) as antwort:
        return json.loads(antwort.read())
'''
LIGA = '''"""liga: die Liga im Terminal."""
import sys
from pathlib import Path

import datenbank as db
from dienst import abrufen as holen


class Bericht:
    """Schreibt den Bericht."""

    def schreiben(self, pfad):
        """Schreibt ihn in eine Datei."""
        self.vorbereiten()
        Path(pfad).write_text("x", encoding="utf-8")

    def vorbereiten(self):
        """Nichts."""


def simulieren(verbindung):
    """Simuliert einen Spieltag."""
    for spiel in holen("https://x.test/spiele"):
        db.speichern(verbindung, spiel)


def main(argv=None):
    """Der Einstieg."""
    simulieren(db.verbinden("liga.db"))
    Bericht().schreiben("bericht.txt")
    print("fertig")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''


def _git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    return r.stdout


def _schreibe(repo, name, text):
    pfad = Path(repo) / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(text, encoding="utf-8")


def _commit(repo, nachricht):
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", nachricht)


def _liga(repo):
    for name, text in (("src/datenbank.py", DATENBANK), ("src/dienst.py", DIENST), ("src/liga.py", LIGA),
                       ("tests/test_liga.py", "import liga\n\n\ndef test_x():\n    liga.main()\n"),
                       ("src/test_innen.py", "def test_y():\n    pass\n")):
        _schreibe(repo, name, text)
    _commit(repo, "liga")


# --- (1) der Aufbau -------------------------------------------------------------------------------------------------

def test_der_aufbau_kennt_module_aufrufe_und_quellen(git_repo):
    _liga(git_repo)
    knoten, gruppen, kanten, fehler = diagramm.aufbau(git_repo)
    assert fehler == [] and gruppen == {"m__datenbank": "src/datenbank.py", "m__dienst": "src/dienst.py",
                                        "m__liga": "src/liga.py"}, "ohne Tests"
    assert kanten == sorted([
        ("f__datenbank__speichern", "q__db"), ("f__datenbank__verbinden", "q__db"),
        ("f__dienst__abrufen", "q__rest"),
        ("f__liga__Bericht", "q__dateien"),
        ("f__liga__main", "f__datenbank__verbinden"), ("f__liga__main", "f__liga__Bericht"),
        ("f__liga__main", "f__liga__simulieren"), ("f__liga__main", "q__terminal"),
        ("f__liga__simulieren", "f__datenbank__speichern"), ("f__liga__simulieren", "f__dienst__abrufen"),
        ("s__liga", "f__liga__main")]), kanten
    assert knoten["f__liga__Bericht"] == ("Bericht (Klasse)", '["{}"]', "m__liga")
    assert knoten["s__liga"][0] == "Start: src/liga.py" and knoten["q__db"][0] == "sqlite-Datenbank"
    text = diagramm.mermaid("LR", knoten, gruppen, kanten)
    for zeile in ('    s__liga(["Start: src/liga.py"])', '    q__db[("sqlite-Datenbank")]',
                  '    q__rest{{"REST-Dienst"}}', '    q__terminal>"Terminal"]', '    q__dateien[["Dateien"]]',
                  '    subgraph m__liga["src/liga.py"]', '        f__liga__main["main"]',
                  "    f__liga__simulieren --> f__dienst__abrufen"):
        assert zeile in text.split("\n"), zeile
    assert text.startswith("```mermaid\nflowchart LR\n") and text.endswith("\n```")


def test_ein_paket_mit_relativem_import_und_requests(git_repo):
    _schreibe(git_repo, "src/paket/__init__.py", "")
    _schreibe(git_repo, "src/paket/a.py", '"""a."""\nfrom . import b\n\n\ndef f():\n    """F."""\n    b.g()\n')
    _schreibe(git_repo, "src/paket/b.py", '"""b."""\nimport requests\n\n\ndef g():\n    """G."""\n'
              '    requests.get("https://x.test", timeout=5)\n')
    _commit(git_repo, "paket")
    _, gruppen, kanten, _ = diagramm.aufbau(git_repo)
    assert ("f__paket_a__f", "f__paket_b__g") in kanten and ("f__paket_b__g", "q__rest") in kanten, kanten
    assert "m__paket_a" in gruppen


def test_ohne_python_nur_die_kaskaden_und_der_hinweis(git_repo):
    """Seit Welle S76c (Kit-BL-538) hat auch ein Skript in Bash seinen Aufbau; den Hinweis gibt es nur ohne Code."""
    _kaskade(git_repo, 1)
    ergebnis = diagramm.schreiben(git_repo, 1)
    text = (git_repo / ergebnis["pfad"]).read_text(encoding="utf-8")
    assert "bisher nur für Python" not in text and 's__werkzeug_sh(["Start: src/werkzeug.sh"])' in text
    assert text.count("```mermaid") == 2 and "## Kaskaden" in text


def test_ein_syntaxfehler_haelt_nichts_auf(git_repo):
    _liga(git_repo)
    _schreibe(git_repo, "src/kaputt.py", "def f(:\n")
    knoten, _, _, fehler = diagramm.aufbau(git_repo)
    assert fehler == ["src/kaputt.py"] and "f__liga__main" in knoten
    diagramm.schreiben(git_repo)
    assert "Nicht lesbar (Syntaxfehler), darum ohne Teile: `src/kaputt.py`" in (
        git_repo / diagramm.pfad()).read_text(encoding="utf-8")


def test_viele_funktionen_werden_zu_modulen(git_repo, monkeypatch):
    _liga(git_repo)
    monkeypatch.setattr(diagramm, "HOECHSTENS_FUNKTIONEN", 2)
    knoten, gruppen, kanten, _ = diagramm.aufbau(git_repo)
    assert gruppen == {} and {"m__liga", "m__datenbank", "m__dienst", "q__db"} <= set(knoten)
    assert ("m__liga", "m__datenbank") in kanten and ("s__liga", "m__liga") in kanten and not any(
        k.startswith("f__") for k in knoten)


def test_kennungen_und_texte_sind_fuer_mermaid_sicher():
    assert diagramm.kennung("f", "größe.teil", "a-b") == "f__groesse_teil__a_b"
    assert diagramm.text('ein "Satz"\nmit `code`') == "ein 'Satz' mit code"
    assert len(diagramm.text("x" * 200)) == diagramm.TEXT_ZEICHEN


# --- (2) die Kaskaden -----------------------------------------------------------------------------------------------

def test_die_kaskaden_nennen_zusage_und_geaenderte_dateien(git_repo):
    """Seit Welle S63 (Kit-BL-549) in einer Linie: je Kasten fett der Titel, die ganze Zusage und kursiv die
    geänderten Dateien; vorher war je Datei ein Knoten, mit einer Kante von jeder Kaskade, und das gab eine Treppe."""
    _kaskade(git_repo, 1)
    _kaskade(git_repo, 2, name="mehr")
    knoten, kanten = diagramm.kaskaden(git_repo)
    assert knoten["z"][0] == "<b>Zweck</b><br/>Ein Werkzeug im Terminal"
    assert knoten["k1"][0] == ("<b>Kaskade 1 — Hilfe</b><br/>Der Befehl --hilfe zeigt die Hilfe. Ein leerer Wert "
                               "endet mit Exit 1.<br/><i>geändert: src/werkzeug.sh</i>")
    assert kanten == [("z", "k1", "-.->"), ("k1", "k2", "-.->")]


# --- (3) grün ist das Neue ------------------------------------------------------------------------------------------

def test_neu_ist_gruen_gemessen_am_committeten_diagramm(git_repo):
    _liga(git_repo)
    erstes = diagramm.schreiben(git_repo, 1)
    text = (git_repo / diagramm.pfad()).read_text(encoding="utf-8")
    assert erstes["erstes"] and "Das erste Diagramm; alles darin ist neu." in text and "class " not in text
    _commit(git_repo, "docs(plan): Diagramm")
    _schreibe(git_repo, "src/datenbank.py", DATENBANK + '\n\ndef tabelle(verbindung):\n    """Die Tabelle."""\n'
              '    return verbindung.execute("SELECT 1").fetchall()\n')
    _schreibe(git_repo, "src/liga.py", LIGA.replace('    print("fertig")', "    print(db.tabelle(None))"))
    ergebnis = diagramm.schreiben(git_repo, 2)
    text = (git_repo / diagramm.pfad()).read_text(encoding="utf-8")
    assert ergebnis["neu"] == ["tabelle in src/datenbank.py", "tabelle → sqlite-Datenbank", "main → tabelle"]
    assert "    class f__datenbank__tabelle neu" in text and "    linkStyle " in text
    assert "- tabelle in src/datenbank.py\n- tabelle → sqlite-Datenbank\n- main → tabelle\n" in text
    nochmal = diagramm.schreiben(git_repo, 2)
    assert nochmal == ergebnis and (git_repo / diagramm.pfad()).read_text(encoding="utf-8") == text
    assert diagramm.zusammenfassung(ergebnis) == ("Diagramm: plans/diagramm.md — eben geschrieben, neu seit dem "
                                                  "letzten: tabelle in src/datenbank.py; tabelle → sqlite-Datenbank; "
                                                  "main → tabelle (Kit-BL-536).")


def test_gruen_nur_im_eigenen_diagramm(git_repo):
    """class legte in Mermaid einen Knoten neu an, den das Diagramm nicht kennt: Jedes nennt nur seine eigenen."""
    _liga(git_repo)
    _kaskade(git_repo, 1)
    diagramm.schreiben(git_repo, 1)
    _commit(git_repo, "docs(plan): Diagramm")
    _kaskade(git_repo, 2, name="mehr")
    _schreibe(git_repo, "src/neu.py", '"""neu."""\n\n\ndef f():\n    """F."""\n')
    _commit(git_repo, "neu")
    diagramm.schreiben(git_repo, 2)
    aufbau_teil, kaskaden_teil = (git_repo / diagramm.pfad()).read_text(encoding="utf-8").split("## Kaskaden", 1)
    assert "    class f__neu__f neu" in aufbau_teil and "k2" not in aufbau_teil
    assert re.search(r"^    class [\w,]*\bk2\b[\w,]* neu$", kaskaden_teil, re.M) and "f__neu__f" not in kaskaden_teil


# --- (4) Verb und Handabnahme ---------------------------------------------------------------------------------------

def test_das_verb_schreibt_und_nennt_den_befehl_zum_anzeigen(git_repo, capsys):
    _liga(git_repo)
    assert diagramm.main([], git_repo) == 0
    aus = capsys.readouterr().out
    assert "Diagramm: plans/diagramm.md — eben geschrieben, das erste Diagramm (Kit-BL-536)." in aus
    assert f"Anzeigen: {kitpfade.editor()} plans/diagramm.md, dann Strg+K V." in aus
    for falsch in (["x"], ["1", "2"]):
        assert diagramm.main(falsch, git_repo) == 2
    r = subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "diagramm"], cwd=git_repo,
                       capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert r.returncode == 0 and "Diagramm: plans/diagramm.md" in r.stdout, r.stderr


def test_die_handabnahme_schreibt_das_diagramm_und_legt_es_vor(git_repo, capsys):
    _kaskade(git_repo, 1)
    assert handabnahme.main([], git_repo) == 0
    aus = capsys.readouterr().out
    vorher, nachher = aus.split("So gehst du vor:", 1)
    assert "Diagramm: plans/diagramm.md — eben geschrieben, das erste Diagramm (Kit-BL-536)." in vorher
    assert "So sieht dein Programm jetzt aus" not in nachher, "seit Welle S118 erst, wenn die Schritte passen"
    _schritte(git_repo)
    capsys.readouterr()
    assert handabnahme.main([], git_repo) == 0
    nachher = capsys.readouterr().out.split("3. Schreib ihm genau diese Nachricht.", 1)[1]
    assert "**So sieht dein Programm jetzt aus:** `plans/diagramm.md` anklicken, dann Strg+K V." in nachher
    assert "das Kit committet sie mit dem Diagramm (Kit-BL-774)." in nachher, "seit Welle S121, bis dahin er selbst"
    assert (git_repo / "plans" / "diagramm.md").is_file()


@pytest.mark.parametrize("beantwortet", [True, False])
def test_ohne_handabnahme_kein_diagramm(git_repo, capsys, beantwortet):
    _kaskade(git_repo, 1, geaendert=beantwortet)  # ohne Antwort: der Produktivcode blieb gleich
    if beantwortet:
        _schreibe(git_repo, handabnahme.datei(1), handabnahme.vorlage({"n": 1, "umfasst": [1]}).replace(
            "Antwort:\n", "Antwort:\n\nA\n"))
        _commit(git_repo, "docs(plan): Handabnahme nach Kaskade 1")
    assert handabnahme.main([], git_repo) == 0
    assert "Diagramm:" not in capsys.readouterr().out and not (git_repo / "plans" / "diagramm.md").exists()


# --- Das Kit selbst als Bild, je Weg eine Datei (Kit-BL-559, Welle S103) ----------------------------------------------

DOKU = WERKBANK.parents[1] / "doku"


def _bild(name):
    pfad = DOKU / name
    if not pfad.is_file():
        pytest.skip("die Bilder des Kits liegen nur im Kit")
    inhalt = pfad.read_text(encoding="utf-8")
    bilder = re.findall(r"```mermaid\n(.*?)```", inhalt, re.S)
    assert len(bilder) == 1, name
    return inhalt, bilder[0]


@pytest.mark.parametrize("name", ["diagramm-local-kit.md", "diagramm-claude-code.md"])
def test_das_bild_beginnt_beim_menschen_und_liest_sich_von_oben(name):
    """Kein Pfeil führt zurück zum Anfang: Sonst stellt Mermaid die Mitte nach oben und den Menschen ans Ende."""
    _, bild = _bild(name)
    knoten = re.findall(r"^    (?:    )?([A-Z]+)[(\[{]", bild, re.M)
    pfeile = re.findall(r"([A-Z]+)(?=(?: -- \"[^\"]+\")? --> ([A-Z]+))", bild)
    assert knoten[0] == "DU" and not [p for p in pfeile if p[1] == "DU"], pfeile
    assert {k for p in pfeile for k in p} == set(knoten), "jeder Kasten hängt an einem Pfeil, und keiner fehlt"
    klassen = {k for zeile in re.findall(r"^    class ([A-Z,]+) ", bild, re.M) for k in zeile.split(",")}
    assert klassen == set(knoten), "jeder Kasten hat seine Farbe: gelb der Mensch, blau das Kit"


def test_die_bilder_nennen_nur_was_es_gibt():
    lokal, _ = _bild("diagramm-local-kit.md")
    cloud, _ = _bild("diagramm-claude-code.md")
    kit = DOKU.parent
    for skript in set(re.findall(r"`?\./([a-z-]+\.sh)", lokal + cloud)):
        assert (kit / "bash" / "entry" / skript).is_file(), skript
    hilfe = subprocess.run([sys.executable, "-B", str(WERKBANK / "werkbank.py"), "--hilfe"], capture_output=True,
                           text=True, encoding="utf-8", timeout=60).stdout
    tabelle = lokal.split("## Wer ist wer", 1)[1].split("## Wo du nachsiehst", 1)[0]
    verben = {v for v in re.findall(r"`([a-z]+)`", tabelle)} | set(re.findall(r"werkbank\.py ([a-z]+)", lokal))
    assert {"bau", "harry", "marv", "frank", "frankfix", "axel", "stand", "strom"} <= verben
    for verb in verben:
        assert re.search(rf"^ +{verb}\b", hilfe, re.M), verb


@pytest.mark.parametrize("weg", ["claude-code", "local-kit"])
def test_die_wechselwirkung_stimmt_mit_dem_code(weg):
    """Kit-BL-797: Was die Bilder an Zahlen, Ports und Modellen nennen, steht so im Code; sonst veralten sie still."""
    dokument, _ = _bild(f"diagramm-{weg}.md")
    name = f"wechselwirkung-{weg}.svg"
    assert f"]({name})" in dokument
    bild = (DOKU / name).read_text(encoding="utf-8")
    wurzel = ElementTree.fromstring(bild)
    assert not re.search(r"(?:href|src)=|url\((?!#)|@import", bild), "nichts von außen, das Bild steht für sich"
    zeilen = [t.text for t in wurzel.iter("{http://www.w3.org/2000/svg}text")]
    text, kit = " ".join(zeilen), DOKU.parent
    if weg == "local-kit":
        werte = einstellungen.VORGABE
        gross, turbo = werte["fenster"] // 1024, werte["turbo_fenster"] // 1024
        soll = [f"je Stufe bis zu {bau.VERSUCHE} Versuche", f"je Frage bis zu {planer.VERSUCHE} Versuche",
                f"127.0.0.1:{consultant.PORT}", werte["adresse"].removeprefix("http://"), f"Fenster {gross}K",
                f"Turbo {turbo}K, sonst {gross}K"]
    else:
        skripte = {n: (kit / "bash" / n).read_text(encoding="utf-8") for n in
                   ("lib.sh", "entry/vollautomatik.sh", "entry/frank.sh", "entry/ralph.sh")}

        def vorgabe(skript, variable):
            return re.search(rf"{variable}:-([a-z0-9]+)", skripte[skript]).group(1)

        assert "<promise>STUFE_${STUFE}_COMPLETE</promise>" in skripte["entry/ralph.sh"]
        assert (kit / "geteilt" / "prompts" / "rolle-architekt.md").is_file()
        soll = [f"höchstens {vorgabe('entry/vollautomatik.sh', 'TEAM_MAX_RUNDEN')} Runden",
                f"nach {vorgabe('entry/frank.sh', 'TEAM_FRANK_MAX_VERSUCHE')} Versuchen an Axel",
                f"Ralph, Modell: {vorgabe('lib.sh', 'TEAM_MODEL_LOOP').capitalize()}",
                f"Axel, Modell: {vorgabe('lib.sh', 'TEAM_MODEL_STRONG').capitalize()}", "STUFE_N_COMPLETE",
                "(rolle-architekt.md)", "./vollautomatik.sh"]
    assert [s for s in soll if s not in text] == []
