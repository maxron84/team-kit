#!/usr/bin/env python3
"""Skizze H, Welle S5a: die Werkbank des local kit — mit --lokal installiert, im Loop des Kits gebaut.

DIE ENTSCHEIDE (Owner, 2026-12-07, vor S5)
    „geteilt/werkbank/, nur --lokal (Recommended)“: Die Werkbank liegt im Kit unter geteilt/werkbank/ und
    kommt nur mit install --lokal nach team/werkbank/; ihre Tests laufen im Kit immer, in einer Installation
    nur dort. „werkbank.toml ohne [wege] (Recommended)“: Modell und Stack in werkbank.toml, den Weg gibt das
    Kit. Die Verbgruppe (a) zieht zuerst ein: der Bau samt Modellzugang.

WAS HIER GEPRUEFT WIRD
    (1) Der Installer: --lokal legt die Werkbank, werkbank.toml und /notizen/ an und setzt TEAM_PROGRAMM_BAU in
        einer Konfiguration, die er selbst schreibt; ohne --lokal nichts davon. Ein Update frischt eine
        vorhandene Werkbank auf und laesst werkbank.toml stehen; der Kit-Stand kennt ihre Dateien.
    (2) Der Loop: ./ralph.sh --lokal baut eine Stufe mit der Werkbank des Kits — gegen eine Attrappe von
        LM Studio, ohne Karte (Entscheid 7 in `Feld H`), und quittiert sie wie jede Programm-Stufe.
    (3) Die Ordner: der Bau reicht TEAM_PRODUKTIVCODE, TEAM_TEST_ORDNER, TEAM_PLAN_ORDNER und
        TEAM_WEITERER_CODE an das Programm (die Werkbank liest sie aus der Umgebung).
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conftest  # noqa: E402
from conftest import BASH, verlange_bash  # noqa: E402
import test_bl352_die_programmstufe_im_bau as h352  # noqa: E402

WURZEL = Path(__file__).resolve().parents[2]
INSTALL = WURZEL / "bash" / "install.sh"
VORLAGE = WURZEL / "bootstrap" / "werkbank.toml"


def _werkbank_quelle():
    """Die Werkbank in dieser Ablage: im Kit geteilt/werkbank/, in einem Projekt mit --lokal team/werkbank/."""
    for kandidat in (WURZEL / "geteilt" / "werkbank", WURZEL / "team" / "werkbank"):
        if (kandidat / "werkbank.py").is_file():
            return kandidat
    pytest.skip("Die Werkbank liegt in dieser Ablage nicht (eine Installation ohne --lokal).")


def _nur_im_kit():
    if not INSTALL.is_file():
        pytest.skip("install.sh liegt nur im Kit.")
    verlange_bash()


def _git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", check=True).stdout.strip()


def _ziel(tmp_path, name="projekt"):
    ziel = tmp_path / name
    ziel.mkdir()
    for befehl in (["init", "-q"], ["config", "user.email", "t@l"], ["config", "user.name", "T"],
                   ["commit", "-q", "--allow-empty", "-m", "init"]):
        _git(ziel, *befehl)
    return ziel


# So nennt install.sh den Interpreter (finde_python): unter Git Bash zuerst python, sonst python3.
PY = "python" if os.name == "nt" else "python3"


def bash_pfad(ziel):
    """ziel, wie install.sh ihn nennt: unter Git Bash /tmp/… oder /c/… statt C:\\…, sonst unverändert."""
    if os.name != "nt":
        return str(ziel)
    return subprocess.run([BASH, "-c", 'cd "$1" && pwd', "_", str(ziel)], capture_output=True, text=True,
                          encoding="utf-8", check=True).stdout.strip()


def _installiere(ziel, *schalter):
    umgebung = {k: v for k, v in os.environ.items()
                if not k.startswith(("TEAM_", "CLAUDE", "WERKBANK_")) and k != "OPENROUTER_API_KEY"}
    r = subprocess.run([BASH, str(INSTALL), str(ziel), "--nicht-interaktiv", "--ohne-selbsttest", *schalter],
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env=umgebung, stdin=subprocess.DEVNULL, timeout=600)
    return r.returncode, re.sub(r"\x1b\[[0-9;]*m", "", r.stdout + r.stderr)


# Die Zeilen, die install --lokal in eine frische Konfiguration schreibt (Welle S5a: der Bau, S5b: die
# Pruefrollen, S5c: der Architekt) — je Verb die Platzhalter, die programmstufe.py verlangt.
ZEILEN = (("BAU", "bau {plan} {stufe}"), ("HARRY", "harry --plan {plan} --von {von}"),
          ("MARV", "marv --plan {plan} --von {von}"), ("FRANK", "frank {hm}"), ("AXEL", "axel {hm}"),
          ("PLAN", "plan {auftrag}"), ("AUSHAERTUNG", "aushaertung {plan} --lokal"),
          ("ABSCHLUSS", "abschluss {plan} --lokal"))


def _namen(ordner, muster="*"):
    return sorted(p.relative_to(ordner).as_posix() for p in ordner.rglob(muster)
                  if p.is_file() and "__pycache__" not in p.parts)


# --- (1) Der Installer ---------------------------------------------------------------------------

def test_lokal_legt_die_werkbank_an(tmp_path):
    _nur_im_kit()
    quelle = _werkbank_quelle()
    ziel = _ziel(tmp_path)
    rc, aus = _installiere(ziel, "--lokal")
    assert rc == 0, aus
    assert _namen(ziel / "team" / "werkbank") == _namen(quelle), "Die Werkbank kam nicht vollstaendig an."
    assert (ziel / "werkbank.toml").read_bytes() == VORLAGE.read_bytes()
    assert "/notizen/" in (ziel / ".gitignore").read_text(encoding="utf-8").splitlines()
    sh = (ziel / "team.config.sh").read_text(encoding="utf-8")
    ende = sh.rstrip().split("\n")[-len(ZEILEN):]
    assert ende == [f'TEAM_PROGRAMM_{n}="$TEAM_PYTHON team/werkbank/werkbank.py {v}"' for n, v in ZEILEN], ende
    ps1 = (ziel / "team.config.ps1").read_text(encoding="utf-8-sig")
    for n, v in ZEILEN:
        assert re.search(rf"^\$TEAM_PROGRAMM_{n} = Team-Wert 'TEAM_PROGRAMM_{n}' '\S+ team/werkbank/werkbank\.py "
                         + re.escape(v) + "'$", ps1, re.M), (n, ps1[-600:])
    # Welle S56 (Kit-BL-529): Wer --lokal installiert, will lokal; mit der Vorgabe "entfernt" liefe eine vergessene
    # Rolle ueber die Agenten-CLI, also in der Cloud. Der Owner: „Warum muss ich das noch selbst einstellen wenn ich
    # das teamkit lokal installiere?“
    for rolle in ("RALPH", "HARRY", "MARV", "FRANK", "AXEL", "ARCHITEKT"):
        assert f'TEAM_WEG_{rolle}="${{TEAM_WEG_{rolle}:-lokal}}"' in sh, rolle
        assert f"$TEAM_WEG_{rolle} = Team-Wert 'TEAM_WEG_{rolle}' 'lokal'" in ps1, rolle
    stand = (ziel / "team" / ".kit-stand").read_text(encoding="utf-8")
    assert "team/werkbank/bau.py" in stand and "team/werkbank/tests/conftest.py" in stand, stand[:300]


def test_ohne_lokal_kommt_keine_werkbank(tmp_path):
    _nur_im_kit()
    ziel = _ziel(tmp_path)
    rc, aus = _installiere(ziel)
    assert rc == 0, aus
    assert not (ziel / "team" / "werkbank").exists()
    assert not (ziel / "werkbank.toml").exists()
    assert "/notizen/" not in (ziel / ".gitignore").read_text(encoding="utf-8")
    assert "team/werkbank" not in (ziel / "team.config.sh").read_text(encoding="utf-8").split("Beispiel")[0][-20:]
    assert not re.search(r"^TEAM_PROGRAMM_BAU=\"\$TEAM_PYTHON", (ziel / "team.config.sh").read_text(
        encoding="utf-8"), re.M)
    # Ein Update ohne --lokal holt sie auch nicht.
    _git(ziel, "add", "-A")
    _git(ziel, "commit", "-qm", "installiert")
    rc, aus = _installiere(ziel, "--update")
    assert rc == 0, aus
    assert not (ziel / "team" / "werkbank").exists()


def test_das_update_frischt_die_werkbank_auf_und_laesst_die_toml(tmp_path):
    _nur_im_kit()
    quelle = _werkbank_quelle()
    ziel = _ziel(tmp_path)
    assert _installiere(ziel, "--lokal")[0] == 0
    (ziel / "werkbank.toml").write_text('[openrouter]\nmodell = "anbieter/eigenes"\n', encoding="utf-8")
    with open(ziel / "team" / "werkbank" / "bau.py", "a", encoding="utf-8") as fh:
        fh.write("# im Projekt geaendert\n")
    _git(ziel, "add", "-A")
    _git(ziel, "commit", "-qm", "installiert")
    rc, aus = _installiere(ziel, "--update")
    assert rc == 0, aus
    assert (ziel / "team" / "werkbank" / "bau.py").read_bytes() == (quelle / "bau.py").read_bytes()
    assert (ziel / "werkbank.toml").read_text(encoding="utf-8") == '[openrouter]\nmodell = "anbieter/eigenes"\n'
    sh = (ziel / "team.config.sh").read_text(encoding="utf-8")
    assert sh.count("team/werkbank/werkbank.py bau") == 2, "Die Zeile kam doppelt (oder fehlt): Beispiel + Wert."
    assert sh.count("team/werkbank/werkbank.py frank {hm}") == 2, "Beispiel + Wert"
    assert "Diese Befehle zeigen noch nicht auf die Werkbank" not in aus, aus
    assert (ziel / ".gitignore").read_text(encoding="utf-8").count("/notizen/") == 1



def test_ein_update_mit_lokal_holt_die_werkbank_nach_und_nennt_die_zeile(tmp_path):
    """Die Konfiguration gehoert dem Projekt: Das Update schreibt die Zeile nicht, es nennt sie."""
    _nur_im_kit()
    ziel = _ziel(tmp_path)
    assert _installiere(ziel)[0] == 0
    _git(ziel, "add", "-A")
    _git(ziel, "commit", "-qm", "installiert")
    vorher = (ziel / "team.config.sh").read_bytes()
    rc, aus = _installiere(ziel, "--update", "--lokal")
    assert rc == 0, aus
    assert (ziel / "team" / "werkbank" / "werkbank.py").is_file() and (ziel / "werkbank.toml").is_file()
    assert (ziel / "team.config.sh").read_bytes() == vorher
    assert "team.config.sh: Diese Befehle zeigen noch nicht auf die Werkbank" in aus, aus
    for n, v in ZEILEN:
        assert f'TEAM_PROGRAMM_{n}="$TEAM_PYTHON team/werkbank/werkbank.py {v}"' in aus, (n, aus)

def test_eine_alte_werkbank_toml_bleibt_und_ihre_wege_werden_genannt(tmp_path):
    _nur_im_kit()
    ziel = _ziel(tmp_path)
    (ziel / "werkbank.toml").write_text('[wege]\nralph = "lokal"\n', encoding="utf-8")
    rc, aus = _installiere(ziel, "--lokal")
    assert rc == 0, aus
    assert (ziel / "werkbank.toml").read_text(encoding="utf-8") == '[wege]\nralph = "lokal"\n'
    assert "Die Tabelle [wege] darin gilt im Kit nicht" in aus, aus


# --- (2) Der Loop baut mit der Werkbank des Kits ---------------------------------------------------

PLAN_MIT_ZAUN = ("# Kaskade 1 — Zaehler\nRALPH_CAP=1\n\n## Stufe 1 — Der Zaehler\n\nBaut `src/zaehler.py`.\n\n"
                 "```bauauftrag\nneu: src/zaehler.py\nabnahme: tests/test_zaehler.py\n```\n")
ABNAHME = "from zaehler import zaehle\n\n\ndef test_zaehlt():\n    assert zaehle() == 1\n"
ANTWORT = "datei: src/zaehler.py\n<<<<<<< SEARCH\n=======\ndef zaehle():\n    return 1\n>>>>>>> REPLACE\n"


def _projekt_mit_werkbank(tmp_path, bahn):
    quelle = _werkbank_quelle()
    befehl = f"{conftest.PYTHON_BEFEHL} team/werkbank/werkbank.py bau {{plan}} {{stufe}}"
    repo = h352._ralph_projekt(tmp_path, bahn, {"TEAM_WEG_RALPH": "lokal", "TEAM_PROGRAMM_BAU": befehl})
    shutil.copytree(quelle, repo / "team" / "werkbank",
                    ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "tests"))
    (repo / h352.PLAN).write_text(PLAN_MIT_ZAUN, encoding="utf-8", newline="\n")
    (repo / h352.QUELLE).write_text(ABNAHME, encoding="utf-8", newline="\n")
    (repo / "pyproject.toml").write_text('[tool.pytest.ini_options]\ntestpaths = ["tests"]\n'
                                         'pythonpath = ["src"]\n', encoding="utf-8", newline="\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "Werkbank des Kits und Plan mit Bauauftrag")
    return repo


@pytest.mark.parametrize("bahn", ("bash", "pwsh"))
def test_ralph_lokal_baut_mit_der_werkbank_des_kits(tmp_path, bahn):
    quelle = _werkbank_quelle()
    repo = _projekt_mit_werkbank(tmp_path, bahn)
    sys.path.insert(0, str(quelle / "tests"))
    try:
        from attrappe_server import Attrappe, stueck
    finally:
        sys.path.remove(str(quelle / "tests"))
    strom = [stueck({"content": ANTWORT}), stueck({}, finish="stop"),
             stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                           "completion_tokens_details": {"reasoning_tokens": 5}}),
             b"data: [DONE]\n\n"]
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}), encoding="utf-8")
    with Attrappe("eigen", stuecke=strom) as a:
        rc, aus = h352._ralph(repo, bahn, WERKBANK_URL=a.url,
                              WERKBANK_LMS=str(quelle / "tests" / "attrappe_lms.py"),
                              ATTRAPPE_LMS_ZUSTAND=str(zustand),
                              WERKBANK_NOTIZEN=str(tmp_path / "notizen"),
                              WERKBANK_SPERRE=str(tmp_path / "sperre.lock"))
    assert rc == 0, f"{bahn}: Exit {rc}\n{aus}"
    assert "Stufe 1 lokal gebaut und quittiert" in aus, aus
    assert h352._stand(repo) == "2", aus
    betreffe = _git(repo, "log", "--format=%s", "-3").splitlines()
    assert betreffe[:2] == ["docs(stufe1): CHANGELOG", "feat(stufe1): Der Zaehler"], betreffe
    trailer = _git(repo, "log", "-1", "--skip=1", "--format=%(trailers:only,unfold)")
    assert f"Werkbank-Plan: {h352.PLAN}, Stufe 1" in trailer, trailer
    assert (repo / "src" / "zaehler.py").read_text(encoding="utf-8") == "def zaehle():\n    return 1\n"
    log = json.loads(h352._ralph_logs(repo)[0].read_text(encoding="utf-8"))
    assert log["team_weg"] == "lokal" and log["team_programm"]["quittiert"], log
    assert log["modelUsage"], "Die Token aus den Trailern der Werkbank fehlen im Log."


# --- (3) Die Ordner gehen an das Programm ----------------------------------------------------------

def test_der_bau_reicht_die_ordner_an_das_programm(tmp_path):
    """Ein Programm, das seine Umgebung aufschreibt: Die Werkbank des Kits liest die Ordner dort."""
    verlange_bash()
    repo = h352._ralph_projekt(tmp_path, "bash", {
        "TEAM_WEG_RALPH": "lokal",
        "TEAM_PROGRAMM_BAU": f"{conftest.PYTHON_BEFEHL} werkzeug/umgebung.py {{plan}} {{stufe}}",
        "TEAM_PRODUKTIVCODE": "lib/", "TEAM_TEST_ORDNER": "pruefungen/", "TEAM_PLAN_ORDNER": "plans/",
        "TEAM_WEITERER_CODE": "main.py werkzeuge/"})
    (repo / "werkzeug" / "umgebung.py").write_text(
        "import json, os, sys\n"
        "json.dump({n: os.environ.get(n) for n in ('TEAM_PRODUKTIVCODE', 'TEAM_TEST_ORDNER', "
        "'TEAM_PLAN_ORDNER', 'TEAM_WEITERER_CODE')}, open(os.path.join(os.environ['UMGEBUNG_ZIEL']), 'w'))\n"
        "sys.exit(6)\n", encoding="utf-8", newline="\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "umgebung")
    ziel = tmp_path / "umgebung.json"
    rc, aus = h352._ralph(repo, "bash", UMGEBUNG_ZIEL=str(ziel))
    assert rc == 47, f"Exit {rc}\n{aus}"
    gesehen = json.loads(ziel.read_text(encoding="utf-8"))
    assert gesehen == {"TEAM_PRODUKTIVCODE": "lib/", "TEAM_TEST_ORDNER": "pruefungen/",
                       "TEAM_PLAN_ORDNER": "plans/", "TEAM_WEITERER_CODE": "main.py werkzeuge/"}, gesehen



@pytest.mark.parametrize("rel,muster", (
    ("bash/entry/team-test.sh", r'-m pytest -q team/werkbank/tests \|\| r=\$\?'),
    ("pwsh/entry/team-test.ps1", r"-m pytest -q team/werkbank/tests\n"),
))
def test_team_test_faehrt_die_suite_der_werkbank_fuer_sich(rel, muster):
    """In einem Projekt mit der Werkbank laeuft ihre Suite nach den Team-Tests, in einem eigenen Lauf: Die
    Team-Tests holen ihre Helfer mit `from conftest import …`, zwei conftest.py in einem Lauf lieferten ihnen
    die falsche."""
    pfad = WURZEL / rel
    if not pfad.is_file():
        pfad = WURZEL / Path(rel).name
    if not pfad.is_file():
        pytest.skip(f"{Path(rel).name} liegt in dieser Ablage nicht")
    text = pfad.read_text(encoding="utf-8-sig")
    assert re.search(muster, text), f"{rel}: Die Suite der Werkbank laeuft nicht fuer sich."
    assert "team/tests team/werkbank" not in text, f"{rel}: beide Suiten in einem Lauf"

if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
