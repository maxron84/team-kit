#!/usr/bin/env python3
"""Welle S56 (Kit-BL-529, Kit-BL-530, Kit-BL-531, Kit-BL-421): install --lokal in einem Rutsch.

Der Owner am 2026-12-20 beim Einrichten eines neuen Projekts nach der Anleitung, zu den sechs Wegen in
team.config.sh: „Warum muss ich das noch selbst einstellen wenn ich das teamkit lokal installiere?“ Zur Zeile
Auslieferung in AGENTS.md: „Was kommt hier normalerweise rein? Beispiele?“ Zur Schlussmeldung des Installers: „Das ist
mir viel zu verbos. Kann das meiste davon nicht automatisch erledigt werden?“ Sein Entscheid: „A und dann alles löschen
und nochmal von vorne installieren, also ich per Hand.“

(1) Kit-BL-529: Eine Erstinstallation mit --lokal stellt die Wege aller sechs Rollen auf lokal, in team.config.sh und
    team.config.ps1. Ohne --lokal und im Update bleiben sie, wie sie sind.
(2) Kit-BL-531: Interaktiv fragt das Interview mit --lokal nur Zweck, Sprache, Technik und Auslieferung; den Rest
    (Ordner, Pruefbefehl, Kostenkonto, Commit-Modus) nimmt es mit der Vorgabe. Es traegt Zweck, Technik und
    Auslieferung in AGENTS.md ein, setzt fuer bash `stack = "bash"` in werkbank.toml und committet die Einrichtung
    selbst, aber nur bei einem sauberen Vorschlag (Kit-BL-318). Nicht-interaktiv bleibt alles wie bisher.
(3) Kit-BL-421: Die Schlussmeldung mit --lokal nennt keine Schritte fuer Claude Code mehr, nur den Berater.
(4) Kit-BL-530: Die Anleitung erklaert die vier Fragen mit Beispielen, auch die Auslieferung.
(5) Kit-BL-533: Beim Zweck zeigen Installer und Anleitung ein gewoehnliches Beispiel, nicht das Projekt des Owners.
    Der Owner dazu: „Und sehr wichtig ist mir dass weiterhin das cloud team nicht verändert wird!“ Ohne --lokal stellt
    das Interview weiter neun Fragen, mit allen Erklaerungen, ohne Commit und mit dem alten Schluss.

Die pwsh-Haelfte (install.ps1) ist blind geschrieben; hier steht sie am Quelltext, der Lauf in
plans/windows-nachweis.md.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_bl354_s5a_die_werkbank_im_kit as h5a  # noqa: E402

WURZEL = Path(__file__).resolve().parents[2]
ROLLEN = ("RALPH", "HARRY", "MARV", "FRANK", "AXEL", "ARCHITEKT")
ZWECK_TODO = "TODO: in AGENTS.md nachtragen — ein Satz, wofür es das Projekt gibt"
COMMIT = "chore: T.E.A.M. eingerichtet"
# Kit-BL-533, der Owner: „Als Beispiel im Installer bitte etwas gewöhnlicheres verwenden“
BEISPIEL = "Ein Python-Programm mit sqlite-Datenbank und HTML/CSS/JS als Bedienoberfläche im Browser."


def _lauf(ziel, *schalter, eingabe=None, umgebung_dazu=None):
    """install.sh wie ein Mensch (eingabe: die getippten Zeilen) oder wie ein Skript (eingabe None)."""
    umgebung = {k: v for k, v in os.environ.items()
                if not k.startswith(("TEAM_", "CLAUDE", "WERKBANK_")) and k != "OPENROUTER_API_KEY"}
    umgebung.update(umgebung_dazu or {})
    argv = [h5a.BASH, str(h5a.INSTALL), str(ziel), "--ohne-selbsttest", *schalter]
    if eingabe is None:
        argv.append("--nicht-interaktiv")
    # als Bytes: Unter Windows käme \n als \r\n an, und Enter wäre keine leere Antwort mehr
    r = subprocess.run(argv, capture_output=True, env=umgebung, input=(eingabe or "").encode("utf-8"), timeout=600)
    aus = re.sub(r"\x1b\[[0-9;]*m", "", (r.stdout + r.stderr).decode("utf-8", "replace").replace("\r\n", "\n"))
    assert r.returncode == 0, aus[-3000:]
    return aus


def _projekt(tmp_path, name="projekt"):
    h5a._nur_im_kit()
    return h5a._ziel(tmp_path, name)


def _zeile(agents, feld):
    m = re.search(rf"^\| {feld} \| (.*) \|$", agents, re.M)
    assert m, (feld, agents[:1200])
    return m.group(1)


def _wege_aus(text, art):
    """Die Wege der sechs Rollen in einer Konfiguration (art: sh oder ps1)."""
    wege = {}
    for r in ROLLEN:
        if art == "sh":
            m = re.search(rf'^TEAM_WEG_{r}="\$\{{TEAM_WEG_{r}:-(\w+)\}}"$', text, re.M)
        else:
            m = re.search(rf"^\$TEAM_WEG_{r} = Team-Wert 'TEAM_WEG_{r}' '(\w+)'$", text, re.M)
        wege[r] = m.group(1)
    return wege


def _wege(ziel):
    """Die Wege der sechs Rollen, je Konfiguration, die da ist."""
    return {art: _wege_aus((ziel / f"team.config.{art}").read_text(encoding="utf-8-sig"), art)
            for art in ("sh", "ps1") if (ziel / f"team.config.{art}").is_file()}


def _schluss(aus):
    return aus.split("Fertig — ")[-1]


# --- (1) und (2): interaktiv, vier Fragen, ein Commit --------------------------------------------------------------

def test_lokal_fragt_vier_fragen_und_committet_selbst(tmp_path):
    ziel = _projekt(tmp_path)
    aus = _lauf(ziel, "--lokal", "--nur-bash", eingabe="Zählt die Tore einer Liga.\n\n\n\n")
    assert "Aufnahme-Interview — vier Fragen (local kit)" in aus and "neun Fragen" not in aus, aus[:3000]
    assert f"Beispiel: {BEISPIEL}" in aus and "Fußballliga" not in aus, "Kit-BL-533"
    for frage in ("1. Wofür gibt es das Projekt?", "2. In welcher Sprache schreibt das Team dein Programm",
                  "3. Womit ist es gebaut?", "4. Wie kommt das Programm zu seinen Nutzern?"):
        assert frage in aus, frage
    for lang in ("In welchem Ordner liegt dein Programmcode?", "Gibt es EINEN Befehl, der zeigt",
                 "Auf welches Konto sollen die Kosten", "Den Ordner 'src/' gibt es in diesem Projekt nicht."):
        assert lang not in aus, lang
    agents = (ziel / "AGENTS.md").read_text(encoding="utf-8")
    assert agents.startswith("# AGENTS.md — projekt\n"), agents[:80]
    assert _zeile(agents, "Zweck") == "Zählt die Tore einer Liga."
    assert _zeile(agents, "Technik") == "Python 3 unter src/, Tests mit pytest"
    assert _zeile(agents, "Prüfbefehl") == f"`{h5a.PY} -m pytest -q tests`"
    assert _zeile(agents, "Auslieferung") == "Keine: läuft aus dem Ordner im Terminal, nur CLI."
    assert (ziel / "src").is_dir() and 'stack = "python"' in (ziel / "werkbank.toml").read_text(encoding="utf-8")
    assert _wege(ziel) == {"sh": dict.fromkeys(ROLLEN, "lokal")}
    assert "✓ Alle sechs Rollen laufen lokal: Ralph, Harry, Marv, Frank, Axel und der Architekt (Kit-BL-529)" in aus
    assert h5a._git(ziel, "log", "-1", "--format=%s") == COMMIT and h5a._git(ziel, "status", "--short") == ""
    schluss = _schluss(aus)
    assert f"✓ Committet: {h5a._git(ziel, 'log', '-1', '--format=%h %s')}" in schluss, schluss
    assert f'cd "{h5a.bash_pfad(ziel)}" && {h5a.PY} team/werkbank/werkbank.py consultant' in schluss, schluss
    for alt in ("Nächste Schritte", "TEAM_BUDGET_USD", "Opus", "--rollen-abschluss", "Der Zweck fehlt", "git -C"):
        assert alt not in schluss, alt
    assert len(schluss.splitlines()) <= 10, schluss


def test_lokal_mit_bash_und_eigenen_antworten(tmp_path):
    ziel = _projekt(tmp_path)
    technik = "Bash 5 unter src/, ruft git und sed auf, Tests mit pytest"
    auslieferung = "Als Release auf GitHub mit Archiv; die Version steht im CHANGELOG."
    aus = _lauf(ziel, "--lokal", "--nur-bash", eingabe=f"Ein Werkzeug | für das Terminal.\nbash\n{technik}\n"
                f"{auslieferung}\n")
    agents = (ziel / "AGENTS.md").read_text(encoding="utf-8")
    assert _zeile(agents, "Zweck") == "Ein Werkzeug / für das Terminal.", "ein | braeche die Tabelle"
    assert (_zeile(agents, "Technik"), _zeile(agents, "Auslieferung")) == (technik, auslieferung)
    assert _zeile(agents, "Prüfbefehl") == f"`{h5a.PY} -m pytest -q tests`", "auch fuer Bash immer pytest"
    toml = (ziel / "werkbank.toml").read_text(encoding="utf-8")
    assert 'stack = "bash"' in toml and 'stack = "python"' not in toml
    assert '✓ werkbank.toml: stack = "bash"' in aus
    assert h5a._git(ziel, "log", "-1", "--format=%s") == COMMIT and h5a._git(ziel, "status", "--short") == ""
    # Enter bei der Technik nimmt den Vorschlag, den der Installer aus der Sprache baut.
    zwei = _projekt(tmp_path, "zwei")
    _lauf(zwei, "--lokal", "--nur-bash", eingabe="Zweck.\nbash\n\n\n")
    assert _zeile((zwei / "AGENTS.md").read_text(encoding="utf-8"), "Technik") == "Bash 5 unter src/, Tests mit pytest"


def test_ein_zweiter_lauf_committet_nichts_fremdes(tmp_path):
    ziel = _projekt(tmp_path)
    _lauf(ziel, "--lokal", "--nur-bash", eingabe="Zählt Tore.\n\n\n\n")
    vorher = h5a._git(ziel, "rev-parse", "HEAD")
    with (ziel / "AGENTS.md").open("a", encoding="utf-8") as f:
        f.write("Eine eigene Zeile, noch nicht committet.\n")
    aus = _lauf(ziel, "--lokal", "--nur-bash", eingabe="Ein anderer Zweck.\n\n\n\n")
    assert h5a._git(ziel, "rev-parse", "HEAD") == vorher, "die alte Pfadliste darf nichts committen"
    assert h5a._git(ziel, "status", "--short") == "M AGENTS.md"
    for falsch in ("✓ Committet", "Alle sechs Rollen laufen lokal", "Zweck eingetragen"):
        assert falsch not in aus, falsch
    assert _zeile((ziel / "AGENTS.md").read_text(encoding="utf-8"), "Zweck") == "Zählt Tore."


def test_mit_vorher_geaenderter_datei_committet_er_nicht_selbst(tmp_path):
    ziel = _projekt(tmp_path)
    (ziel / ".gitignore").write_text("x\n", encoding="utf-8")
    h5a._git(ziel, "add", ".gitignore")
    h5a._git(ziel, "commit", "-qm", "gitignore")
    (ziel / ".gitignore").write_text("x\ny\n", encoding="utf-8")
    aus = _lauf(ziel, "--lokal", "--nur-bash", eingabe="Zählt Tore.\n\n\n\n")
    assert h5a._git(ziel, "log", "-1", "--format=%s") == "gitignore", "kein Commit ueber eine fremde Aenderung"
    schluss = _schluss(aus)
    assert "Committen, genau das, was die Einrichtung angelegt hat (Kit-BL-318):" in schluss, schluss
    assert "Im Commit, aber schon VORHER geändert" in schluss and "--pathspec-from-file" in schluss
    assert "✓ Committet" not in schluss


@pytest.mark.parametrize("text,sauber", [
    ('    git -C "/p" add --pathspec-file-nul --pathspec-from-file="/p/.git/team-commit-pfade"\n'
     "    (12 Pfade — genau, was der Installer geändert hat; Kit-BL-318)", True),
    ("    Nichts zu committen — der Installer hat im Arbeitsbaum nichts geändert.", False),
    # Ohne Python 3.11 nennt der Installer nur, wie man hinsieht; eine alte Pfadliste darf er dann nicht committen.
    ('    git -C "/p" status    # erst ansehen: nur die Dateien des T.E.A.M. gehoeren hinein', False),
    ("    (3 Pfade — …; Kit-BL-318)\n    ACHTUNG: Kein Vorher-Stand — …", False),
    ("    (3 Pfade — …; Kit-BL-318)\n    Nicht im Commit — lag schon vorher geändert …", False),
    ("    (3 Pfade — …; Kit-BL-318)\n    Im Commit, aber schon VORHER geändert — …", False),
])
def test_nur_ein_sauberer_vorschlag_wird_committet(text, sauber):
    h5a._nur_im_kit()
    funktion = re.search(r"^vorschlag_sauber\(\) \{.*?^\}$", h5a.INSTALL.read_text(encoding="utf-8"),
                         re.M | re.S).group(0)
    r = subprocess.run([h5a.BASH, "-c", funktion + '\nvorschlag_sauber "$1"', "probe", text], capture_output=True)
    assert (r.returncode == 0) is sauber, (text, r.returncode, r.stderr)


# --- (2) nicht-interaktiv wie bisher, (1) ohne --lokal und im Update unberuehrt ----------------------------------

def test_lokal_ohne_mensch_bleibt_beim_alten(tmp_path):
    ziel = _projekt(tmp_path)
    aus = _lauf(ziel, "--lokal")
    assert "Aufnahme-Interview — neun Fragen" in aus and "vier Fragen" not in aus
    agents = (ziel / "AGENTS.md").read_text(encoding="utf-8")
    assert _zeile(agents, "Zweck") == ZWECK_TODO
    assert _zeile(agents, "Technik") == _zeile(agents, "Auslieferung") == "TODO: in AGENTS.md nachtragen"
    assert "TODO" in _zeile(agents, "Prüfbefehl")
    assert _wege(ziel) == {"sh": dict.fromkeys(ROLLEN, "lokal"), "ps1": dict.fromkeys(ROLLEN, "lokal")}
    assert h5a._git(ziel, "log", "-1", "--format=%s") == "init", "ohne Mensch committet er nicht"
    schluss = _schluss(aus)
    assert "Committen, genau das, was die Einrichtung angelegt hat (Kit-BL-318):" in schluss
    assert "Der Zweck fehlt" in schluss and f'codium "{h5a.bash_pfad(ziel)}/AGENTS.md"' in schluss
    assert "Nächste Schritte" not in schluss and "TEAM_BUDGET_USD" not in schluss
    # Ueber die Umgebung kommen Zweck, Sprache und Auslieferung auch ohne Mensch an.
    zwei = _projekt(tmp_path, "zwei")
    _lauf(zwei, "--lokal", "--nur-bash", umgebung_dazu={"TEAM_INIT_ZWECK": "Zählt Tore.", "TEAM_INIT_SPRACHE": "bash",
                                                       "TEAM_INIT_DEPLOY": "Als APK zum Installieren auf dem Handy."})
    agents = (zwei / "AGENTS.md").read_text(encoding="utf-8")
    assert (_zeile(agents, "Zweck"), _zeile(agents, "Auslieferung")) == (
        "Zählt Tore.", "Als APK zum Installieren auf dem Handy.")
    assert 'stack = "bash"' in (zwei / "werkbank.toml").read_text(encoding="utf-8")


def test_ohne_lokal_bleiben_wege_und_schluss(tmp_path):
    ziel = _projekt(tmp_path)
    aus = _lauf(ziel)
    assert _wege(ziel) == {"sh": dict.fromkeys(ROLLEN, "entfernt"), "ps1": dict.fromkeys(ROLLEN, "entfernt")}
    assert "Nächste Schritte im Zielprojekt" in _schluss(aus) and "Alle sechs Rollen" not in aus
    # Kit-BL-529: Ein Update fasst die Wege nicht an, auch nicht, wenn es die Werkbank nachholt.
    h5a._git(ziel, "add", "-A")
    h5a._git(ziel, "commit", "-qm", "eingerichtet")
    aus = _lauf(ziel, "--update", "--lokal")
    assert (ziel / "team" / "werkbank" / "werkbank.py").is_file(), aus[-2000:]
    assert _wege(ziel) == {"sh": dict.fromkeys(ROLLEN, "entfernt"), "ps1": dict.fromkeys(ROLLEN, "entfernt")}
    assert "Alle sechs Rollen" not in aus


def test_ohne_lokal_fragt_das_interview_weiter_neun_fragen(tmp_path):
    """Kit-BL-533: Das Cloud-Team bleibt, wie es ist. Interaktiv ohne --lokal: neun Fragen samt Erklaerungen, die
    Rueckfrage zu src/, CLAUDE.md, die Wege auf entfernt, kein Commit und der alte Schluss."""
    ziel = _projekt(tmp_path)
    # Projektname, Programmcode, Rueckfrage zu src/, Tests, Plaene, weiterer Code, Pruefbefehl, Technik, Konten,
    # Commit-Modus
    antworten = ("liga", "", "", "", "", "", "python3 -m pytest -q tests", "Python 3 unter src/, Tests mit pytest",
                 "", "")
    aus = _lauf(ziel, eingabe="\n".join(antworten) + "\n")
    assert "Aufnahme-Interview — neun Fragen" in aus and "vier Fragen" not in aus
    for lang in ("In welchem Ordner liegt dein Programmcode?", "Gibt es EINEN Befehl, der zeigt",
                 "Auf welches Konto sollen die Kosten", "Den Ordner 'src/' gibt es in diesem Projekt nicht."):
        assert lang in aus, lang
    assert not (ziel / "AGENTS.md").exists()
    claude = (ziel / "CLAUDE.md").read_text(encoding="utf-8")
    assert claude.startswith("# CLAUDE.md — liga\n"), claude[:80]
    assert "| Tech-Stack | Python 3 unter src/, Tests mit pytest |" in claude
    assert "| Deploy | TODO: in CLAUDE.md nachtragen |" in claude
    sh = (ziel / "team.config.sh").read_text(encoding="utf-8")
    assert 'TEAM_SMOKE_TEST="${TEAM_SMOKE_TEST:-python3 -m pytest -q tests}"' in sh
    assert _wege(ziel) == {"sh": dict.fromkeys(ROLLEN, "entfernt"), "ps1": dict.fromkeys(ROLLEN, "entfernt")}
    assert h5a._git(ziel, "log", "-1", "--format=%s") == "init", "ohne --lokal committet er nicht selbst"
    schluss = _schluss(aus)
    assert "Nächste Schritte im Zielprojekt" in schluss and "Weiter mit dem Berater" not in schluss


# --- (4) die Anleitung ---------------------------------------------------------------------------------------------

def test_die_anleitung_erklaert_die_vier_fragen():
    pfad = WURZEL / "doku" / "howto-lokal-mit-cline.md"
    if not pfad.is_file():
        pytest.skip("Die Anleitung liegt nur im Kit.")
    howto = " ".join(pfad.read_text(encoding="utf-8").split())
    for satz in ("### Vier Fragen, der Rest geht von selbst",
                 f"| 1. Zweck | ein Satz, wofür es das Projekt gibt | {BEISPIEL} |",
                 f"| Zweck | {BEISPIEL} |",
                 # Welle S75 (Kit-BL-395): dazu js, eine Seite im Browser
                 "| 2. Sprache | `python`, `bash`, `js` (eine Seite im Browser), `php` (Seiten auf dem Server, mit "
                 "MariaDB), `flutter` (eine App für Handy und Browser) oder `powershell` (ein Programm für das "
                 "Terminal, vor allem unter Windows); kennt der Installer die "
                 "Antwort nicht, fragt er noch einmal | Enter (`python`) |",  # seit S84a, S92, S113
                 "| 4. Auslieferung | wie das Programm zu seinen Nutzern kommt | Enter (Keine: läuft aus dem Ordner im "
                 "Terminal, nur CLI.) |",
                 "| Prüfbefehl | `python3 -m pytest -q tests`, unter Windows `python -m pytest -q tests`;",
                 "| Rollen | alle sechs auf `lokal`: Ralph, Harry, Marv, Frank, Axel und der Architekt |",
                 "committet die Einrichtung selbst.",
                 # Kit-BL-530, der Owner zur Auslieferung: „Was kommt hier normalerweise rein? Beispiele?“
                 "| ein Python-Paket für andere | `Als Paket über pip; die Version steht im CHANGELOG.` |",
                 "| ein Programm zum Herunterladen | `Als Release auf GitHub mit Archiv; die Version steht im "
                 "CHANGELOG.` |",
                 "| eine Android-App | `Als APK zum Installieren auf dem Handy.` |",
                 "## 3. Nachsehen, was eingetragen ist",
                 "## 4. Wenn der Installer nicht selbst committet hat",
                 "git -C $HOME\\Projects\\NAME commit -am \"docs: Zweck eingetragen\"; \"Exit $LASTEXITCODE\"",
                 # Kit-BL-532, der Owner: „Ich möchte dann jetzt fussball liga löschen und neu installieren. Ist der
                 # Löschvorgang auch in der Doku vermerkt?“
                 "### Von vorn anfangen",
                 "cd ~ && rm -rf ~/Projects/NAME; echo \"Exit $?\"",
                 "cd $HOME; Remove-Item -Recurse -Force $HOME\\Projects\\NAME; Test-Path $HOME\\Projects\\NAME"):
        assert satz in howto, satz
    for alt in ("drei Dateien einstellen", "Die Punkte 5 bis 7 dort gelten für Claude Code", "Fußballliga",
                "ersetzt du `'entfernt'` durch `'lokal'`"):
        assert alt not in howto, alt


# --- Die pwsh-Haelfte am Quelltext (blind; der Lauf steht in plans/windows-nachweis.md) -----------------------------

def _ps1():
    pfad = WURZEL / "pwsh" / "install.ps1"
    if not pfad.is_file():
        pytest.skip("install.ps1 liegt nur im Kit.")
    return pfad.read_text(encoding="utf-8-sig")


def test_die_pwsh_haelfte_steht_wie_die_bash_haelfte():
    ps1, sh = _ps1(), h5a.INSTALL.read_text(encoding="utf-8")
    still_sh = re.search(r'^LOKAL_STILL="([^"]+)"$', sh, re.M).group(1).split()
    still_ps1 = re.findall(r"'(\w+)'", re.search(r"^\$script:LokalStill = @\(([^)]*)\)", ps1, re.M).group(1))
    assert still_sh == still_ps1 == ["PROJEKT", "PRODUKTIVCODE", "TEST_ORDNER", "PLAN_ORDNER", "WEITERER_CODE",
                                     "SMOKE_TEST", "DOMAENEN", "COMMIT_MODUS"]
    for teil in ("if ($Lokal -and ($script:LokalStill -contains $Name)) { return $Vorgabe }",
                 "if ($Lokal) { return }  # Kit-BL-531",
                 'Kopf "Aufnahme-Interview — vier Fragen (local kit)"',
                 "$Zweck = Frage 'ZWECK' 'Zweck' ''",
                 '"   Beispiel: Ein Python-Programm mit sqlite-Datenbank und HTML/CSS/JS als Bedienoberflaeche",',
                 "$Sprache = Sprache-Klaeren (Frage 'SPRACHE' 'Sprache' 'python')",
                 "$Deploy = Frage 'DEPLOY' 'Auslieferung' $deployVorgabe",
                 "$deployVorgabe = 'Keine: läuft aus dem Ordner im Terminal, nur CLI.'",
                 "$TechStack $Deploy 'keine' `",
                 "if (-not $Interaktiv -or $Lokal) {  # Kit-BL-531",
                 "Werkbank-Wege-Lokal $datei  # Kit-BL-529",
                 "if ($tomlNeu -and $Sprache -and $Sprache -ne 'python') {  # Kit-BL-531",
                 "$text.Contains('Kit-BL-318)') -and -not $text.Contains('ACHTUNG')",
                 "-not $text.Contains('Nicht im Commit') -and -not $text.Contains('schon VORHER')",
                 "& git -C $Ziel commit -q -m $nachricht --pathspec-file-nul \"--pathspec-from-file=$pfade\"",
                 "Write-Host \"    cd `\"$Ziel`\"; $pyKurz team/werkbank/werkbank.py consultant\"",
                 "}  # Kit-BL-531: Ende des Schlusses ohne -Lokal"):
        assert teil in ps1, teil
    # Was ersetzt wird, steht so in den Vorlagen.
    zweck = re.search(r"^ +\$zweckTodo = '([^']+)'$", ps1, re.M).group(1)
    assert "if (Ersetze-Einmal (Join-Path $Ziel $Regeln) $zweckTodo $zweckZeile) {" in ps1
    assert zweck == ZWECK_TODO and zweck in (WURZEL / "bootstrap" / "AGENTS.md.vorlage").read_text(encoding="utf-8")
    assert 'stack = "python"' in (WURZEL / "bootstrap" / "werkbank.toml").read_text(encoding="utf-8")
    # Der Schluss mit -Lokal nennt keine Schritte fuer Claude Code.
    anfang = ps1.index("Sage-Bahnen  # Kit-BL-525\nif ($Lokal) {")
    lokal = "\n".join(z for z in ps1[anfang:ps1.index("} else {\nWrite-Host @\"", anfang)].splitlines()
                      if not z.lstrip().startswith("#"))
    assert "Weiter mit dem Berater" in lokal, lokal[:300]
    for alt in ("Opus", "TEAM_BUDGET_USD", "--rollen-abschluss", "notepad"):
        assert alt not in lokal, alt


def _ps_ausdruck(ausdruck, r):
    """Wertet einen PowerShell-Ausdruck aus Literalen und $r mit + aus (genug fuer die zwei Muster)."""
    wert = ""
    for teil in re.findall(r"'(?:[^']|'')*'|\"[^\"]*\"|\$r", ausdruck):
        if teil == "$r":
            wert += r
        elif teil.startswith("'"):
            wert += teil[1:-1].replace("''", "'")
        else:
            assert "$" not in teil and "`" not in teil, teil
            wert += teil[1:-1]
    return wert


def test_die_muster_der_pwsh_haelfte_stellen_die_wege_um():
    """Die zwei Muster aus Werkbank-Wege-Lokal, mit Pythons re auf die Konfigurationen des Kits angewandt."""
    ps1 = _ps1()
    funktion = ps1[ps1.index("function Werkbank-Wege-Lokal {"):ps1.index("function Ersetze-Einmal {")]
    r = re.search(r"\$r = '([^']+)'", funktion).group(1)
    muster = [_ps_ausdruck(m, r) for m in re.findall(r"\[regex\]::Replace\(\$text, (.+?),\s*'\$\{1\}lokal\$\{2\}'\)",
                                                     funktion, re.S)]
    assert len(muster) == 2, funktion
    for rel, art in (("bash/entry/team.config.sh", "sh"), ("pwsh/entry/team.config.ps1", "ps1")):
        text = (WURZEL / rel).read_text(encoding="utf-8-sig")
        for m in muster:
            text = re.sub(m, r"\g<1>lokal\g<2>", text)
        assert _wege_aus(text, art) == dict.fromkeys(ROLLEN, "lokal"), rel
