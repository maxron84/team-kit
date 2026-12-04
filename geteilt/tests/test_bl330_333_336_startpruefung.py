#!/usr/bin/env python3
"""BL-330, BL-333, BL-336: die gemeinsame Startpruefung — was die
Vollautomatik beim Start nicht pruefte.

DREI MELDUNGEN AUS `Feld G`, EIN HAKEN
    BL-333  Ralph baute acht Stufen auf einem Plan, der nicht im Git lag; die
            Ralph-Phase warnte als einzige nicht vor einem schmutzigen Baum,
            und ein `git stash` nahm fremde Arbeit mit. Schwerer als gemeldet:
            Der Beginn einer Kaskade ist der Add-Commit ihres Plans — ein erst
            im Closeout committeter Plan liess jedes Log des Laufs aelter als
            die Kaskade aussehen.
    BL-336  Die Vollautomatik startete ohne Red-Team-Fokus und sagte es erst
            im Abschlussbericht; nach einer Pause bekam Marv keinen.
    BL-330  Sie startete, obwohl die Aushaertungs-Sitzung nicht gebucht war.

WAS GEBAUT IST (Entscheide des Owners, 2026-12-04: wie empfohlen)
    `team/tools/startpruefung.py` sammelt erst alle Befunde und entscheidet
    dann: Plan nicht im Git oder vom HEAD abweichend und fehlender Fokus
    brechen mit Exit 2 ab („Kein Lauf gestartet — nichts gekostet"), ausser
    mit `TEAM_REDTEAM_OHNE_FOKUS=1`; schmutziger Baum, wortgleicher Fokus und
    ungebuchte Aushaertung warnen (3) und kehren im Abschlussbericht wieder.
    Der Fokus eines unterbrochenen Laufs steht im Phasen-Zeiger. Ralph prueft
    den Plan selbst (Einzel- und Halbautomatik), warnt einmal vor einem
    schmutzigen Baum und zaehlt `git stash list` um den Aufruf.

HARNISCH
    `conftest.py` setzt `TEAM_REDTEAM_OHNE_FOKUS=1` fuer jeden Test — die
    Vollautomatik-Fixtures laufen ohne Fokus. Wer den Abbruch prueft, nimmt
    den Schalter hier ausdruecklich weg.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_bl241_fixphase_hat_einen_eigenen_einstieg as h241  # noqa: E402
import test_bl247_ledger_traegt_die_messung as h247  # noqa: E402
import test_bl301_stufe_ohne_planblock as h301  # noqa: E402
from conftest import BASH, kit_pfad, verlange_bash, verlange_pwsh  # noqa: E402

WERKZEUG = kit_pfad("tools", "startpruefung.py")
PLAN = "plans/team-kaskade-2-naehte.md"
FOKUS_NAMEN = ("TEAM_REDTEAM_FOCUS", "TEAM_REDTEAM_FOCUS_2",
               "TEAM_REDTEAM_OHNE_FOKUS", "TEAM_VOLLAUTOMATIK_AB_PHASE",
               "CLAUDECODE", "CLAUDE_CODE_SESSION_ID")
# Das Muster, das die Bibliotheken setzen — hier genuegt der Kern.
LAUFZEIT = r"^(\.team-logs/|\.ralph-logs/|\.ralph-state$|\.vollautomatik-state$)"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True,
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace")


def _umgebung(**zusatz):
    umgebung = {k: v for k, v in os.environ.items() if k not in FOKUS_NAMEN}
    umgebung.update(zusatz)
    return umgebung


# --- Das Werkzeug ------------------------------------------------------------

def _repo(tmp_path, plan_committet=True):
    repo = tmp_path / "repo"
    (repo / "plans").mkdir(parents=True)
    for befehl in (["init", "-q"], ["config", "user.email", "t@l"],
                   ["config", "user.name", "T"]):
        _git(repo, *befehl)
    (repo / ".ralph-plan").write_text(PLAN + "\n", encoding="utf-8")
    (repo / "plans" / "backlog.md").write_text("# Backlog\n", encoding="utf-8")
    (repo / ".gitignore").write_text(".ralph-plan\n", encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "start")
    (repo / PLAN).write_text("# Plan\nRALPH_CAP=3\n", encoding="utf-8")
    if plan_committet:
        _git(repo, "add", PLAN)
        _git(repo, "commit", "-qm", "plan")
    return repo


def _pruefe(repo, *args, **zusatz):
    zusatz.setdefault("TEAM_GUARD_LAUFZEIT", LAUFZEIT)
    r = subprocess.run([sys.executable, str(WERKZEUG), *args], cwd=repo,
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env=_umgebung(**zusatz))
    return r.returncode, r.stdout + r.stderr


def _voll(repo, phase="1", **zusatz):
    return _pruefe(repo, "vollautomatik", "--ab-phase", phase, **zusatz)


def test_ein_ungetrackter_plan_bricht_ab(tmp_path):
    """BL-333 (1): Der Feldfall — der Plan lag nicht im Git."""
    repo = _repo(tmp_path, plan_committet=False)
    rc, aus = _voll(repo, TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 2, aus
    assert f"{PLAN} liegt nicht im Git" in aus, aus
    assert f"git add -- {PLAN}" in aus, aus
    assert "Kein Lauf gestartet — nichts gekostet" in aus, aus


def test_ein_geaenderter_plan_bricht_ab(tmp_path):
    repo = _repo(tmp_path)
    with open(repo / PLAN, "a", encoding="utf-8") as datei:
        datei.write("## Stufe 1\n")
    rc, aus = _voll(repo, TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 2 and "weicht vom letzten Commit ab" in aus, aus


def test_ein_fehlender_plan_bleibt_ralphs_fehler(tmp_path):
    """Die Vollautomatik-Fixtures zeigen auf einen Plan, den es nicht gibt;
    das bleibt Ralphs bisheriger Fehler, kein Abbruch der Startpruefung."""
    repo = _repo(tmp_path)
    (repo / ".ralph-plan").write_text("plans/gibt-es-nicht.md\n", encoding="utf-8")
    rc, aus = _voll(repo, TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 0, aus


def test_ralph_prueft_nur_den_plan(tmp_path):
    repo = _repo(tmp_path, plan_committet=False)
    rc, aus = _pruefe(repo, "plan")
    assert rc == 2 and "Kein Aufruf, keine Kosten" in aus, aus
    _git(repo, "add", PLAN)
    _git(repo, "commit", "-qm", "plan")
    rc, aus = _pruefe(repo, "plan")
    assert (rc, aus) == (0, ""), aus


def test_ohne_fokus_bricht_ab(tmp_path):
    """BL-336 (1): Phase 2 und 3 stehen an, der Fokus fehlt."""
    rc, aus = _voll(_repo(tmp_path))
    assert rc == 2, aus
    assert "Kein Red-Team-Fokus" in aus and "TEAM_REDTEAM_FOCUS" in aus, aus
    assert "TEAM_REDTEAM_OHNE_FOKUS=1" in aus, aus
    assert "Red-Team-Fokus beim Start: FEHLT" in aus, aus


def test_der_zweite_fokus_ersetzt_den_ersten_nicht(tmp_path):
    rc, aus = _voll(_repo(tmp_path), TEAM_REDTEAM_FOCUS_2="Naht B")
    assert rc == 2 and "TEAM_REDTEAM_FOCUS_2 bestellt nur den zweiten" in aus, aus


def test_ohne_fokus_auf_ansage(tmp_path):
    rc, aus = _voll(_repo(tmp_path), TEAM_REDTEAM_OHNE_FOKUS="1")
    assert rc == 0, aus
    assert "Red-Team-Fokus beim Start: ohne Fokus auf Ansage" in aus, aus


def test_ab_phase_4_braucht_keinen_fokus(tmp_path):
    rc, aus = _voll(_repo(tmp_path, plan_committet=False), "4")
    assert rc == 0 and "nicht noetig (Start bei Phase 4)" in aus, aus


def test_ein_wortgleicher_fokus_zu_einem_anderen_plan_wird_gewarnt(tmp_path):
    """BL-284 beim Start statt erst im Sweep."""
    repo = _repo(tmp_path)
    (repo / ".team-logs").mkdir()
    (repo / ".team-logs" / "fokus-harry.txt").write_text(
        "gesetzt\nplans/team-kaskade-1-alt.md\nNaht A\n", encoding="utf-8")
    rc, aus = _voll(repo, TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 3 and "wortgleich der Fokus zu plans/team-kaskade-1-alt.md" in aus, aus
    rc, aus = _voll(repo, TEAM_REDTEAM_FOCUS="Naht B")
    assert rc == 0, aus


def test_ein_uebernommener_fokus_ist_kein_wortgleicher(tmp_path):
    repo = _repo(tmp_path)
    (repo / ".team-logs").mkdir()
    (repo / ".team-logs" / "fokus-harry.txt").write_text(
        "gesetzt\nplans/team-kaskade-1-alt.md\nNaht A\n", encoding="utf-8")
    rc, aus = _pruefe(repo, "vollautomatik", "--ab-phase", "3",
                      "--fokus-uebernommen", TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 0, aus
    assert "aus dem unterbrochenen Lauf übernommen" in aus, aus


def test_ein_schmutziger_baum_wird_einmal_gewarnt(tmp_path):
    """BL-333 (2): uebrige schmutzige Pfade, ohne Laufzeitdateien."""
    repo = _repo(tmp_path)
    (repo / "plans" / "backlog.md").write_text("# Backlog\n- neu\n",
                                               encoding="utf-8")
    (repo / ".team-logs").mkdir()
    (repo / ".team-logs" / "lauf.log").write_text("x\n", encoding="utf-8")
    rc, aus = _voll(repo, TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 3, aus
    assert "NICHT sauber" in aus and "plans/backlog.md" in aus, aus
    assert ".team-logs" not in aus, aus


def test_ein_sauberer_baum_mit_fokus_bleibt_still(tmp_path):
    """Gegenprobe: Eine Meldung, die immer kommt, ist keine (BL-14)."""
    rc, aus = _voll(_repo(tmp_path), TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 0, aus
    assert aus.strip() == "Red-Team-Fokus beim Start: gesetzt (TEAM_REDTEAM_FOCUS)", aus


# --- BL-330: die ungebuchte Aushaertung --------------------------------------

def _mit_sitzungen(tmp_path, aushaertung_gebucht):
    """Die Skizze fuer Kaskade 2 ist gebucht, die Aushaertung — die juengste
    Sitzung, vor fuenf Minuten — je nach Fall."""
    repo = _repo(tmp_path)
    heim = tmp_path / "heim"
    ordner = (heim / ".claude" / "projects"
              / h247.kosten.projekt_ordnername(str(repo.resolve())))
    h247._sitzung(ordner / "aaaa0001-skizze.jsonl", antworten=2, stunden=5)
    rc, out, err = h247._buchen(repo, heim, "10.0000", "--transkript",
                                "aaaa0001-skizze", "--bis", h247._zeit(30),
                                kaskade="2")
    assert rc == 0, out + err
    aushaertung = h247._sitzung(ordner / "bbbb0002-aushaertung.jsonl",
                                antworten=2)
    h247._alter(aushaertung, 5 / 60)
    if aushaertung_gebucht:
        rc, out, err = h247._buchen(repo, heim, "4.0000", "--transkript",
                                    "bbbb0002-aushaertung", "--addieren",
                                    kaskade="2")
        assert rc == 0, out + err
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "ledger")
    return repo, heim


def test_die_ungebuchte_aushaertung_wird_gewarnt(tmp_path):
    repo, heim = _mit_sitzungen(tmp_path, aushaertung_gebucht=False)
    rc, aus = _voll(repo, TEAM_REDTEAM_FOCUS="Naht A", HOME=str(heim),
                    USERPROFILE=str(heim))
    assert rc == 3, aus
    assert "Kaskade 2" in aus and "bbbb0002-aushaertung" in aus, aus
    assert "NICHT gebucht" in aus and "Kit-BL-330" in aus, aus


def test_die_gebuchte_aushaertung_bleibt_still(tmp_path):
    repo, heim = _mit_sitzungen(tmp_path, aushaertung_gebucht=True)
    rc, aus = _voll(repo, TEAM_REDTEAM_FOCUS="Naht A", HOME=str(heim),
                    USERPROFILE=str(heim))
    assert rc == 0, aus


def test_ohne_transkript_bleibt_es_still(tmp_path):
    repo = _repo(tmp_path)
    heim = tmp_path / "leeres-heim"
    heim.mkdir()
    rc, aus = _voll(repo, TEAM_REDTEAM_FOCUS="Naht A", HOME=str(heim),
                    USERPROFILE=str(heim))
    assert rc == 0, aus


# --- Die Vollautomatik, beide Bahnen -----------------------------------------

def _vollautomatik(tmp_path, bahn):
    if bahn == "bash":
        verlange_bash()
        repo = h241._bash_projekt(tmp_path)
    else:
        verlange_pwsh()
        repo = h241._pwsh_projekt(tmp_path)
    shutil.copy(WERKZEUG, repo / "team" / "tools" / "startpruefung.py")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "startpruefung")
    return repo


def _stub(repo, bahn, rolle, zeile):
    if bahn == "bash":
        datei = repo / f"{rolle}.sh"
        datei.write_text(f'#!/usr/bin/env bash\necho "{zeile}"\nexit 3\n',
                         encoding="utf-8", newline="\n")
        datei.chmod(0o755)
    else:
        (repo / f"{rolle}.ps1").write_text(
            f'[Console]::Out.WriteLine("{zeile}")\nexit 3\n',
            encoding="utf-8-sig")


def _starte(repo, bahn, **zusatz):
    umgebung = _umgebung(TEAM_BUDGET_USD="99", **zusatz)
    if bahn == "bash":
        befehl = [BASH, "./vollautomatik.sh"]
    else:
        befehl = ["pwsh", "-NoProfile", "-NonInteractive", "-File",
                  "./vollautomatik.ps1"]
    r = subprocess.run(befehl, cwd=repo, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=umgebung,
                       timeout=300)
    return r.returncode, r.stdout + r.stderr


BAHNEN = ("bash", "pwsh")


@pytest.mark.parametrize("bahn", BAHNEN)
def test_ohne_fokus_startet_kein_lauf(tmp_path, bahn):
    """BL-336 (a). Vorher: Exit 0, beide Sweeps mit dem Grundauftrag."""
    rc, aus = _starte(_vollautomatik(tmp_path, bahn), bahn)
    assert rc == 2, aus
    assert "TEAM_REDTEAM_FOCUS" in aus and "TEAM_REDTEAM_OHNE_FOKUS=1" in aus, aus
    assert "STUB ralph" not in aus, aus


@pytest.mark.parametrize("bahn", BAHNEN)
def test_ohne_fokus_auf_ansage_faehrt_der_lauf(tmp_path, bahn):
    """BL-336 (b): Die Startzeile sagt, wie gestartet wurde."""
    rc, aus = _starte(_vollautomatik(tmp_path, bahn), bahn,
                      TEAM_REDTEAM_OHNE_FOKUS="1")
    assert rc == 0, aus
    assert "Red-Team-Fokus beim Start: ohne Fokus auf Ansage" in aus, aus
    assert "STUB ralph" in aus, aus


@pytest.mark.parametrize("bahn", BAHNEN)
def test_nur_die_fixphase_braucht_keinen_fokus(tmp_path, bahn):
    """BL-336 (c)."""
    rc, aus = _starte(_vollautomatik(tmp_path, bahn), bahn,
                      TEAM_VOLLAUTOMATIK_AB_PHASE="4")
    assert rc == 0, aus
    assert "STUB ralph" not in aus and "STUB frank" in aus, aus


@pytest.mark.parametrize("bahn", BAHNEN)
def test_der_wortgleiche_fokus_steht_vor_phase_1(tmp_path, bahn):
    """BL-336 (d). Vorher stand der Befund erst im Sweep."""
    repo = _vollautomatik(tmp_path, bahn)
    (repo / ".team-logs" / "fokus-harry.txt").write_text(
        "gesetzt\nplans/ralph-kaskade-0-alt.md\nNaht A\n", encoding="utf-8")
    rc, aus = _starte(repo, bahn, TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 0, aus
    assert "wortgleich" in aus and "=== PHASE 1" in aus, aus
    assert aus.index("wortgleich") < aus.index("=== PHASE 1"), aus


@pytest.mark.parametrize("bahn", BAHNEN)
def test_die_wiederaufnahme_gibt_marv_den_fokus_des_laufs(tmp_path, bahn):
    """BL-336 (e): Pause nach Phase 2, Neustart ohne Variable. Vorher lief
    Marv mit dem Grundauftrag (VERFALLEN)."""
    repo = _vollautomatik(tmp_path, bahn)
    zeile = ('STUB marv fokus=$TEAM_REDTEAM_FOCUS' if bahn == "bash"
             else 'STUB marv fokus=$env:TEAM_REDTEAM_FOCUS')
    _stub(repo, bahn, "marv", zeile)
    (repo / ".vollautomatik-state").write_text(
        "3\nplans/ralph-kaskade-1-produkt.md|5\nNaht B\n", encoding="utf-8")
    rc, aus = _starte(repo, bahn)
    assert rc == 0, aus
    assert "STUB marv fokus=Naht B" in aus, aus
    assert "aus dem unterbrochenen Lauf übernommen" in aus, aus


@pytest.mark.parametrize("bahn", BAHNEN)
def test_der_zeiger_traegt_den_fokus_des_laufs(tmp_path, bahn):
    """Die andere Haelfte von (e): Ein Lauf, der nach Phase 1 pausiert,
    schreibt seinen Fokus in den Zeiger."""
    repo = _vollautomatik(tmp_path, bahn)
    if bahn == "bash":
        (repo / "harry.sh").write_text('#!/usr/bin/env bash\nexit 42\n',
                                       encoding="utf-8", newline="\n")
        (repo / "harry.sh").chmod(0o755)
    else:
        (repo / "harry.ps1").write_text("exit 42\n", encoding="utf-8-sig")
    rc, aus = _starte(repo, bahn, TEAM_REDTEAM_FOCUS="Naht C")
    assert rc == 42, aus
    zeilen = (repo / ".vollautomatik-state").read_text(
        encoding="utf-8-sig").splitlines()
    assert zeilen[0] == "2" and zeilen[2:] == ["Naht C"], zeilen


@pytest.mark.parametrize("bahn", BAHNEN)
def test_ein_ungetrackter_plan_startet_keinen_bau(tmp_path, bahn):
    """BL-333 (e). Vorher: Exit 0, Ralph baute."""
    repo = _vollautomatik(tmp_path, bahn)
    (repo / "plans" / "ralph-kaskade-1-produkt.md").write_text(
        "# Plan\nRALPH_CAP=5\n", encoding="utf-8")
    rc, aus = _starte(repo, bahn, TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 2, aus
    assert "liegt nicht im Git" in aus and "STUB ralph" not in aus, aus


@pytest.mark.parametrize("bahn", BAHNEN)
def test_die_warnung_kehrt_im_abschlussbericht_wieder(tmp_path, bahn):
    """BL-330, am Lauf: Die Warnung steht vor Phase 1 und nach dem
    Abschlussbericht, der Exit bleibt."""
    repo = _vollautomatik(tmp_path, bahn)
    # An der Wurzel: Einen ungetrackten Ordner nennt git als Ganzes, wie
    # beim Guard.
    (repo / "notiz-herum.md").write_text("liegt herum\n", encoding="utf-8")
    rc, aus = _starte(repo, bahn, TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 0, aus
    vor = aus.index("=== PHASE 1")
    bericht = aus.index("=== ABSCHLUSSBERICHT")
    assert "notiz-herum.md" in aus[:vor], aus
    assert "Die Startprüfung hat gewarnt" in aus[bericht:], aus
    assert "notiz-herum.md" in aus[bericht:], aus


# --- Ralph, beide Bahnen -----------------------------------------------------

MARKE = "CLI-GERUFEN"


def _cli_attrappe(ordner, stash=False):
    """Eine CLI, die ihre Marke schreibt (und auf Wunsch einen Stash
    hinterlaesst) und dann scheitert — gemessen wird, was Ralph davor und
    darum herum tut."""
    ordner.mkdir(parents=True, exist_ok=True)
    stash_sh = ('echo x >> src/app.py\ngit stash -q\n' if stash else "")
    stash_cmd = ('echo x>> src\\app.py\r\ngit stash -q\r\n' if stash else "")
    sh = ordner / "claude"
    sh.write_text(f"#!/usr/bin/env bash\necho {MARKE} > cli-marke\n{stash_sh}"
                  f"exit 99\n", encoding="utf-8", newline="\n")
    sh.chmod(0o755)
    (ordner / "claude.cmd").write_text(
        f"@echo off\r\necho {MARKE}> cli-marke\r\n{stash_cmd}exit /b 99\r\n",
        encoding="utf-8")
    return ordner


def _ralph_projekt(tmp_path, schale, stash=False):
    falle = _cli_attrappe(tmp_path / "cli", stash)
    cli = ((falle / "claude").as_posix() if schale.name == "bash"
           else str(falle / "claude.cmd"))
    repo, _ = h301._projekt(tmp_path, schale, 29, cli=cli)
    (repo / "plans" / "backlog.md").write_text("# Backlog\n", encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "backlog")
    return repo, falle


def _ralph(repo, schale, falle):
    return h301._ralph(repo, schale, falle)


def test_ralph_baut_nicht_auf_einem_ungetrackten_plan(tmp_path, schale):
    """BL-333 (a). Vorher lief die CLI."""
    repo, falle = _ralph_projekt(tmp_path, schale)
    _git(repo, "rm", "-q", "--cached", "plans/ralph-kaskade-6-x.md")
    _git(repo, "commit", "-qm", "plan raus")
    r = _ralph(repo, schale, falle)
    assert r.returncode == 2, r.stdout + r.stderr
    assert "plans/ralph-kaskade-6-x.md" in r.stderr and "git add" in r.stderr, r.stderr
    assert not (repo / "cli-marke").exists(), "die CLI wurde trotzdem gerufen"


def test_ralph_baut_nicht_auf_einem_geaenderten_plan(tmp_path, schale):
    """BL-333 (b)."""
    repo, falle = _ralph_projekt(tmp_path, schale)
    with open(repo / "plans" / "ralph-kaskade-6-x.md", "a", encoding="utf-8") as d:
        d.write("## Stufe 34 — nachgetragen\n")
    r = _ralph(repo, schale, falle)
    assert r.returncode == 2, r.stdout + r.stderr
    assert "weicht vom letzten Commit ab" in r.stderr, r.stderr
    assert not (repo / "cli-marke").exists()


def test_ralph_warnt_einmal_vor_einem_schmutzigen_baum(tmp_path, schale):
    """BL-333 (c). Vorher: keine Warnung."""
    repo, falle = _ralph_projekt(tmp_path, schale)
    (repo / "plans" / "backlog.md").write_text("# Backlog\n- fremd\n",
                                               encoding="utf-8")
    r = _ralph(repo, schale, falle)
    aus = r.stdout + r.stderr
    assert aus.count("[guard] WARNUNG: Der Arbeitsbaum ist beim Rollenstart "
                     "NICHT sauber") == 1, aus
    assert "plans/backlog.md" in aus, aus
    assert (repo / "cli-marke").exists(), "die Warnung haelt nicht an"


def test_ralph_meldet_einen_hinterlassenen_stash(tmp_path, schale):
    """BL-333 (d). Vorher: keine Warnung."""
    repo, falle = _ralph_projekt(tmp_path, schale, stash=True)
    r = _ralph(repo, schale, falle)
    assert "git stash list" in r.stderr and "Kit-BL-333" in r.stderr, (
        r.stdout + r.stderr)


def test_ralph_mit_sauberem_plan_bleibt_still(tmp_path, schale):
    """Gegenprobe: committeter Plan, sauberer Baum — alles wie bisher."""
    repo, falle = _ralph_projekt(tmp_path, schale)
    r = _ralph(repo, schale, falle)
    aus = r.stdout + r.stderr
    assert "Kit-BL-333" not in aus and "[guard] WARNUNG" not in aus, aus
    assert (repo / "cli-marke").exists(), aus


def test_der_stash_satz_steht_in_regel_4_beider_bahnen():
    """BL-333 (3): wortgleich auf beiden Bahnen (test_bl112 haelt den Rest)."""
    from conftest import entrypoint_pfad
    satz = "Kein 'git stash': Er nimmt fremde Arbeit"
    for name in ("ralph.sh", "ralph.ps1"):
        pfad = Path(entrypoint_pfad(name))
        if not pfad.is_file():
            continue
        assert satz in pfad.read_text(encoding="utf-8-sig"), name
