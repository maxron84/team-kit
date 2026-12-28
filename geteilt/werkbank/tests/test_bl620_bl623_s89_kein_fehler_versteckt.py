"""Welle S89 (Kit-BL-620 bis 623, 625): Das Kit versteckt keinen Fehler mehr, und seine Prüfungen dauern kürzer.

DER ANLASS (2026-12-27, Kaskade 2 in `Feld N`)
    Eine Seite fing den Fehler der Datenbank und zeigte eine leere Liste: Wäre die Datenbank nicht erreichbar, sähe es
    aus, als wären alle Einträge weg. Schuld war das Kit: Ein Test aus Kaskade 1 lud die Seite ohne db=, und plan bat
    das Modell darum, die Seite zu ändern statt den Test. Dazu zwei Verzögerungen: Mit den Aufrufern in jeder Anfrage
    (Welle S88) dachte Harry doppelt so lang, und ein Update dauerte rund 14 Minuten, fast alles davon der Selbsttest.

WAS DER OWNER SAGTE (2026-12-27)
    Auf „Soll ich das Kit so verbessern und danach dein Projekt damit updaten, und wenn ja, nach A oder B?“: „B, ja“.
    Davor, für alle Wellen: „Vor allem was erheblich Verzögerungen wie heute angeht, und allgemeine unnötige
    Verzögerungen, das ist selbstredend zu beheben.“

GEPRÜFT
    BL-620: Ein alter Test, dem nur die Datenbank fehlt, bekommt sie vom Kit, ohne Anfrage an das Modell; was er prüft,
        bleibt. BL-621: Ein catch, das einen unerwarteten Fehler verschluckt, ist keine Vorlage; der Reproducer darf
        den Fall ohne Datenbank zeigen, wenn es im Fund um ihn geht. BL-622: Die Aufrufer stehen erst in der Gegenprobe
        eines Funds, zusammen mit dem Auftrag. BL-623: Der Selbsttest des Installers läuft im local kit auf mehrere
        Prozesse verteilt, ohne --lokal wie bisher. BL-625: Ein gemeldeter Fehler, der eine Meldung ohne ihren Text
        verspricht, hält vor dem Lauf an; kommt kein Test zustande, geht der Fehler nicht still verloren.
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import abnahmetest
import frank
import frankfix
import guete
import lmrest
import lmsteuerung
import phpguete
import phpteile
import planer
import pytest
import sweep
import testdatenbank
import wege
from test_bl496_bl500_s47_was_die_laeufe_von_k10_zeigten import (  # noqa: F401
    _schreibe,
    _Sitzung,
    _vorab,
    modell,
)
from test_bl552_s64_spontane_frank_fixes import (  # noqa: F401
    BUCH,
    GEMELDET,
    HARRY,
    MENSCH,
    _frankfix,
    _git,
    _notiz,
    attrappen,
    projekt,
)
from test_bl582_s84a_php_und_mariadb import DATEIEN, MARIADB, PHP, PHP_ORDNER, _projekt

WERKBANK = Path(sweep.__file__).resolve().parent
INSTALLER = WERKBANK.parents[1] / "bash" / "install.sh"
Z = "`" * 3


# --- (1) BL-620: ein alter Test bekommt die Datenbank ----------------------------------------------------------------

ALT = '''"""Kaskade 1, Stufe 2."""
from phpbruecke import PhpFehler, rufe, seite

TITEL = "Einträge"


def test_die_startseite_lädt():
    antwort = seite("/index.php")
    assert antwort.status == 200
    assert f"<h1>{TITEL}</h1>" in antwort.html


def test_formular():
    """Mit Umlaut davor: „ä“."""
    # Kommentar bleibt
    antwort = seite(
        "/neu.php",
        post={"text": "Brötchen"},
    )

    assert antwort.status in (200, 303)


def test_ohne_seite():
    assert rufe("src/logik/zahl.php", "eins") == 1
'''


def test_der_test_bekommt_die_datenbank():
    neu = testdatenbank.mitgeben(ALT, ["test_die_startseite_lädt", "test_formular"])
    assert neu == ALT.replace("import PhpFehler, rufe", "import PhpFehler, datenbank, rufe").replace(
        '''    antwort = seite("/index.php")
    assert antwort.status == 200
    assert f"<h1>{TITEL}</h1>" in antwort.html
''', '''    with datenbank() as db:
        antwort = seite("/index.php", db=db)
        assert antwort.status == 200
        assert f"<h1>{TITEL}</h1>" in antwort.html
''').replace('''    antwort = seite(
        "/neu.php",
        post={"text": "Brötchen"},
    )

    assert antwort.status in (200, 303)
''', '''    with datenbank() as db:
        antwort = seite(
            "/neu.php",
            post={"text": "Brötchen"}, db=db
        )

        assert antwort.status in (200, 303)
'''), "nur db, das with und die Einrückung kommen dazu; test_ohne_seite bleibt"


def test_mit_den_tabellen():
    neu = testdatenbank.mitgeben(ALT, ["test_die_startseite_lädt"], schema=True)
    assert "from phpbruecke import DB, PhpFehler, datenbank, rufe, seite\n" in neu
    assert ('    with datenbank() as db:\n        rufe("src/daten/schema.php", "schema_anlegen", DB, db=db)\n'
            '        antwort = seite("/index.php", db=db)\n') in neu


@pytest.mark.parametrize("quelle, faelle", [
    (ALT, ["test_fehlt"]), (ALT, []), ("def test_a(:\n", ["test_a"]),
    (ALT.replace("from phpbruecke import PhpFehler, rufe, seite", "import phpbruecke"), ["test_formular"]),
    (ALT.replace("rufe, seite\n", "rufe, seite as seite\n"), ["test_formular"]),
    (ALT.replace('seite("/index.php")', 'seite("/index.php", db=None)'), ["test_die_startseite_lädt"]),
    (ALT.replace('seite("/index.php")', 'seite("/index.php")\n    db = 1'), ["test_die_startseite_lädt"]),
    (ALT.replace('seite("/index.php")', 'seite("/index.php")\n    text = """a\nb"""'), ["test_die_startseite_lädt"]),
    ("from phpbruecke import seite\n\n\ndef test_a(): seite('/index.php')\n", ["test_a"]),
])
def test_was_nicht_sicher_geht_laesst_es(quelle, faelle):
    assert testdatenbank.mitgeben(quelle, faelle) is None


def test_die_marke_ist_der_satz_der_bruecke():
    spec = importlib.util.spec_from_file_location("bruecke_s89", PHP_ORDNER / "phpbruecke.py")
    bruecke = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bruecke)
    assert bruecke.OHNE_DB_HINWEIS.startswith(testdatenbank.MARKE)


def test_woran_ein_fall_scheitert():
    ausgabe = ("=== FAILURES ===\n____ test_a ____\ntests/x.py:3: in test_a\nE   PhpFehler: PDOException: keine — Der "
               "Test gab kein db= mit: Ein Test, der …\n____ test_ab ____\nE   assert 1 == 2\n"
               "=== short test summary ===\nFAILED tests/x.py::test_c - Der Test gab kein db= mit\n")
    assert testdatenbank.fehlt(ausgabe, "test_a") is True
    assert testdatenbank.fehlt(ausgabe, "test_ab") is False, "der Name ganz"
    assert testdatenbank.fehlt(ausgabe, "test_c") is None, "ohne eigenen Abschnitt weiß es nichts"


INDEX_ALT = "<?php\ndeclare(strict_types=1);\n?>\n<!doctype html>\n<h1>Einträge</h1>\n<p>Noch keine Einträge.</p>\n"
INDEX_NEU = """<?php
declare(strict_types=1);

require_once __DIR__ . '/daten/verbindung.php';
require_once __DIR__ . '/daten/buchungen.php';

$liste = buchungen(verbindung());
?>
<!doctype html>
<h1>Einträge</h1>
<p><?= $liste === [] ? 'Noch keine Einträge.' : count($liste) . ' Einträge' ?></p>
"""
INDEX_FALSCH = INDEX_NEU.replace("<h1>Einträge</h1>", "<h1>Liste</h1>")
K1_TEST = '''from phpbruecke import seite


def test_die_startseite_lädt():
    antwort = seite("/index.php")
    assert antwort.status == 200
    assert "<h1>Einträge</h1>" in antwort.html


def test_der_satz_zur_leeren_liste():
    assert "Noch keine Einträge." in seite("/index.php").html
'''


@pytest.fixture
def php(git_repo, monkeypatch, tmp_path):
    """Ein Projekt in PHP nach Kaskade 1: Die Startseite kennt noch keine Datenbank, ihr Test auch nicht."""
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path / "notizen"))
    daten = {k: v for k, v in DATEIEN.items() if k.startswith("src/daten/")}
    _projekt(git_repo, {**daten, "src/index.php": INDEX_ALT, "tests/test_k1_stufe2.py": K1_TEST,
                        "pyproject.toml": '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n'})
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-qm", "kaskade 1"], check=True)
    rumpf = "## Lage\n\n- Die Startseite zeigt die Einträge aus der Datenbank.\n"
    return {"plan": "plans/team-kaskade-2-x.md", "pfad": "plans/team-kaskade-2-x/auftrag.md", "text": rumpf,
            "rumpf": rumpf, "sprache": planer.wege.sprache("php"), "dateien": [],
            "kopf": {"Plan": "Kaskade 2 — X", "Typ": "Bau", "Auftrag": "Neu.", "Vorbild": "keins"}}


def _seite(code):
    return f"**Umsetzung:** die Liste.\n\n{Z}php\n{code}{Z}\n"


def _stufe():
    return {"nr": 1, "titel": "Startseite", "datei": "src/index.php", "neu": False, "funktionen": [], "inhalt": "x."}


@MARIADB
def test_die_seite_bleibt_und_der_test_bekommt_die_datenbank(git_repo, php, modell):  # noqa: F811
    """Wie im Feld: Die Startseite liest neu aus der Datenbank, der Test aus Kaskade 1 gibt keine mit."""
    a, schnitt, texte = php, [_stufe()], [_seite(INDEX_NEU)]
    assert _vorab(git_repo, a, schnitt, texte) == (0, "")
    assert modell.anfragen == [] and texte == [_seite(INDEX_NEU)], "das Modell ändert die Seite nicht mehr"
    assert schnitt[0]["bestand"] == ["tests/test_k1_stufe2.py"]
    plan = (git_repo / a["plan"]).read_text(encoding="utf-8")
    assert "\nbestand: tests/test_k1_stufe2.py\n" in plan, "bau übernimmt die Fassung mit der Stufe"
    neu = (git_repo / "plans/team-kaskade-2-x/stufe-1/tests/test_k1_stufe2.py").read_text(encoding="utf-8")
    assert neu.count("with datenbank() as db:") == 2 and neu.count("db=db") == 2
    assert 'assert "<h1>Einträge</h1>" in antwort.html' in neu
    assert (git_repo / "tests/test_k1_stufe2.py").read_text(encoding="utf-8") == K1_TEST, "der Baum bleibt, wie er ist"
    # mit derselben Fassung ist auch die Prüfung vor dem Abnahmetest der Stufe grün, ohne Anfrage
    angepasst = {"tests/test_k1_stufe2.py": neu}
    assert planer.bestand_pruefen(git_repo, a, "http://x", git_repo / "notizen", schnitt, texte, schnitt[0],
                                  angepasst) == (0, "")


@MARIADB
def test_auch_die_pruefung_je_stufe_gibt_sie_mit(git_repo, php, modell):  # noqa: F811
    s, angepasst = _stufe(), {}
    code, satz = planer.bestand_pruefen(git_repo, php, "http://x", git_repo / "notizen", [s], [_seite(INDEX_NEU)], s,
                                        angepasst)
    assert (code, modell.anfragen) == (0, []) and list(angepasst) == ["tests/test_k1_stufe2.py"]
    assert satz == ("Stufe 1 braucht jetzt die Datenbank: Das Kit gibt sie tests/test_k1_stufe2.py mit (with "
                    "datenbank() as db:, db=db); was der Test prüft, bleibt (Kit-BL-620)")


@MARIADB
def test_was_auch_mit_datenbank_rot_ist_bleibt_ein_fehler_der_seite(git_repo, php, modell):  # noqa: F811
    """Das Modell sieht dann den wahren Grund und nie den Satz, dass die Datenbank fehlt: Auf ihn hin schrieb es das
    catch, das den Fehler verschluckt."""
    a, schnitt, texte = php, [_stufe()], [_seite(INDEX_FALSCH)]
    modell.antworten = [_seite(INDEX_NEU)]
    assert _vorab(git_repo, a, schnitt, texte) == (0, "")
    anfrage, = modell.anfragen
    fehler = anfrage.split("=== FEHLER ===")[1]
    assert "test_die_startseite_lädt" in fehler and "<h1>Liste</h1>" in fehler
    assert "test_der_satz_zur_leeren_liste" not in fehler and testdatenbank.MARKE not in fehler
    assert texte[0].strip() == _seite(INDEX_NEU).strip() and schnitt[0]["bestand"] == ["tests/test_k1_stufe2.py"]


@MARIADB
def test_ein_test_der_mit_datenbank_schon_vorher_rot_ist_bleibt_wie_er_ist(git_repo, php):
    """Mit db= wäre er schon vor der Stufe rot: Dann ist die Fassung nicht derselbe Test."""
    _schreibe(git_repo, "tests/test_k1_stufe2.py", K1_TEST.replace(
        "antwort.status == 200", "antwort.status == 200 and len(antwort.html) < 100"))
    lang = "<?= getenv('DB_DSN') ? str_repeat('x', 200) : '' ?><h1>"
    _schreibe(git_repo, "src/index.php", INDEX_ALT.replace("<h1>", lang))
    s, angepasst = _stufe(), {}
    stufen = [("src/index.php", INDEX_NEU, False)]
    gruen, ausgabe = planer.selbstpruefung.tests_gruen(git_repo, stufen, ["tests/test_k1_stufe2.py"], angepasst)
    assert not gruen
    faelle = {"tests/test_k1_stufe2.py": ["test_die_startseite_lädt"]}
    assert planer.datenbank_mitgeben(git_repo, php, s, stufen, faelle, ausgabe, angepasst) == []
    assert angepasst == {} and "bestand" not in s


# --- (2) BL-621: ein catch, das einen Fehler verschluckt -------------------------------------------------------------

SEITE = """<?php
declare(strict_types=1);

require_once __DIR__ . '/daten/verbindung.php';
require_once __DIR__ . '/daten/buchungen.php';

try {{
    $liste = buchungen(verbindung());
}} catch ({arten}) {{
{block}
}}
?>
<!doctype html>
<h1>Einträge</h1>
<p><?= count($liste) ?> Einträge</p>
"""


@PHP
@pytest.mark.parametrize("arten, block, still", [
    ("PDOException", "    $liste = [];", True), ("\\PDOException $e", "    $liste = [];\n    $summe = 0;", True),
    ("Throwable", "", True), ("InvalidArgumentException | PDOException $e", "    $liste = [];", True),
    ("Exception $e", "    $liste = [];", True), ("RuntimeException $e", "    // nichts zu tun\n    $liste = [];", True),
    ("DomainException $e", "    $liste = [];", False), ("PDOException $e", "    throw $e;", False),
    ("PDOException $e", "    http_response_code(503);\n    $liste = [];", False),
    ("PDOException $e", "    $fehler = 'Die Datenbank ist nicht erreichbar.';\n    $liste = [];", False),
    ("PDOException $e", "    error_log((string) $e);\n    $liste = [];", False),
    ("PDOException $e", "    $liste = [];\n    ?>\n<p>Die Datenbank ist nicht erreichbar.</p>\n<?php", False),
    ("PDOException $e", "    echo $e->getMessage();\n    exit(1);", False),
    ("PDOException $e", "    $fehler = $e;\n    $liste = [];", False),
    ("PDOException $e", "    $liste = [];\n    $db_fehler = true;", True),
])
def test_ein_catch_das_den_fehler_verschluckt(arten, block, still):
    code = SEITE.format(arten=arten, block=block)
    assert phpteile.syntaxfehler(code) is None, code
    assert [zeile for zeile, _ in phpteile.stille_faenge(code)] == ([9] if still else [])
    seite = planer._fuer(wege.sprache("php"), {"datei": "src/index.php"})
    if still:
        with pytest.raises(planer.NichtInForm, match=r"Zeile 9 des Codes: catch \(.+\) macht still weiter; ist die "
                                                     r"Datenbank nicht erreichbar, .* \(Kit-BL-621\)"):
            planer.vorlage_lesen(_seite(code), False, seite)
    else:
        assert planer.vorlage_lesen(_seite(code), False, seite)
    regeln = [regel for *_, regel, _ in phpguete.befunde(code)]
    assert ("PHP11" in regeln or "PHP04" in regeln) is still and regeln.count("PHP11") + regeln.count("PHP04") <= 1


@PHP
def test_ohne_datenbank_im_block_ist_eine_exception_erwartet():
    """new DateTimeImmutable wirft bei einem falschen Datum eine Exception; return false ist dann richtig."""
    code = ("<?php\ndeclare(strict_types=1);\n\nfunction datum_ok(string $text): bool\n{\n    try {\n"
            "        new DateTimeImmutable($text);\n    } catch (Exception) {\n        return false;\n    }\n"
            "    return true;\n}\n")
    assert phpteile.stille_faenge(code) == []
    assert phpteile.stille_faenge(code.replace("new DateTimeImmutable($text)", "$db->query($text)")) == [
        (8, ["Exception"])]


@PHP
@pytest.mark.parametrize("vorher, im_block, zeigt, still", [
    ("", "$db_fehler = true;", "$db_fehler === true", False), ("$da = true;\n", "$da = false;", "!$da", False),
    ("", "$db_fehler = true;", "$liste === []", True), ("", "$da = false;", "!$da", True),
    ("", "$liste=null;", "$liste === null", False), ("", "$liste = null;", "$liste === []", True)])
def test_ein_merker_den_die_seite_zeigt(vorher, im_block, zeigt, still):
    """So behob Frank den Fehler in der Probe; ein Merker, den niemand liest, sagt niemandem etwas."""
    code = SEITE.format(arten="PDOException", block=f"    $liste = [];\n    {im_block}")
    code = code.replace("try {\n", f"{vorher}try {{\n")
    code += f"<?php if ({zeigt}): ?>\n<p>Die Datenbank ist nicht erreichbar.</p>\n<?php endif; ?>\n"
    assert phpteile.syntaxfehler(code) is None, code
    assert bool(phpteile.stille_faenge(code)) is still


@PHP
def test_der_innere_block_zaehlt_fuer_sich():
    code = ("<?php\ntry {\n    try {\n        $db = verbindung();\n    } catch (PDOException) {\n        $db = null;\n"
            "    }\n} catch (Throwable $e) {\n    throw $e;\n} finally {\n    $x = 1;\n}\n")
    assert phpteile.stille_faenge(code) == [(5, ["PDOException"])]
    satz = "catch (PDOException) macht still weiter: wirf den Fehler weiter oder sag dem Menschen, was nicht geht"
    assert (5, 7, "PHP11", satz) in phpguete.befunde(code)


@PHP
def test_die_mindestqualitaet_meldet_nur_ein_neues(tmp_path):
    """Bau und Frank bringen keines hinein; eines, das schon da ist, hält sie nicht auf (guete.neue)."""
    php, still = wege.sprache("php"), SEITE.format(arten="PDOException", block="    $liste = [];")
    _schreibe(tmp_path, "src/index.php", still)
    ohne = still.replace("try {\n    ", "").replace("\n} catch (PDOException) {\n    $liste = [];\n}", "")
    neu, hinweis = guete.neue(php, tmp_path, "src/index.php", ohne.encode())
    assert [b.code for b in neu] == ["PHP11"] and hinweis == ""
    _schreibe(tmp_path, "src/index.php", still.replace("Einträge</h1>", "Liste</h1>"))
    assert guete.neue(php, tmp_path, "src/index.php", still.encode()) == ([], "")


# --- (3) BL-621: der Reproducer zeigt den Fall ohne Datenbank --------------------------------------------------------

def test_der_reproducer_darf_ohne_datenbank():
    assert frank.OHNE_DATENBANK in abnahmetest.REGELN_PHP, "der Abnahmetest prüft ihn weiter nicht"
    assert frank.OHNE_DATENBANK not in frank.TESTSCHREIBER_PHP
    assert frank.FUND_OHNE_DATENBANK in frank.TESTSCHREIBER_PHP
    assert abnahmetest.REGELN_PHP.replace(frank.OHNE_DATENBANK, frank.FUND_OHNE_DATENBANK) in frank.TESTSCHREIBER_PHP


# --- (4) BL-622: ein Fund wird mit den Aufrufern und dem Auftrag gegengeprüft ----------------------------------------

PLAN = "plans/team-kaskade-2-mengen.md"
PLANTEXT = """# Kaskade 2 — Mengen

---

## Schnittstelle

- `src/menge.py`: `menge_aus_text(text)` gibt die Zahl zurück, auch 0.
- `src/pruefung.py`: `pruefe(text)` lehnt 0 ab, `ValueError` mit „Null Stück kauft niemand“.
- `src/anderes.py`: hat damit nichts zu tun.

## Stufe 1 — Mengen
"""
MENGE = "def menge_aus_text(text):\n    return int(text)\n"
PRUEFUNG = ("import menge\n\n\ndef pruefe(text):\n    zahl = menge.menge_aus_text(text)\n    if zahl == 0:\n"
            "        raise ValueError('Null Stück kauft niemand')\n    return zahl\n")
FUND = ("### `menge`: menge_aus_text lässt die 0 durch\n- **Schweregrad**: hoch\n- **Reproschritte**:\n"
        "  1. `menge_aus_text('0')` aufrufen\n- **Erwartung**: Zusicherung \"Null ist keine Menge\": ValueError\n"
        "- **Realität**: 0\n")
NICHT = "GILT NICHT: `pruefe` lehnt die 0 ab, so steht es im Auftrag."
DOCH = "**GILT:** Wer 0 eintippt, sieht einen Kauf über null Stück."


@pytest.fixture
def mengen(git_repo, monkeypatch, tmp_path):
    """Ein Projekt, in dem src/pruefung.py die Datei der Naht benutzt; liefert (repo, prüfe, anfragen, antworten)."""
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path / "notizen"))
    for name, inhalt in {"src/menge.py": "", "src/pruefung.py": PRUEFUNG, "plans/beutebuch.md": "# Beutebuch\n",
                         PLAN: PLANTEXT}.items():
        _schreibe(git_repo, name, inhalt)

    def git(*args):
        return subprocess.run(["git", "-C", str(git_repo), *args], check=True, capture_output=True, text=True).stdout
    git("add", "-A")
    git("commit", "-qm", "vorher")
    _schreibe(git_repo, "src/menge.py", MENGE)
    git("commit", "-qam", "stufe 1")
    anfragen, antworten = [], []

    def auftrag(url, name, text, max_tokens=0, denkstufe=""):
        anfragen.append((text, denkstufe))
        antwort = antworten.pop(0)
        if isinstance(antwort, Exception):
            raise antwort
        return type("Erg", (), {"text": antwort, "einlesen_s": 1.0, "erzeugen_s": 2.0, "prompt_token": 100,
                                "ausgabe_token": 50, "denk_token": 10})()
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    monkeypatch.setattr(frank, "auftrag_anlegen", lambda *_: (0, ""))

    def pruefe(*texte, rolle="harry", geaendert=("src/menge.py",)):
        antworten[:] = texte
        von, stand = git("rev-parse", "HEAD~1").strip(), git("rev-parse", "HEAD").strip()
        return sweep.pruefe_punkt(git_repo, rolle, PLAN, 1, "menge.menge_aus_text: gibt die Zahl zurück.", ([], []),
                                  von, stand, list(geaendert))
    return git_repo, pruefe, anfragen, tmp_path / "notizen"


def _zeilen(notizen):
    return [json.loads(z) for z in (notizen / "protokoll.jsonl").read_text(encoding="utf-8").splitlines()]


def test_die_aufrufer_kosten_nur_etwas_wenn_es_einen_fund_gibt(mengen):
    _, pruefe, anfragen, notizen = mengen
    assert pruefe("KEIN FUND") == ("ohne", "geprüft, ohne Befund")
    (text, _), = anfragen
    assert "=== DATEIEN ===" in text and "WER DIESE DATEIEN BENUTZT" not in text and "src/pruefung.py" not in text
    assert [z["quelle"] for z in _zeilen(notizen)] == [f"{PLAN}#punkt-1"]


def test_ein_fund_den_der_aufrufer_abfaengt_ist_keiner(mengen):
    repo, pruefe, anfragen, notizen = mengen
    zeile = ("geprüft, ohne Befund; „`menge`: menge_aus_text lässt die 0 durch“ gilt nicht: `pruefe` lehnt die 0 ab, "
             "so steht es im Auftrag.")
    assert pruefe(FUND, NICHT) == ("ohne", zeile)
    (_, _), (text, stufe) = anfragen
    assert stufe == sweep.GEGENPROBE_DENKSTUFE and text.startswith("Du prüfst einen Fund aus einem Python-Projekt")
    teile = ["=== DER FUND ===", "=== DATEIEN DER NAHT ===", "=== WER DIESE DATEIEN BENUTZT ===",
             "=== WAS DER AUFTRAG DAZU SAGT ==="]
    assert [text.index(x) for x in teile] == sorted(text.index(x) for x in teile)
    fund, naht, rufer, auftrag = (text.split(a)[1].split(b)[0] for a, b in zip(teile, [*teile[1:], "\0"]))
    assert "menge_aus_text('0')" in fund and "--- src/menge.py ---" in naht and "--- src/pruefung.py ---" in rufer
    assert "gibt die Zahl zurück, auch 0" in auftrag and "lehnt 0 ab" in auftrag and "anderes" not in auftrag
    assert [(z["quelle"], z["ergebnis"]) for z in _zeilen(notizen)] == [
        (f"{PLAN}#punkt-1", "ok"), (f"{PLAN}#punkt-1-gegenprobe", "ok")]
    assert (repo / "plans/beutebuch.md").read_text(encoding="utf-8") == "# Beutebuch\n", "nichts im Beutebuch"
    notiz = (notizen / "harry" / "gilt-nicht" / "team-kaskade-2-mengen-punkt-1.md").read_text(encoding="utf-8")
    assert "Grund: `pruefe` lehnt die 0 ab" in notiz and FUND.strip() in notiz, "nachlesen lässt es sich"
    assert not list((notizen / "harry").glob("*.md")), "keine Vermutung, über die der Mensch entscheiden soll"


def test_ein_echter_fund_sagt_was_der_mensch_merkt(mengen):
    repo, pruefe, _, _ = mengen
    assert pruefe(FUND, DOCH, rolle="marv") == ("fund", "Fund HM-1")
    buch = (repo / "plans/beutebuch.md").read_text(encoding="utf-8")
    assert "am Programm: Wer 0 eintippt, sieht einen Kauf über null Stück." in buch


@pytest.mark.parametrize("antwort, ergebnis", [
    ("Das ist schwer zu sagen.", "fehler"), ("GILT: a.\nGILT NICHT: b.", "fehler"),
    (lmrest.AntwortUnbrauchbar("leere Antwort"), "fehler")])
def test_ohne_klare_antwort_gilt_der_fund(mengen, antwort, ergebnis):
    repo, pruefe, _, notizen = mengen
    assert pruefe(FUND, antwort) == ("fund", "Fund HM-1"), "wie bisher entscheidet der Test"
    assert "am Programm" not in (repo / "plans/beutebuch.md").read_text(encoding="utf-8")
    assert _zeilen(notizen)[-1]["ergebnis"] == ergebnis


def test_ohne_aufrufer_und_auftrag_keine_gegenprobe(mengen):
    repo, pruefe, anfragen, _ = mengen
    (repo / "src/pruefung.py").unlink()
    (repo / PLAN).unlink()
    assert pruefe(FUND) == ("fund", "Fund HM-1") and len(anfragen) == 1


@pytest.mark.parametrize("text, urteil", [
    ("GILT: a", (True, "a")), ("gilt: a", None), ("Kurz gedacht.\n**GILT NICHT:** b *c*", (False, "b *c*")),
    ("`GILT NICHT: b`", (False, "b")), ("**GILT: b**", (True, "b")), ("**GILT**: `f`", (True, "`f`")),
    ("GILT NICHT: `f` fängt es", (False, "`f` fängt es")), ("`GILT NICHT: Das fängt `f``", (False, "Das fängt `f`")),
    ("GILT\nweil", None), ("", None), ("GILT: a\r\nGILT: b", (True, "b"))])
def test_die_antwort_der_gegenprobe(text, urteil):
    assert sweep.gegenprobe_lesen(text) == urteil


# --- (5) BL-623: der Selbsttest auf mehrere Prozesse verteilt --------------------------------------------------------

XDIST = pytest.mark.skipif(importlib.util.find_spec("xdist") is None, reason="pytest-xdist fehlt")
BASH = pytest.mark.skipif(shutil.which("bash") is None or not INSTALLER.is_file(), reason="nur im Kit, mit bash")
PLUGIN = WERKBANK / "pytest_plugin"


def _funktionen(*namen):
    """Die Funktionen des Installers, jede von ihrer Zeile <name>() { bis zur Zeile }."""
    zeilen, raus = INSTALLER.read_text(encoding="utf-8").split("\n"), []
    for name in namen:
        start = next(i for i, z in enumerate(zeilen) if z.startswith(f"{name}() {{"))
        ende = next(i for i in range(start, len(zeilen)) if zeilen[i] == "}")
        raus.append("\n".join(zeilen[start:ende + 1]))
    return "\n".join(raus)


def _bash(ziel, rumpf, umgebung=None):
    """rumpf mit den Funktionen des Installers für den Selbsttest, wie dort unter set -euo pipefail."""
    skript = (f"set -euo pipefail\nZIEL={str(ziel)!r}\nKIT={str(ziel / 'kit')!r}\n" + _funktionen(
        "pytest_mitschnitt", "werkbank_mitschnitt", "suite_mitschnitt", "nochmal_einzeln", "verteilt_ordner",
        "verteilt_schalter", "verteilt_satz") + "\n" + rumpf)
    r = subprocess.run(["bash", "-c", skript], check=False, capture_output=True, text=True, encoding="utf-8", cwd=ziel,
                       env={**{k: v for k, v in os.environ.items() if not k.startswith("PYTEST")}, **(umgebung or {})})
    assert r.stderr == "", r.stderr
    return r


@pytest.fixture
def installiert(tmp_path):
    """Ein Projekt mit zwei Suiten: team/tests mit einer conftest.py wie im Kit (_QUOTE) und team/werkbank/tests."""
    conftest = """
        import os
        _QUOTE = {"gelaufen": 0, "namen": set(), "je": {}}

        def pytest_runtest_logreport(report):
            if report.when == "call" and os.environ.get("PYTEST_XDIST_WORKER"):
                _QUOTE["namen"].add(report.nodeid.split("::")[-1])
                _QUOTE["je"].setdefault("alle", set()).add(report.nodeid)

        def pytest_terminal_summary(terminalreporter):
            terminalreporter.write_line("NAMEN " + " ".join(sorted(_QUOTE["namen"])))
            terminalreporter.write_line(f"JE {sum(len(v) for v in _QUOTE['je'].values())}")
    """
    _schreibe(tmp_path, "team/tests/conftest.py", textwrap.dedent(conftest))
    for i in range(3):
        _schreibe(tmp_path, f"team/tests/test_t{i}.py",
                  f"import os\n\n\ndef test_t{i}(tmp_path):\n    assert 'pytest_plugin' not in os.environ.get("
                  "'PYTHONPATH', '')\n")
        _schreibe(tmp_path, f"team/werkbank/tests/test_w{i}.py", f"def test_w{i}():\n    pass\n")
    for datei in PLUGIN.glob("*.py"):
        _schreibe(tmp_path, f"team/werkbank/pytest_plugin/{datei.name}", datei.read_text(encoding="utf-8"))
    return tmp_path


@BASH
def test_ohne_lokal_kommt_das_plugin_aus_dem_kit(installiert):
    """Welle S99 (Kit-BL-685), das Cloud-Team: Seine Suite lief bis dahin einer nach dem anderen, drei Minuten statt
    einer halben. Das Projekt bekommt dafür keine Datei dazu; ohne das Plugin im Kit derselbe Aufruf wie vorher."""
    shutil.rmtree(installiert / "team" / "werkbank")
    r = _bash(installiert, "pytest_mitschnitt \"$ZIEL/log\" printf '%s '", {"PYTHONPATH": "/x"})
    assert r.stdout.endswith("      -q team/tests ") and "einer nach dem anderen" in r.stdout, r.stdout
    assert (installiert / "log").read_text(encoding="utf-8") == "-q team/tests "
    kit = installiert / "kit" / "geteilt" / "werkbank" / "pytest_plugin"
    shutil.copytree(PLUGIN, kit, ignore=shutil.ignore_patterns("__pycache__"))
    assert _bash(installiert, "verteilt_ordner").stdout == str(kit)


@BASH
@XDIST
def test_die_langen_dateien_laufen_zuerst(tmp_path):
    """Kit-BL-685: pytest-xdist reiht nach der Zahl der Tests; die Datei mit einer echten App hat wenige und käme sonst
    zuletzt dran. Zwei Prozesse, je zwei Dateien zu Beginn: Die lange ist die erste von allen."""
    for i in range(6):
        _schreibe(tmp_path, f"test_k{i}.py", "import time\n\n\n" + "".join(
            f"def test_{j}():\n    time.sleep(0.05)\n\n\n" for j in range(4)))
    _schreibe(tmp_path, "test_z.py", "MIT_FLUTTER = lambda f: f\n\n\n@MIT_FLUTTER\ndef test_app():\n    pass\n")
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-p", "kit_verteilt", "-n", "2",
                        "--dist", "loadfile", "-v", "test_z.py", *[f"test_k{i}.py" for i in range(6)]], cwd=tmp_path,
                       env={**{k: v for k, v in os.environ.items() if not k.startswith("PYTEST")},
                            "PYTHONPATH": str(PLUGIN)}, capture_output=True, text=True, encoding="utf-8", check=False)
    zeilen = [z.split("::")[0].split()[-1] for z in r.stdout.split("\n") if "PASSED" in z]
    assert len(zeilen) == 25 and "test_z.py" in zeilen[:2], r.stdout[-3000:]


@BASH
def test_wann_er_sich_verteilt(installiert, tmp_path):
    """Nur mit dem Plugin, mit pytest als Modul, mit xdist und mit mindestens vier Kernen; höchstens acht Prozesse."""
    def schalter(kerne, *aufruf, xdist=True, ordner=PLUGIN):
        falsch = tmp_path / f"py{kerne}{xdist}"
        falsch.write_text(f"#!/bin/sh\nexec {sys.executable} -c \"import os, sys, types\n"
                          f"os.cpu_count = lambda: {kerne}\nsys.modules['xdist'] = "
                          f"{'types.ModuleType(chr(120))' if xdist else None}\nexec(sys.argv[1])\" \"$2\"\n")
        falsch.chmod(0o755)
        aufruf = aufruf or (str(falsch), "-m", "pytest")
        return _bash(installiert, f"verteilt_schalter {str(ordner)!r} {' '.join(aufruf)} 2>/dev/null; echo \" Exit $?\""
                     ).stdout.strip()
    mit = "-p kit_verteilt -n {} --dist loadfile -o tmp_path_retention_policy=failed Exit 0"
    assert schalter(16) == mit.format(8) and schalter(64) == mit.format(8) and schalter(4) == mit.format(2)
    assert schalter(3) == schalter(1) == schalter(16, xdist=False) == "Exit 0"
    assert schalter(16, "pytest") == schalter(16, ordner=tmp_path) == "Exit 0"


@BASH
@XDIST
@pytest.mark.skipif((os.cpu_count() or 1) < 4, reason="unter vier Kernen verteilt sich nichts")
def test_beide_suiten_laufen_verteilt_und_zaehlen_richtig(installiert):
    r = _bash(installiert, f"pytest_mitschnitt \"$ZIEL/kit.log\" {sys.executable} -m pytest -p no:cacheprovider\n"
                           f"werkbank_mitschnitt \"$ZIEL/wb.log\" {sys.executable} -m pytest -p no:cacheprovider\n")
    assert r.returncode == 0, r.stdout
    assert r.stdout.startswith("  · Die Tests des Kits laufen auf mehrere Prozesse verteilt, ein paar Minuten.\n")
    kit, wb = ((installiert / n).read_text(encoding="utf-8") for n in ("kit.log", "wb.log"))
    assert "3 passed" in kit and "3 passed" in wb, kit + wb
    assert "NAMEN test_t0 test_t1 test_t2\n" in kit and "JE 3\n" in kit, "die Zähler aller Prozesse zusammen"


@BASH
@XDIST
@pytest.mark.skipif((os.cpu_count() or 1) < 4, reason="unter vier Kernen verteilt sich nichts")
def test_ein_roter_test_bleibt_rot(installiert):
    _schreibe(installiert, "team/tests/test_t1.py", "def test_t1():\n    assert 1 == 2\n")
    r = _bash(installiert, f"if pytest_mitschnitt \"$ZIEL/log\" {sys.executable} -m pytest -p no:cacheprovider; then "
                           "echo GRUEN; else echo ROT; fi")
    log = (installiert / "log").read_text(encoding="utf-8")
    assert r.stdout.endswith("ROT\n") and "1 failed, 2 passed" in log
    assert log.rstrip().split("\n")[-1].startswith("1 failed in "), "die zweite Runde"
    assert "noch einmal allein: team/tests/test_t1.py\n" in r.stdout and "Allein grün" not in r.stdout


@BASH
@XDIST
@pytest.mark.skipif((os.cpu_count() or 1) < 4, reason="unter vier Kernen verteilt sich nichts")
def test_was_nur_unter_last_rot_war_zaehlt_allein(installiert):
    _schreibe(installiert, "team/tests/test_t1.py",
              "import os\n\n\ndef test_t1():\n    assert 'PYTEST_XDIST_WORKER' not in os.environ\n")
    r = _bash(installiert, f"if pytest_mitschnitt \"$ZIEL/log\" {sys.executable} -m pytest -p no:cacheprovider; then "
                           "echo GRUEN; else echo ROT; fi")
    assert r.stdout.endswith("  · Allein grün; das zählt.\nGRUEN\n"), r.stdout
    assert "  · Rot, während mehrere Prozesse zugleich liefen; noch einmal allein: team/tests/test_t1.py\n" in r.stdout


@BASH
@pytest.mark.parametrize("code, rote, noch_einmal", [(1, 5, True), (1, 6, False), (2, 1, False), (1, 0, False),
                                                     (0, 0, False)])
def test_wann_es_die_zweite_runde_gibt(installiert, tmp_path, code, rote, noch_einmal):
    """Nur bei roten Tests (Exit 1), nicht nach Strg+C (2), und nur für höchstens fünf Dateien."""
    zeilen = "".join(f"FAILED team/tests/test_t{i}.py::test_x[a b - c] - Error: d.py::e\\n" for i in range(rote))
    falsch = tmp_path / "py"
    falsch.write_text("#!/bin/sh\ncase \"$*\" in -c*) echo 4;; "
                      f"*kit_verteilt*) printf '{zeilen}'; exit {code};; *) echo \"zweite Runde: $*\";; esac\n")
    falsch.chmod(0o755)
    r = _bash(installiert, f"if suite_mitschnitt \"$ZIEL/log\" team/tests {falsch} -m pytest; then echo GRUEN; else "
                           "echo ROT $?; fi")
    assert ("noch einmal allein" in r.stdout) is noch_einmal, r.stdout
    dateien = " ".join(f"team/tests/test_t{i}.py" for i in range(rote))
    assert (f"zweite Runde: -m pytest -q {dateien}\n" in r.stdout) is noch_einmal, r.stdout
    assert r.stdout.endswith("GRUEN\n" if noch_einmal or code == 0 else f"ROT {code}\n"), r.stdout


@BASH
def test_ohne_xdist_sagt_er_was_schneller_waere(installiert, tmp_path):
    falsch = tmp_path / "py"
    falsch.write_text("#!/bin/sh\ncase \"$1\" in -c) exit 1;; esac\necho \"$@\"\n")
    falsch.chmod(0o755)
    r = _bash(installiert, f"pytest_mitschnitt \"$ZIEL/log\" {falsch} -m pytest")
    assert r.stdout == ("  · Die Tests des Kits laufen einer nach dem anderen; schneller mit pytest-xdist (Debian: "
                        "python3-pytest-xdist).\n      -m pytest -q team/tests\n")


def test_der_installer_bringt_das_plugin_mit():
    assert (PLUGIN / "kit_verteilt.py").is_file() and [p.name for p in PLUGIN.glob("*.py")] == ["kit_verteilt.py"]
    if INSTALLER.is_file():
        assert '"$KIT"/geteilt/werkbank/pytest_plugin/*.py' in INSTALLER.read_text(encoding="utf-8")
        ps1 = (WERKBANK.parents[1] / "pwsh" / "install.ps1").read_text(encoding="utf-8-sig")
        assert "pytest_plugin" in ps1


# --- (5) BL-625: ein gemeldeter Fehler ist genau genug beschrieben, und er geht nicht still verloren ------------------

def _block(erwartung):
    return MENSCH.replace("Die Hilfe von `--datenbank` nennt data/liga.db", erwartung)


@pytest.mark.parametrize("erwartung, stelle", [
    ("Die Seite antwortet mit 422 und einer Meldung zum Betrag, gespeichert wird nichts.", "einer Meldung"),
    ("Exit 2 und eine kurze, klare Fehlermeldung", "eine kurze, klare Fehlermeldung"),
    ("Exit 2 und eine\n  Fehlermeldung auf stderr", "eine Fehlermeldung"),
    ("`main(['x'])` endet mit einem Hinweis", "einem Hinweis"),
    ("422 und eine Meldung „Der Betrag ist zu groß.“", ""),
    ('422 und eine Meldung "Der Betrag ist zu groß."', ""),
    ("422 und eine Meldung `Der Betrag ist zu groß.`", ""),
    ("`main(['x'])` endet mit einer Meldung `ValueError`", "einer Meldung"),
    ('`main(["x y"])` und `php src/x.php` enden mit einer Meldung', "einer Meldung"),
    ("Es erscheint keine Meldung, und die Liste bleibt stehen", ""),
    ("`zahl_aus_text('1.234,5')` liefert 123450", ""),
])
def test_eine_meldung_nur_mit_ihrem_text(erwartung, stelle):
    assert frankfix.ohne_text(_block(erwartung)) == stelle


def test_was_nur_die_zusicherung_oder_die_realitaet_sagt_zaehlt_nicht():
    block = _block("Exit 2").replace("die Hilfe nennt data/liga.db", "zu groß ist eine Meldung").replace(
        "Sie nennt liga.db", "Es steht eine Meldung da, sie nennt liga.db")
    assert block.count("eine Meldung") == 2 and frankfix.ohne_text(block) == ""
    block = _block("Exit 2 und eine Meldung").replace("Sie nennt liga.db", "Es steht „Kein Betrag“ da, liga.db")
    assert "„Kein Betrag“" in block and frankfix.ohne_text(block) == "eine Meldung", "der Text der Realität gilt nicht"


GRUND = ("die Erwartung verspricht „einer Meldung“, nennt aber ihren Text nicht; so entsteht kein Test. Schreib den "
         "Text in „…“ dazu, etwa „Der Betrag ist zu groß.“, committe und sag ihn dem Menschen (Kit-BL-625)")


def test_ohne_den_text_haelt_es_vor_dem_lauf_an(projekt, attrappen, capsys):  # noqa: F811
    inhalt = f"Gemeldet: {GEMELDET}\n{_block('Exit 2 und einer Meldung')}"
    _frankfix(projekt, inhalt)
    assert frankfix.vorpruefung(projekt) == f"Fehler 1 (Die Hilfe nennt den alten Ort): {GRUND}"
    assert frankfix.main([], projekt) == frankfix.EXIT_FALSCH
    assert GRUND in capsys.readouterr().err and attrappen["anlegen"] == []
    assert (projekt / frankfix.pfad()).read_text(encoding="utf-8") == inhalt, "die Datei bleibt"


def test_eine_vermutung_haelt_nur_mit_dem_block_des_beraters_an(projekt, attrappen):  # noqa: F811
    _notiz(text=HARRY.replace("Die Hilfe nennt data/liga.db", "Exit 2 und einer Meldung"))
    aus = "Aus: harry/team-kaskade-3-daten-punkt-1.md\n"
    _frankfix(projekt, aus)
    assert frankfix.vorpruefung(projekt) == "", "Harrys eigener Satz: niemand kann ihn vorher nachfragen"
    _frankfix(projekt, aus + _block("Exit 2 und einer Meldung"))
    assert GRUND in frankfix.vorpruefung(projekt)


EINWAND = ('HM-8: kein Test geschrieben (Code 6): test_a: "eine Meldung" Der Test verlangt ein Element, das die '
           'Erwartung nicht zusagt.; fehlt: "einer Meldung" Kein assert prüft, wovon die Meldung handelt.')


@pytest.mark.parametrize("meldung, ohne_test", [
    (EINWAND, True),
    ("HM-8: kein Test geschrieben (Code 6): Der Test schlägt ohne Fix nicht fehl (Code 0).", False),
    ("HM-8: der Test schlägt ohne Fix nicht fehl oder sammelt nicht, Fund nicht nachgestellt; Test: x\n1 passed",
     False),
])
def test_kommt_kein_test_zustande_ist_der_fehler_nicht_widerlegt(projekt, attrappen, capsys, meldung,  # noqa: F811
                                                                 ohne_test):
    attrappen["antworten"]["anlegen"] = [(6, meldung)]
    _frankfix(projekt, f"Gemeldet: {GEMELDET}\n{MENSCH}")
    assert frankfix.main([], projekt) == frankfix.EXIT_NICHT
    aus = capsys.readouterr().out
    assert (frankfix.OHNE_TEST.format(pfad=frankfix.pfad()) in aus) is ohne_test, aus
    assert ("sag dem Menschen, was der Test zeigte" in aus) is not ohne_test, aus
    assert (projekt / "plans" / "beutebuch.md").read_text(encoding="utf-8") == BUCH
    assert _git(projekt, "status", "--short") == ""


def test_zu_einer_vermutung_bleibt_der_satz(projekt, attrappen, capsys):  # noqa: F811
    attrappen["antworten"]["anlegen"] = [(6, EINWAND)]
    _notiz()
    _frankfix(projekt, "Aus: harry/team-kaskade-3-daten-punkt-1.md\n")
    assert frankfix.main([], projekt) == frankfix.EXIT_NICHT
    assert "Ohne roten Test kommt nichts ins Beutebuch" in capsys.readouterr().out


def test_briefing_und_anleitung_nennen_den_genauen_text():
    kit = WERKBANK.parents[1]
    if not (kit / "bootstrap" / "consultant.md").is_file():
        pytest.skip("Briefing-Vorlage und Anleitung liegen nur im Kit.")
    brief = " ".join((kit / "bootstrap" / "consultant.md").read_text(encoding="utf-8").split())
    assert ("Was der Mensch danach sehen soll, steht in der Erwartung wörtlich, auch der Text einer Meldung: "
            "„Der Betrag ist zu groß.“, nicht „eine Meldung“.") in brief
    assert "schlägst du ihm in der Frage nach A, B oder C einen vor (Kit-BL-625)" in brief
    howto = " ".join((kit / "doku" / "howto-lokal-mit-cline.md").read_text(encoding="utf-8").replace(
        "\n> ", "\n").split())
    assert "Soll danach eine Meldung dastehen, schlägt er dir ihren Text gleich mit vor" in howto
    assert "Kommt gar kein Test zustande, heißt das nicht, dass der Fehler weg ist" in howto
