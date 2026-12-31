"""Welle S121 (Kit-BL-775, Kit-BL-776): zwei kleinere Umwege aus vier Kaskaden an einem Tag (2026-12-31).

(1) Kit-BL-775: git grep sieht nur, was Git kennt. Der Berater suchte viermal so in einem Plan, der noch nicht
    committet war, fand nichts und hielt einen Text darin einmal für verloren. Die nächste Anfrage sagt ihm jetzt, dass
    die Suche die Datei nicht ansah; das Briefing sucht gleich mit --untracked.
(2) Kit-BL-776: Der Auftrag nannte eine neue Datei direkt in src/, die Vorgabe an das Modell verlangt ihren Ordner. Das
    Modell folgte dem Auftrag, und die Prüfung wies den Schnitt ab. Jetzt steht in der Anfrage, was gilt.
"""
from pathlib import Path

import pytest

import consultant
import planer
import wege
from test_bl430_s19_berater import MIT_TEXT, _gespraech
from test_bl487_s43_handabnahme import _commit, _git, _schreibe
from test_bl507_bl512_s50_was_die_handabnahme_von_k11_zeigte import _befehle

BRIEFING = Path(__file__).resolve().parents[3] / "bootstrap" / "consultant.md"
PLAN = "plans/team-kaskade-1-laden.md"


# --- (1) git grep in einer Datei, die Git nicht kennt -----------------------------------------------------------------

@pytest.fixture
def projekt(git_repo):
    _schreibe(git_repo, "src/laden.py", "def oeffnen():\n    return 1\n")
    _schreibe(git_repo, "plans/backlog.md", "# Backlog\n")
    _commit(git_repo, "start")
    _schreibe(git_repo, PLAN, "## Stufe 1\n")
    _schreibe(git_repo, "plans/team-kaskade-1-laden/stufe-1/tests/test_k1.py", "x = 1\n")
    _schreibe(git_repo, "plans/mit leer.md", "x\n")
    return git_repo


@pytest.mark.parametrize("zeile, unbekannt", [
    (f"cd /x/laden && git grep -n '^## Stufe\\|^- ' -- {PLAN}", [PLAN]),
    (f"git grep -n 'a' -- {PLAN} src/laden.py 2>/dev/null | head -20", [PLAN]),
    (f"git grep -n \"a\" -- '{PLAN}'; git grep -c b -- {PLAN}", [PLAN]),
    ("git grep -n 'a' -- plans/team-kaskade-1-laden", ["plans/team-kaskade-1-laden"]),
    (f"git grep -n --untracked 'a' -- {PLAN}", []),
    (f"git grep --no-index 'a' -- {PLAN}", []),
    (f"git grep -n -e '--untracked' -- {PLAN}", [PLAN]),
    (f"git add {PLAN} && git commit -qm x && git grep -n 'a' -- {PLAN}", []),
    ("git grep -n 'a' -- src/laden.py plans", []),
    ("git grep -n 'a' -- src/gibt_es_nicht.py", []),
    ("git grep -n 'a' -- 'plans/*.md'", []),
    ("git grep -n 'a'", []),
    (f"grep -n 'a' -- {PLAN}", []),
])
def test_was_die_suche_nicht_sieht(projekt, zeile, unbekannt):
    assert consultant.sucht_unbekanntes(zeile, projekt) == unbekannt


def test_git_sieht_es_wirklich_so(projekt):
    r = consultant.subprocess.run(["git", "-C", str(projekt), "grep", "-n", "Stufe", "--", PLAN], capture_output=True)
    assert r.returncode == 1 and r.stdout == b""
    assert PLAN in _git(projekt, "grep", "-nE", "--untracked", "Stufe|nichts", "--", PLAN)


def test_die_naechste_anfrage_sagt_es(monkeypatch, projekt):
    monkeypatch.setenv("WERKBANK_BERATER_DENKSTUFE", "aus")
    suche = _befehle(f"git grep -n 'Stufe' -- {PLAN}", f"git grep -n 'Fenster' -- {PLAN} src/laden.py")
    gesehen = _gespraech([suche, MIT_TEXT, MIT_TEXT], ["eins", "zwei", "drei"], wurzel=projekt)
    hinweis = consultant.SUCHE_UNBEKANNT.format(pfade=PLAN)
    assert [g["messages"][-1]["content"] for g in gesehen] == ["eins", f"zwei\n\n{hinweis}", "drei"]
    assert "hat plans/team-kaskade-1-laden.md nicht angesehen (Kit-BL-775)" in hinweis


@pytest.mark.skipif(not BRIEFING.is_file(), reason="das Briefing liegt nur im Kit so da")
def test_das_briefing_sucht_gleich_richtig():
    text = BRIEFING.read_text(encoding="utf-8")
    assert "`git grep -nE --untracked '<Wort>|<Wort>' -- <Datei>`" in text


# --- (2) die Ordner in der Anfrage nach dem Schnitt -------------------------------------------------------------------

def _a(text, sprache):
    return {"text": text, "dateien": [], "sprache": wege.SPRACHEN[sprache], "plan": PLAN, "n": 1}


def _projekt_in(repo, sprache, datei, text):
    _schreibe(repo, "werkbank.toml", f'[techstack]\nstack = "{sprache}"\n')
    _schreibe(repo, datei, text)
    _commit(repo, "start")
    return repo


def test_eine_neue_datei_neben_den_ordnern(git_repo):
    _projekt_in(git_repo, "js", "src/index.html", "<!doctype html>\n<title>Laden</title>\n")
    auftrag = ("Ein neues Modul `src/auswahl.js` merkt sich die Wahl; `src/index.html` lädt es, der Stil steht in "
               "src/farben.css. Der Start bleibt `src/main.js`, die Regeln kommen nach `src/logik/preis.js`.")
    text = planer.anfrage_schnitt(_a(auftrag, "js"), git_repo)
    absatz = text.split(f"{auftrag}\n", 1)[1].split("=== ÜBERSICHT", 1)[0]
    assert absatz == ("=== ORDNER ===\nDer Auftrag nennt src/auswahl.js, src/farben.css. Das gibt es noch nicht, und die "
                      "Ordner gehen vor: ein Modul ohne DOM gehört nach src/logik/, was speichert oder lädt, nach "
                      "src/daten/, eines am DOM nach src/oberflaeche/, der Start ist src/main.js; ein Stil gehört nach "
                      "src/stil/. Tut eine Datei mehreres davon, teil sie auf.\n"), absatz
    with pytest.raises(planer.NichtInForm, match="neu: src/auswahl.js, ein Modul ohne DOM gehört nach src/logik/"):
        planer.schnitt_lesen("## Stufe 1 – Wahl\nneu: src/auswahl.js\ninhalt: Die Wahl.\n", git_repo, wege.SPRACHEN["js"])


@pytest.mark.parametrize("sprache, da, inhalt, auftrag, teil", [
    ("php", "src/index.php", "<?php\n", "`src/hilfe/rechnen.php` rechnet", "der Zugriff auf die Datenbank in src/daten/"),
    ("flutter", "src/main.dart", "void main() {}\n", "`src/liste.dart` zeigt die Liste", "Widgets und Seiten nach src/oberflaeche/"),
    ("pwsh", "src/start.ps1", "'x'\n", "`src/hilfe/menue.ps1` fragt", "was mit dem Menschen redet, nach src/oberflaeche/"),
])
def test_in_jeder_sprache_mit_festen_ordnern(git_repo, sprache, da, inhalt, auftrag, teil):
    _projekt_in(git_repo, sprache, da, inhalt)
    satz = planer._in_ihren_ordner(auftrag, git_repo, wege.SPRACHEN[sprache])
    assert satz.startswith("=== ORDNER ===\nDer Auftrag nennt src/") and teil in satz, satz


@pytest.mark.parametrize("sprache, auftrag", [
    ("js", "`src/alt.js` bekommt einen Knopf"),  # die Datei gibt es, sie bleibt, wo sie liegt
    ("js", "`src/logik/preis.js`, `src/daten/wahl.js`, `src/oberflaeche/knopf.js`, `src/main.js`, `src/neu.html`"),
    ("js", "Die Tests stehen in tests/test_a.py, das alte Skript in legacy/src/alt/neu.js, siehe https://example.org/src/x.js"),
    ("python", "`src/neu.py` rechnet"),
    ("bash", "`src/neu.sh` rechnet"),
])
def test_sonst_steht_nichts_dabei(git_repo, sprache, auftrag):
    _projekt_in(git_repo, sprache, "src/alt.js", "export const A = 1;\n")
    assert planer._in_ihren_ordner(auftrag, git_repo, wege.SPRACHEN[sprache]) == ""
