"""Skizze H, Welle S73 (Kit-BL-573): Was das Ende von Kaskade 7 in `Feld L` zeigte.

DER ANLASS (2026-12-22)
    Der Owner nach Kaskade 7: „Du darfst dann das […] projekt ein letztes mal analysieren, das wird nicht mehr weiter
    verfolgt …“ Die Analyse fand HM-24: Harry meldete, der Diff füge `_cmd_spieltag` eine Behandlung von
    sqlite3.OperationalError hinzu, entgegen der Zusage „die Fehlermeldungen … bleiben unverändert“. Die Behandlung
    stand dort seit Kaskade 6; Kaskade 7 fügte dahinter die neue Funktion `_cmd_saison` ein, mit derselben Behandlung,
    und git schrieb in den Kopf des Abschnitts die Zeile davor: def _cmd_spieltag(…). Harrys Test verlangte einen
    Traceback, und Frank machte ihn grün, indem er die Behandlung entfernte.
    (1) Harry und Marv bekommen den Diff mit Köpfen, die die geänderten Funktionen nennen (sweep.funktionskoepfe).
    (2) Sagt die Erwartung eines Funds, dass etwas bleibt, wie es ist, muss sein Test vor der Kaskade grün sein.
        Scheitert er dort genauso wie jetzt, legt Frank keinen Auftrag an; der Fund wird eine Vermutung an den
        Menschen (frank.keine_regression, bausteine.faelle_am_stand).
"""
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

import bausteine
import frank
import lmrest
import lmsteuerung
import sweep

KIT = Path(sweep.__file__).resolve().parents[2]
NUR_LINUX = pytest.mark.skipif(sys.platform == "win32", reason="git archive und pytest im Kopf wie im Feld")

KOPF = 'import sqlite3\nimport sys\nfrom pathlib import Path\n\n\n'
SPIELTAG = '''def _cmd_spieltag(db_path):
    db_path = Path(db_path)
    conn = sqlite3.connect(str(db_path))
    try:
        zeilen = conn.execute("SELECT name FROM mannschaften").fetchall()
    except sqlite3.OperationalError as e:
        print(f"liga: Datenbank konnte nicht gelesen werden: {e}", file=sys.stderr)
        return 1
    finally:
        conn.close()
    print(f"Mannschaften: {len(zeilen)}")
    return 0


'''
SAISON = '''def _cmd_saison(db_path):
    db_path = Path(db_path)
    conn = sqlite3.connect(str(db_path))
    try:
        zeilen = conn.execute("SELECT name FROM mannschaften").fetchall()
    except sqlite3.OperationalError as e:
        print(f"liga: Datenbank konnte nicht gelesen werden: {e}", file=sys.stderr)
        return 1
    finally:
        conn.close()
    print("Endtabelle:")
    print(f"Mannschaften: {len(zeilen)}")
    return 0


'''
RESET = 'def _cmd_reset(db_path):\n    print("Simulation zurückgesetzt.")\n    return 0\n'
VORHER = KOPF + SPIELTAG + RESET  # wie nach Kaskade 6
NACHHER = KOPF + SPIELTAG + SAISON + RESET  # Kaskade 7 fügt _cmd_saison ein
PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
BUCH = "# Beutebuch\n\n## Funde\n"
ERWARTUNG_HM24 = ('- **Erwartung**: Zusicherung "die Fehlermeldungen … der bestehenden Subbefehle … spieltag … bleiben '
                  'unverändert": Bei einer `sqlite3.OperationalError` während des Lesens erzeugt `spieltag` denselben '
                  'stderr-Ausgang wie vor der Änderung – eine unbehandelte Ausnahme mit Traceback, Exit 1.\n')
HM24 = ("### HM-24 — spieltag-Fehlermeldung geändert\n- **Angreifer**: Harry (lokal)\n- **Schweregrad**: mittel\n"
        "- **Status**: an Frank übergeben\n- **Stand**: 2026-12-22 — lokal\n"
        "- **Reproschritte**: 1. `_cmd_spieltag` mit einer Datenbank ohne Tabelle `mannschaften`\n" + ERWARTUNG_HM24 +
        "- **Realität**: Der diff fügt `_cmd_spieltag` einen `except sqlite3.OperationalError`-Block hinzu.\n"
        "- **Ort des Fixes**: `src/liga.py` (`_cmd_spieltag`)\n- **Reproducer-Test**: `tests/test_hm24_liga.py`\n")
TRACEBACK = b'''import sqlite3

import pytest

import liga


def test_spieltag_ohne_tabelle_wirft(tmp_path):
    db = tmp_path / "t.db"
    sqlite3.connect(db).execute("CREATE TABLE foo (x INTEGER)")
    with pytest.raises(sqlite3.OperationalError):
        liga._cmd_spieltag(db)
'''
ZIEL = "tests/test_hm24_liga.py"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _commit(repo, dateien, nachricht):
    for name, inhalt in dateien.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        if isinstance(inhalt, bytes):
            (repo / name).write_bytes(inhalt)
        else:
            (repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", nachricht)
    return _git(repo, "rev-parse", "HEAD").strip()


@pytest.fixture
def feld(git_repo):
    """Ein Projekt wie im Feld: von ist der Stand nach Kaskade 6, HEAD der nach Kaskade 7."""
    von = _commit(git_repo, {"pyproject.toml": PYPROJECT, "src/liga.py": VORHER, "plans/beutebuch.md": BUCH,
                             "tests/test_alt.py": "def test_alt():\n    assert True\n"}, "kaskade 6")
    stand = _commit(git_repo, {"src/liga.py": NACHHER}, "kaskade 7")
    return SimpleNamespace(repo=git_repo, von=von, stand=stand)


def _diff(feld):
    return bausteine.git(feld.repo, "diff", "--diff-filter=M", feld.von, feld.stand, "--", "src/liga.py")


def _koepfe(text):
    return [z for z in text.split("\n") if z.startswith("@@")]


# --- (1) Köpfe der Abschnitte ---------------------------------------------------------------------------------------

def test_git_nennt_im_kopf_die_funktion_davor(feld):
    assert any(k.endswith("@@ def _cmd_spieltag(db_path):") for k in _koepfe(_diff(feld))), _diff(feld)


def test_die_koepfe_nennen_die_neue_funktion(feld):
    text = sweep.funktionskoepfe(_diff(feld), {"src/liga.py": VORHER}, {"src/liga.py": NACHHER})
    koepfe = _koepfe(text)
    assert koepfe and all("_cmd_spieltag" not in k for k in koepfe), koepfe
    assert any(k.endswith("@@ geändert: _cmd_saison (neu)") for k in koepfe), koepfe
    rumpf = [z for z in text.split("\n") if not z.startswith("@@")]
    assert rumpf == [z for z in _diff(feld).split("\n") if not z.startswith("@@")], "nur die Köpfe ändern sich"


def test_eine_alte_funktion_und_eine_entfernte(git_repo):
    alt = KOPF + SPIELTAG + RESET
    neu = KOPF + SPIELTAG.replace("Mannschaften: {len(zeilen)}", "Teams: {len(zeilen)}")
    von = _commit(git_repo, {"src/liga.py": alt}, "alt")
    stand = _commit(git_repo, {"src/liga.py": neu}, "neu")
    diff = bausteine.git(git_repo, "diff", von, stand, "--", "src/liga.py")
    koepfe = _koepfe(sweep.funktionskoepfe(diff, {"src/liga.py": alt}, {"src/liga.py": neu}))
    assert koepfe == [k.split(" @@", 1)[0] + " @@ geändert: _cmd_spieltag, _cmd_reset (entfernt)"
                      for k in _koepfe(diff)], koepfe


def test_ohne_funktion_und_ohne_alten_inhalt(git_repo):
    alt, neu = KOPF + SPIELTAG, "import os\n" + KOPF + SPIELTAG
    von = _commit(git_repo, {"src/liga.py": alt}, "alt")
    stand = _commit(git_repo, {"src/liga.py": neu}, "neu")
    diff = bausteine.git(git_repo, "diff", von, stand, "--", "src/liga.py")
    koepfe = _koepfe(sweep.funktionskoepfe(diff, {"src/liga.py": alt}, {"src/liga.py": neu}))
    assert koepfe == ["@@ -1,3 +1,4 @@"], "eine Zeile oberster Ebene: nur @@ … @@"
    fremd = _koepfe(sweep.funktionskoepfe(_diff_mit_kopf(), {}, {}))
    assert fremd == ["@@ -10,6 +10,8 @@"], "ohne Inhalte nur ohne den Text von git"


def _diff_mit_kopf():
    return ("diff --git a/src/x.py b/src/x.py\n--- a/src/x.py\n+++ b/src/x.py\n@@ -10,6 +10,8 @@ def alt():\n"
            " a\n+b\n+c\n a\n")


def test_in_bash(git_repo):
    alt = "#!/usr/bin/env bash\neins() {\n    echo eins\n}\n\ndrei() {\n    echo drei\n}\n"
    neu = alt.replace("drei() {", "zwei() {\n    echo zwei\n}\n\ndrei() {")
    von = _commit(git_repo, {"src/probe.sh": alt}, "alt")
    stand = _commit(git_repo, {"src/probe.sh": neu}, "neu")
    diff = bausteine.git(git_repo, "diff", von, stand, "--", "src/probe.sh")
    koepfe = _koepfe(sweep.funktionskoepfe(diff, {"src/probe.sh": alt}, {"src/probe.sh": neu}))
    assert koepfe and all(k.endswith("geändert: zwei (neu)") for k in koepfe), koepfe


class _Sitzung:
    def __init__(self, url=None):
        self.url = url

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def modell(self, schluessel):
        return 0.5


def _modell(monkeypatch, antwort):
    anfragen = []

    def auftrag(url, modell, text, **_):
        anfragen.append(text)
        return SimpleNamespace(text=antwort, einlesen_s=1.0, erzeugen_s=2.0, prompt_token=100, ausgabe_token=50,
                               denk_token=10)
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    return anfragen


def _punkt(feld, rolle="harry"):
    return sweep.pruefe_punkt(feld.repo, rolle, "plans/team-kaskade-7-saison.md", 1,
                              "liga._cmd_saison: Fehlermeldungen bleiben, wie sie sind", ([], []), feld.von,
                              feld.stand, ["src/liga.py"])


def test_harry_bekommt_die_koepfe(feld, monkeypatch):
    anfragen = _modell(monkeypatch, "KEIN FUND")
    assert _punkt(feld) == ("ohne", "geprüft, ohne Befund")
    assert "@@ geändert: _cmd_saison (neu)" in anfragen[0] and "@@ def _cmd_spieltag" not in anfragen[0]


# --- (2) Keine Regression dieser Kaskade ----------------------------------------------------------------------------

def test_die_erwartung_und_was_bleibt():
    assert frank.erwartung(HM24).startswith('Zusicherung "die Fehlermeldungen')
    assert frank.erwartung("- **Erwartung**: a\n  b\n- **Realität**: c\n") == "a b"
    assert frank.erwartung("### HM-1 — x\n") == ""
    assert frank.BLEIBT.search(frank.erwartung(HM24))
    for text in ("Die Meldung ändert sich nicht", "wie bisher", "Exit-Code bleibt 1", "wie vor der Änderung"):
        assert frank.BLEIBT.search(text), text
    assert not frank.BLEIBT.search('Zusicherung "saison spielt bis zum Ende": die Endtabelle steht am Schluss')


@NUR_LINUX
def test_faelle_am_stand(feld):
    rot = bausteine.faelle_am_stand(feld.repo, feld.von, {ZIEL: TRACEBACK})
    assert rot["rot"] == {"test_spieltag_ohne_tabelle_wirft": ("Failed", True)}, rot
    assert frank._urteil(rot) is None, "rot an einer Prüfung"
    gruen = bausteine.faelle_am_stand(feld.repo, feld.von, {ZIEL: b"def test_a():\n    assert 1\n"})
    assert gruen["rot"] == {} and gruen["code"] == 0
    typ = bausteine.faelle_am_stand(feld.repo, feld.von, {ZIEL: b"import liga\n\n\ndef test_a():\n"
                                                                b"    liga._cmd_spieltag(None)\n"})
    assert typ["rot"] == {"test_a": ("TypeError", False)}, typ
    assert bausteine.faelle_am_stand(feld.repo, "0" * 40, {ZIEL: TRACEBACK}) is None
    selbst = bausteine.faelle_am_stand(feld.repo, feld.von, {ZIEL: b"import liga\n\n\ndef test_a():\n"
                                                                   b"    liga.nicht_da()\n"})
    assert selbst["an_sich"] and selbst["an_sich"][0].startswith("test_a: AttributeError"), selbst
    assert bausteine.unsauber(feld.repo) == [], "das Projekt bleibt unberührt"


def test_die_art_einer_meldung():
    assert bausteine._art("AssertionError: assert 2 == 3") == "AssertionError"
    assert bausteine._art("assert 2 == 3") == "AssertionError"
    assert bausteine._art("Failed: DID NOT RAISE <class 'ValueError'>") == "Failed"
    assert bausteine._art("sqlite3.OperationalError: no such table") == "sqlite3.OperationalError"
    assert bausteine._art("") == ""


@NUR_LINUX
def test_hm24_ist_keine_regression(feld):
    grund = frank.keine_regression(feld.repo, {"vorher": feld.von, "block": HM24}, TRACEBACK, ZIEL)
    assert grund == (f"keine Regression dieser Kaskade: Die Erwartung sagt, dass etwas bleibt, wie es ist, aber der "
                     f"Test scheitert schon vor der Kaskade (Stand {feld.von[:7]}) an derselben Prüfung wie jetzt "
                     f"(test_spieltag_ohne_tabelle_wirft). Er verlangt etwas, das vorher nicht galt (Kit-BL-573).")


@NUR_LINUX
def test_eine_echte_regression_bleibt_ein_fund(git_repo):
    vorher = _commit(git_repo, {"pyproject.toml": PYPROJECT, "src/liga.py": VORHER}, "kaskade 6")
    _commit(git_repo, {"src/liga.py": NACHHER.replace("konnte nicht gelesen werden", "kaputt", 1)}, "kaskade 7")
    test = (b"import sqlite3\n\nimport liga\n\n\ndef test_meldung(tmp_path, capsys):\n"
            b"    db = tmp_path / 't.db'\n    sqlite3.connect(db).execute('CREATE TABLE foo (x INTEGER)')\n"
            b"    assert liga._cmd_spieltag(db) == 1\n"
            b"    assert 'konnte nicht gelesen werden' in capsys.readouterr().err\n")
    assert bausteine.faelle_am_stand(git_repo, "HEAD", {ZIEL: test})["rot"] == {"test_meldung": ("AssertionError",
                                                                                                 True)}
    assert frank.keine_regression(git_repo, {"vorher": vorher, "block": HM24}, test, ZIEL) == "", "vorher grün"
    gruen = b"def test_a():\n    assert True\n"
    assert frank.keine_regression(git_repo, {"vorher": vorher, "block": HM24}, gruen, ZIEL) == "", "nie grün = gleich"


@NUR_LINUX
def test_eine_neue_funktion_bleibt_ein_fund(feld):
    test = (b"import liga\n\n\ndef test_saison_bleibt(tmp_path):\n"
            b"    assert liga._cmd_saison(tmp_path / 'fehlt.db') == 0\n")
    assert frank.keine_regression(feld.repo, {"vorher": feld.von, "block": HM24}, test, ZIEL) == "", \
        "vorher fehlt _cmd_saison: der Test scheitert anders"


@NUR_LINUX
def test_vorher_anders_rot_bleibt_ein_fund(git_repo):
    vorher = _commit(git_repo, {"pyproject.toml": PYPROJECT, "src/liga.py": VORHER}, "kaskade 6")
    _commit(git_repo, {"src/liga.py": NACHHER.replace("konnte nicht gelesen werden", "kaputt", 1)}, "kaskade 7")
    test = (b"import sqlite3\n\nimport liga\n\n\ndef _db(tmp_path):\n    db = tmp_path / 't.db'\n"
            b"    sqlite3.connect(db).execute('CREATE TABLE foo (x INTEGER)')\n    return db\n\n\n"
            b"def test_neue_meldung(tmp_path, capsys):\n    liga._cmd_spieltag(_db(tmp_path))\n"
            b"    assert 'kaputt' in capsys.readouterr().err\n\n\n"
            b"def test_exit_null(tmp_path):\n    assert liga._cmd_spieltag(_db(tmp_path)) == 0\n")
    assert set(bausteine.faelle_am_stand(git_repo, vorher, {ZIEL: test})["rot"]) == {"test_neue_meldung",
                                                                                   "test_exit_null"}
    assert set(bausteine.faelle_am_stand(git_repo, "HEAD", {ZIEL: test})["rot"]) == {"test_exit_null"}
    assert frank.keine_regression(git_repo, {"vorher": vorher, "block": HM24}, test, ZIEL) == "", \
        "vorher scheitern andere Fälle: Die Kaskade hat etwas geändert"


@NUR_LINUX
def test_ein_absturz_vorher_und_jetzt_bleibt_ein_fund(feld):
    test = b"import liga\n\n\ndef test_ohne_pfad():\n    assert liga._cmd_spieltag(None) == 1\n"
    assert bausteine.faelle_am_stand(feld.repo, feld.von, {ZIEL: test})["rot"] == {"test_ohne_pfad": ("TypeError",
                                                                                                    False)}
    assert frank.keine_regression(feld.repo, {"vorher": feld.von, "block": HM24}, test, ZIEL) == "", \
        "ein Absturz ist keine Prüfung: Den echten Fehler behebt Frank"


def test_ohne_vorher_oder_ohne_bleibt_kein_lauf(feld, monkeypatch):
    monkeypatch.setattr(bausteine, "faelle_am_stand", lambda *a, **k: pytest.fail("kein Lauf erwartet"))
    assert frank.keine_regression(feld.repo, {"block": HM24}, TRACEBACK, ZIEL) == ""
    neu = HM24.replace(ERWARTUNG_HM24, '- **Erwartung**: Zusicherung "saison spielt bis zum Ende": Endtabelle\n')
    assert frank.keine_regression(feld.repo, {"vorher": feld.von, "block": neu}, TRACEBACK, ZIEL) == ""


@NUR_LINUX
def test_frank_legt_keinen_auftrag_an(feld):
    _commit(feld.repo, {"plans/beutebuch.md": BUCH + "\n" + HM24, ZIEL: TRACEBACK}, "red team")
    kopf = _git(feld.repo, "rev-parse", "HEAD").strip()
    f = frank.fund((feld.repo / "plans/beutebuch.md").read_text(encoding="utf-8"), "HM-24")
    f["vorher"] = feld.von
    code, meldung = frank.auftrag_anlegen(feld.repo, f, *frank.pruefe(f, feld.repo))
    assert code == frank.WIDERLEGT and meldung.startswith("HM-24: keine Regression dieser Kaskade:"), meldung
    assert _git(feld.repo, "rev-parse", "HEAD").strip() == kopf and bausteine.unsauber(feld.repo) == []
    assert (feld.repo / ZIEL).read_bytes() == TRACEBACK, "der Test des Red Teams liegt wieder da"
    del f["vorher"]
    assert frank.auftrag_anlegen(feld.repo, f, *frank.pruefe(f, feld.repo)) == (0, ""), "ohne vorher wie bisher"


FUND = ("### spieltag-Fehlermeldung geändert\n- **Schweregrad**: mittel\n- **Reproschritte**:\n"
        "  1. `_cmd_spieltag` mit einer Datenbank ohne Tabelle\n" + ERWARTUNG_HM24 +
        "- **Realität**: Der diff fügt `_cmd_spieltag` einen Block hinzu.\n")


def test_sweep_macht_daraus_eine_vermutung(feld, monkeypatch, tmp_path):
    _modell(monkeypatch, FUND)
    gesehen = []

    def auftrag_anlegen(wurzel, f, aendern, lesen):
        gesehen.append(f.get("vorher"))
        return frank.WIDERLEGT, f"{f['hm']}: keine Regression dieser Kaskade: … (Kit-BL-573). Test: x"
    monkeypatch.setattr(frank, "auftrag_anlegen", auftrag_anlegen)
    art, zeile = _punkt(feld)
    assert art == "vermutung" and gesehen == [feld.von], (art, zeile)
    notiz = Path(zeile.split("Vermutung: ", 1)[1])
    text = notiz.read_text(encoding="utf-8")
    assert "Grund: HM-1: keine Regression dieser Kaskade: … (Kit-BL-573). Test: x\n" in text, text
    assert "kein roter Test" not in text
    assert (feld.repo / "plans/beutebuch.md").read_text(encoding="utf-8") == BUCH, "das Beutebuch wie vorher"


def test_die_anleitung_sagt_es():
    howto = KIT / "doku" / "howto-lokal-mit-cline.md"
    if not howto.is_file():
        pytest.skip("die Anleitung liegt hier nicht (Installation des Projekts)")
    text = " ".join(howto.read_text(encoding="utf-8").split())
    assert "**Ein Fund über etwas, das sich nicht geändert hat.**" in text
    assert "„keine Regression dieser Kaskade“" in text
