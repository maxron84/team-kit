"""Welle S120 (Kit-BL-763, Kit-BL-764): Das alte Projekt unter legacy/. Das Kit holt daraus das Produkt, den Backlog, die
Pläne und die Doku; was das Team zum Arbeiten brauchte, bleibt draußen. Der Berater liest es in Stücken, die in sein
Fenster passen, und erfindet nichts dazu.

DER ANLASS
    Das erste Projekt des local kit mit altem Code war selbst mit einem frühen Stand des Teams gebaut: 172 Dateien, das
    Produkt davon 22. Der Owner am 2026-12-30: „Wir brauchen das alte Projekt in einem Legacyunterordner des Neuen
    Projekts.“, „ODER wir bauen einen Mechanismus der automatisch legacy output extrahiert.“, „Pläne bspw. des alten
    Teams wären auch nützlich für den legacy output. Vor allem Backlogs.“ Und: „Wenn das alles komplett lokal läuft dann
    ja.“

WAS HIER GEPRUEFT WIRD, an einer erfundenen Bäckerei
    (1) Der Schnitt: ein früheres Projekt des Teams, eines mit dem heutigen Kit (bash und PowerShell), eines ohne Team.
    (2) holen zeigt erst, was mitkäme, und holt mit --ja; am alten Ort ändert sich nichts; was scheitert, lässt nichts
        liegen.
    (3) Alles läuft auf dieser Maschine: kein Netz, kein Modell, außer git kein Programm.
    (4) Der Berater liest: Überblick, eine Seite in Stücken, den Backlog mit dem Offenen zuerst, einen Eintrag, ein Wort.
    (5) legacy/ ist zum Nachlesen: nicht in der Kopie für eine Probe, nicht im Textmaß, in git grep nur der Name.
    (6) stand nennt es vor der ersten Kaskade; Briefing, Hilfe und Howto kennen den Befehl.
"""
import hashlib
import os
import re
import socket
import subprocess
import sys
from pathlib import Path

import pytest

import bausteine
import legacy
import stand
import textmass
import werkbank

WERKBANK = Path(__file__).resolve().parents[1]
KIT = Path(__file__).resolve().parents[3]
SEITE = """<!doctype html><html lang="de"><head><title>Bäckerei Morgenrot</title>
<meta name="description" content="Brot aus dem Holzofen"><style>.x{color:red}</style></head><body>
<nav><a href="index.html">Start</a><a href="kontakt.html">Kontakt</a></nav>
<h1>Brot aus dem Holzofen</h1><p>Wir backen seit <b>1987</b>.</p>
<h2>Sorten</h2><ul><li>Roggen</li><li>Dinkel</li></ul>
<p>Schreib uns: <a href="mailto:brot@example.invalid">brot@example.invalid</a>, <a href="karte.html">zur Karte</a></p>
<script>fetch('/api/stand')</script><footer>© Morgenrot</footer></body></html>
"""
BACKLOG = """# Backlog

| Nr | Was | Woher | Status |
|----|-----|-------|--------|
| BL-1 | Der Zähler im Loop zählt doppelt | Marv | erledigt in Kaskade 2 |
| BL-2 | **Preise** in `site/preise.html` fehlen: Das Roggenbrot steht ohne Preis da | Owner | offen |
| BL-3 | Der Loop bricht bei Leerzeichen ab | Harry | offen |
| BL-4 | Das Bild auf `site/index.html` lädt langsam | Owner | ✅ Kaskade 3 |
| BL-5 | Öffnungszeiten | Owner | zu Kaskade 4 ausgehärtet (Stufe 9): `a | b`, danach geprüft |
| BL-6 | Suche nach `Brot|Kuchen` | Der Owner nach der Handabnahme am Rechner im Laden | erledigt |
"""


def _schreibe(wurzel, **dateien):
    for name, text in dateien.pop("dateien", {}).items():
        ziel = wurzel / name
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_bytes(text) if isinstance(text, bytes) else ziel.write_text(text, encoding="utf-8")
    return wurzel


def _committe(wurzel):
    for args in (["init", "-q"], ["add", "-A"], ["-c", "user.name=T", "-c", "user.email=t@example.invalid",
                                                 "-c", "commit.gpgsign=false", "commit", "-q", "-m", "alt"]):
        subprocess.run(["git", "-C", str(wurzel), *args], check=True, capture_output=True)
    return wurzel


@pytest.fixture
def frueher(tmp_path):
    """Ein Projekt von vor dem Kit: die Einstiege in der Wurzel, die Website unter site/."""
    return _committe(_schreibe(tmp_path / "Alte Bäckerei", dateien={
        "site/index.html": SEITE, "site/preise.html": "<h1>Preise</h1>\n", "site/stil.css": "h1 { color: brown }\n",
        "site/bild.png": b"\x89PNG\0\0", "plans/backlog.md": BACKLOG, "plans/kaskade-1.md": "# Die Startseite\n",
        "plans/kaskade-1.sh": "echo bau\n", "wiki/deploy.md": "Per rsync.\n", "CHANGELOG.md": "# Änderungen\n",
        "CLAUDE.md": "Regeln\n", "TEAM.md": "Das Team\n", "ralph.sh": "#\n", "harry.sh": "#\n", "frank.sh": "#\n",
        "team-lib.sh": "#\n", "prompts/rolle-ralph.md": "Du bist Ralph\n", "tests/test_site.py": "\n",
        "tests/notiz.md": "x\n", "scripts/deploy.sh": "rsync site\n", ".budget-ledger": "1\n"}))


def _legacy(repo, *werte):
    lauf = subprocess.run([sys.executable, "-B", str(WERKBANK / "werkbank.py"), "legacy", *werte], cwd=repo,
                          capture_output=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    return lauf.returncode, lauf.stdout + lauf.stderr


def _da(repo):
    return sorted(p.relative_to(repo / "legacy").as_posix() for p in (repo / "legacy").rglob("*") if p.is_file())


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, encoding="utf-8").stdout


def _abdruck(ordner):
    return {p.relative_to(ordner).as_posix(): (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns)
            for p in ordner.rglob("*") if p.is_file() and ".git" not in p.parts}


# --- (1) (2) Der Schnitt und das Holen --------------------------------------------------------------------------------

def test_erst_zeigt_es_dann_holt_es_produkt_und_wissen(frueher, git_repo):
    vorher = _abdruck(frueher)
    code, aus = _legacy(git_repo, "holen", str(frueher))
    assert code == 0 and not (git_repo / "legacy").exists(), aus
    assert "gebaut mit dem Team" in aus and "Das Produkt kommt mit: site/, 4 Dateien" in aus, aus
    assert "Backlog, Pläne und Doku kommen mit: 4 Dateien" in aus and "Rollen, Tests, Protokolle): 12 Dateien" in aus, aus
    # Welle S121 (Kit-BL-768): Wer den Befehl fährt, steht dabei; im Feld gab ihn der Berater dem Menschen
    zeile = next(z for z in aus.splitlines() if z.startswith("Auf A fährst du selbst: "))
    assert zeile.endswith(f'legacy holen "{frueher.resolve()}" --ja')
    assert "**A** — so holen (empfohlen). Ich mache das, du tippst nichts." in aus, aus
    assert "Den Befehl zeigst du ihm nicht." in aus, aus

    code, aus = _legacy(git_repo, "holen", str(frueher), "--ja")
    assert code == 0 and "ist committet: das Produkt (4 Dateien" in aus, aus
    assert _da(git_repo) == [".gitattributes", "CHANGELOG.md", "plans/backlog.md", "plans/kaskade-1.md", "site/bild.png",
                             "site/index.html", "site/preise.html", "site/stil.css", "wiki/deploy.md"]
    assert (git_repo / "legacy/site/index.html").read_bytes() == (frueher / "site/index.html").read_bytes()
    assert not _git(git_repo, "status", "--porcelain") and _abdruck(frueher) == vorher
    assert not _git(frueher, "status", "--porcelain")

    code, aus = _legacy(git_repo, "holen", str(frueher), "--ja")
    assert code == 3 and "liegt schon etwas" in aus, aus


@pytest.mark.parametrize("schale", ["sh", "ps1"])
def test_ein_projekt_mit_dem_heutigen_kit_sagt_selbst_was_das_produkt_ist(schale, tmp_path):
    werte = {"TEAM_PRODUKTIVCODE": "web/", "TEAM_WEITERER_CODE": "start.py hilfen"}
    form = ('{0}="${{{0}:-{1}}}"' if schale == "sh" else "${0} = Team-Wert '{0}' '{1}'")
    alt = _schreibe(tmp_path / "alt", dateien={
        f"team.config.{schale}": "\n".join(form.format(*w) for w in werte.items()) + "\n",
        "team/.kit-stand": "# Stand des Kits\nabc  TEAM.md\nabc  ralph.sh\nabc  plans/vorlage.md\nabc  web/bruecke.js\n",
        "web/index.html": SEITE, "web/bruecke.js": "//\n", "start.py": "\n", "hilfen/a.py": "\n", "lose.py": "\n",
        "plans/backlog.md": BACKLOG, "plans/vorlage.md": "x\n", "TEAM.md": "x\n", "ralph.sh": "#\n",
        "AGENTS.md": "x\n", "README.md": "Die Bäckerei\n", ".clinerules/consultant.md": "x\n", "tests/test_a.py": "\n"})
    s = legacy.schnitt(_committe(alt))
    assert s.team and s.produkt == ["hilfen/a.py", "start.py", "web/index.html"], s
    assert s.wissen == ["README.md", "plans/backlog.md"], s
    assert {"web/bruecke.js", "plans/vorlage.md", "lose.py", ".clinerules/consultant.md", "tests/test_a.py"} <= set(s.weg)


@pytest.mark.parametrize("mit_git", [True, False])
def test_ein_projekt_ohne_team_kommt_ganz_mit_aber_ohne_pakete_und_schluessel(mit_git, tmp_path, git_repo):
    alt = _schreibe(tmp_path / "alt", dateien={
        "index.php": "<?php $passwort = 'geheim123'; ?><h1>Hallo</h1>\n", "lib/a.php": "<?php\n", "tests/t.php": "<?php\n",
        "README.md": "x\n", "node_modules/p/i.js": "x\n", ".env": "KEY=1\n", ".env.example": "KEY=\n", "id_rsa": "x\n",
        ".gitattributes": "*.psd filter=lfs\n", "lauf.log": b"x\r\n"})
    if mit_git:
        _committe(alt)
    (git_repo / ".gitignore").write_text("*.log\n", encoding="utf-8")
    _git(git_repo, "commit", "-qam", "regeln")
    _git(git_repo, "config", "core.autocrlf", "input")  # so käme lauf.log sonst mit anderen Zeilenenden an
    s = legacy.schnitt(alt)
    assert not s.team and not s.wissen and s.geheim == [".env", "id_rsa"], s
    code, aus = _legacy(git_repo, "holen", str(alt), "--ja")
    assert code == 0 and _da(git_repo) == [".env.example", ".gitattributes", "README.md", "index.php", "lauf.log",
                                           "lib/a.php", "tests/t.php"], aus
    assert "könnte ein Passwort darin stehen: index.php" in aus and "geheim123" not in aus, aus
    assert (git_repo / "legacy/.gitattributes").read_text(encoding="utf-8") == legacy.ATTRIBUTE
    assert not _git(git_repo, "status", "--porcelain", "--ignored")
    assert subprocess.run(["git", "-C", str(git_repo), "show", "HEAD:legacy/lauf.log"], capture_output=True).stdout == b"x\r\n"


def test_der_mensch_nennt_den_ordner_des_produkts_selbst(frueher, git_repo):
    code, aus = _legacy(git_repo, "holen", str(frueher), "site", "scripts")
    assert code == 0 and "site/ und scripts/, 5 Dateien" in aus and aus.rstrip().endswith('" site scripts --ja'), aus
    code, aus = _legacy(git_repo, "holen", str(frueher), "gibtsnicht", "--ja")
    assert code == 3 and "keine Datei unter gibtsnicht" in aus and not (git_repo / "legacy").exists(), aus
    _git(frueher, "mv", "site/index.html", "site/anfang.html")
    code, aus = _legacy(git_repo, "holen", str(frueher))
    assert code == 3 and "welcher Ordner das Produkt ist. Frag den Menschen" in aus, aus


def test_startet_das_fruehere_projekt_in_der_wurzel_bleiben_die_einstiege_des_teams_draussen(tmp_path):
    alt = _committe(_schreibe(tmp_path / "alt", dateien={
        "main.py": "\n", "daten.csv": "a\n", "kern/rechnen.py": "\n", "leer/notiz.md": "x\n", "README.md": "x\n",
        "ralph.sh": "#\n", "marv.sh": "#\n", "axel.sh": "#\n", "scripts/bau.py": "\n", "CLAUDE.md": "x\n", ".x": "1\n"}))
    s = legacy.schnitt(alt)
    assert s.ordner == [".", "kern"] and s.produkt == ["daten.csv", "kern/rechnen.py", "main.py"], s
    assert s.wissen == ["README.md", "leer/notiz.md"], s


def test_was_nicht_geht_sagt_es_und_laesst_nichts_liegen(frueher, git_repo, tmp_path):
    for werte, satz in ((["holen"], "der Ordner des alten Projekts fehlt"), (["holen", str(tmp_path / "x")], "gibt es nicht"),
                        (["holen", str(git_repo)], "liegen ineinander"), ([], "liegt kein altes Projekt")):
        code, aus = _legacy(git_repo, *werte)
        assert code == (2 if werte == ["holen"] else 3) and satz in aus, aus
    (git_repo / "a.txt").write_text("1\n", encoding="utf-8")
    _git(git_repo, "add", "a.txt")
    code, aus = _legacy(git_repo, "holen", str(frueher), "--ja")
    assert code == 3 and "noch etwas nicht committet" in aus and not (git_repo / "legacy").exists(), aus
    _git(git_repo, "commit", "-qm", "a")
    haken = git_repo / ".git/hooks/pre-commit"
    haken.parent.mkdir(exist_ok=True)
    haken.write_text("#!/bin/sh\necho gesperrt\nexit 1\n", encoding="utf-8", newline="\n")
    haken.chmod(0o755)
    code, aus = _legacy(git_repo, "holen", str(frueher), "--ja")
    assert code == 3 and "das Holen scheiterte" in aus and "Traceback" not in aus, aus
    assert not (git_repo / "legacy").exists() and not _git(git_repo, "status", "--porcelain"), aus


# --- (3) Alles auf dieser Maschine ------------------------------------------------------------------------------------

def test_kein_netz_kein_modell_und_ausser_git_kein_programm(frueher, git_repo, monkeypatch, capsys):
    """„Wenn das alles komplett lokal läuft dann ja.“ Jede Verbindung und jedes andere Programm lässt den Test scheitern."""
    programme, echt = [], subprocess.Popen.__init__

    def merken(self, args, *rest, **mehr):
        programme.append([str(a) for a in args])
        echt(self, args, *rest, **mehr)

    def netz(*_, **__):
        raise AssertionError("legacy wollte ins Netz")

    monkeypatch.setattr(subprocess.Popen, "__init__", merken)
    for name in ("socket", "create_connection", "getaddrinfo"):
        monkeypatch.setattr(socket, name, netz)
    monkeypatch.chdir(git_repo)
    for werte in (["holen", str(frueher)], ["holen", str(frueher), "--ja"], [], ["site/index.html"], ["backlog"],
                  ["BL-2"], ["Roggen"]):
        assert werkbank.main(["legacy", *werte]) == 0, capsys.readouterr().out
    assert programme and {Path(p[0]).stem for p in programme} == {"git"}, programme
    verben = {next(a for a in p[1:] if not a.startswith("-") and not os.path.isabs(a)) for p in programme}
    assert verben <= {"ls-files", "rev-parse", "status", "add", "commit"}, verben  # nie fetch, pull, push oder clone


# --- (4) Der Berater liest --------------------------------------------------------------------------------------------

@pytest.fixture
def geholt(frueher, git_repo):
    code, aus = _legacy(git_repo, "holen", str(frueher), "--ja")
    assert code == 0, aus
    return git_repo


def test_der_ueberblick_nennt_seiten_backlog_und_was_zu_tun_ist(geholt):
    code, aus = _legacy(geholt)
    assert code == 0 and "legacy/site/index.html: „Bäckerei Morgenrot“" in aus and "Brot aus dem Holzofen, Sorten" in aus
    assert "Backlog, 6 Einträge: 2 offen, 1 eingeplant, 3 erledigt. Lesen: werkbank.py legacy backlog" in aus, aus
    assert "Abrufe im Netz: legacy/site/index.html" in aus and "Bilder (1 Datei" in aus, aus
    assert "legacy/plans/backlog.md" in aus and "höchstens zehn Zeilen" in aus and "du erfindest keine" in aus, aus
    assert "nehmen nichts aus legacy/." in aus, aus


def test_eine_seite_wie_der_mensch_sie_liest(geholt):
    code, aus = _legacy(geholt, "index.html")
    assert code == 0 and "Beschreibung: Brot aus dem Holzofen" in aus, aus
    assert "# Brot aus dem Holzofen\nWir backen seit 1987.\n## Sorten\n- Roggen\n- Dinkel\n" in aus, aus
    assert "zur Karte (karte.html)" in aus and "brot@example.invalid (mailto" not in aus, aus
    assert "Menü: Start (index.html) · Kontakt (kontakt.html)\nFuß: © Morgenrot" in aus and "color" not in aus and "fetch" not in aus, aus


def test_lange_texte_kommen_in_stuecken_und_keines_fehlt(geholt):
    absaetze = [f"Absatz {n}: " + "Mehl Wasser Salz " * 30 for n in range(60)]
    (geholt / "legacy/plans/lang.md").write_text("\n".join(absaetze) + "\n", encoding="utf-8")
    (geholt / "legacy/site/eng.js").write_text("x" * 5000 + "\n", encoding="utf-8")
    gelesen, werte = [], ["plans/lang.md"]
    while werte:
        code, aus = _legacy(geholt, *werte)
        assert code == 0 and len(aus) <= legacy.STUECK + 300, len(aus)
        gelesen += re.findall(r"^Absatz (\d+): .*Salz ?$", aus, re.M)
        weiter = re.search(r"weiter: werkbank\.py legacy (\S+) (\d+)\)", aus)
        werte = list(weiter.groups()) if weiter else []
    assert gelesen == [str(n) for n in range(60)]
    code, aus = _legacy(geholt, "eng.js")
    assert code == 0 and "(5000 Zeichen)" in aus and len(aus) < 400, aus


def test_der_backlog_zeigt_das_offene_zum_produkt_zuerst(geholt):
    code, aus = _legacy(geholt, "backlog")
    nummern = re.findall(r"^(BL-\d) \[(\w+)\]", aus, re.M)
    assert code == 0 and nummern == [("BL-2", "offen"), ("BL-3", "offen"), ("BL-5", "eingeplant"), ("BL-4", "erledigt"),
                                     ("BL-1", "erledigt"), ("BL-6", "erledigt")], aus
    assert "zu Kaskade 4 ausgehärtet (Stufe 9): a | b, danach geprüft" in _legacy(geholt, "BL-5")[1]
    code, aus = _legacy(geholt, "bl-2")
    assert code == 0 and "BL-2 aus legacy/plans/backlog.md" in aus, aus
    assert "Preise in site/preise.html fehlen: Das Roggenbrot steht ohne Preis da" in aus and "BL-3" not in aus, aus
    (geholt / "legacy/plans/backlog.md").write_text("- [x] Ofen\n- [ ] Preise [neu](a.md)\n", encoding="utf-8")
    code, aus = _legacy(geholt, "backlog")
    assert code == 0 and aus.index("Zeile 2 [offen] Preise neu") < aus.index("Zeile 1 [erledigt] Ofen"), aus


def test_ein_wort_findet_die_stellen_und_nichts_ausserhalb(geholt):
    (geholt / "geheim.txt").write_text("Roggen draussen\n", encoding="utf-8")
    code, aus = _legacy(geholt, "roggen")
    assert code == 0 and "legacy/site/index.html:5: " in aus and "legacy/plans/backlog.md:6: " in aus, aus
    assert "draussen" not in aus
    code, aus = _legacy(geholt, "../geheim.txt")
    assert code == 0 and "steht nirgends" in aus and "draussen" not in aus, aus
    code, aus = _legacy(geholt, "stil")
    assert code == 0 and "So heißen: legacy/site/stil.css" in aus, aus


# --- (5) (6) Zum Nachlesen, und wo es steht ---------------------------------------------------------------------------

def test_legacy_ist_nur_zum_nachlesen(geholt):
    (geholt / "src").mkdir()
    (geholt / "src/a.py").write_text("sorte = 'Roggen'\n", encoding="utf-8")
    with bausteine.kopie(geholt) as ort:
        assert (ort / "src/a.py").is_file() and not (ort / "legacy").exists()
    assert not [p for p in textmass.dateien(geholt) if p.startswith("legacy/")]
    _git(geholt, "add", "src")
    aus = subprocess.run(["git", "-C", str(geholt), "grep", "-n", "Roggen"], capture_output=True, encoding="utf-8",
                         env={**os.environ, "LC_ALL": "C"}).stdout
    assert "src/a.py:1:sorte" in aus and "Binary file legacy/site/index.html matches" in aus and "<li>" not in aus, aus


def test_ein_eigener_ordner_legacy_gehoert_zum_programm(git_repo):
    """Wer schon vorher einen Ordner dieses Namens hatte, dessen Tests finden ihn weiter."""
    _schreibe(git_repo, dateien={"legacy/kern.py": "x = 1\n", "legacy/lies.md": "x\n", "legacy/.gitattributes": "*.py text\n"})
    _git(git_repo, "add", "legacy")
    with bausteine.kopie(git_repo) as ort:
        assert (ort / "legacy/kern.py").is_file()
    assert textmass.dateien(git_repo) == ["legacy/lies.md"]


def test_stand_nennt_es_vor_der_ersten_kaskade(git_repo, frueher, capsys):
    assert stand.stand(git_repo) == 0 and "legacy" not in capsys.readouterr().out
    legacy.holen(git_repo, frueher, ja=True)
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert "Unter legacy/ liegt das alte Projekt (8 Dateien)" in aus and "fährst du werkbank.py legacy:" in aus, aus


@pytest.mark.parametrize("datei, saetze", [
    ("bootstrap/consultant.md", ["werkbank.py legacy holen <Ordner>", "`legacy/` liest du nur mit `werkbank.py legacy`",
                                 "Fehlt etwas, frag; erfinde nichts."]),
    ("doku/howto-lokal-mit-cline.md", ["legacy holen", "legacy backlog", "ohne Netz"])])
def test_briefing_und_howto_kennen_den_befehl(datei, saetze):
    pfad = KIT / datei
    if not pfad.is_file():
        pytest.skip("nur im Kit")
    text = " ".join(pfad.read_text(encoding="utf-8").split())
    assert not [s for s in saetze if s not in text]
