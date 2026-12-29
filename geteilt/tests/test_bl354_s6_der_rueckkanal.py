#!/usr/bin/env python3
"""Skizze H, Welle S6: der Rueckkanal als Pflicht — eine geaenderte Kit-Datei bleibt nicht still im Feld.

DIE ENTSCHEIDE (Owner, 2026-12-07, vor S6)
    „Warnen, Closeout-Pflicht (Recommended)“: Startpruefung und team-status nennen jede Kit-Datei, die von
    team/.kit-stand abweicht, mit dem Weg ueber kit-melden, halten aber nicht an; der Closeout verlangt im
    Abschluss-Doc die Zeile „Kit-Meldungen dieser Kaskade:“ (gemeldet, abgelegt oder keine).
    „Betroffene Tests nennen (Recommended)“ (Kit-BL-378): Ersetzt ein Update eine im Projekt geaenderte
    Kit-Datei, nennt es die Tests des Projekts, die ihren Modulnamen nennen.

WAS HIER GEPRUEFT WIRD
    (1) kit_stand.py abweichend — gegen die Liste selbst, ohne das Kit daneben.
    (2) Die Startpruefung warnt und laesst den Lauf starten; team-status nennt die Datei.
    (3) Der Kostenabschluss bucht nicht, solange das Abschluss-Doc die Zeile nicht traegt.
    (4) Das Update nennt die Tests, die an einer ersetzten Datei haengen (Kit-BL-378).
    (5) Das Briefing des Architekten verlangt die Zeile im Closeout.
"""
import os
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import BASH, kit_pfad  # noqa: E402
import test_bl330_333_336_startpruefung as h330  # noqa: E402
import test_bl354_s5a_die_werkbank_im_kit as h5a  # noqa: E402

WERKZEUGE = kit_pfad("tools")
if str(WERKZEUGE) not in sys.path:
    sys.path.insert(0, str(WERKZEUGE))
import kit_stand  # noqa: E402

ZEILE = "Kit-Meldungen dieser Kaskade"


def _stand(ziel, dateien):
    """Legt die Dateien an und schreibt team/.kit-stand ueber sie, wie das letzte Update es taete."""
    for rel, text in dateien.items():
        (ziel / rel).parent.mkdir(parents=True, exist_ok=True)
        (ziel / rel).write_text(text, encoding="utf-8", newline="\n")
    (ziel / "team").mkdir(exist_ok=True)
    (ziel / "team" / ".kit-stand").write_text(
        "# Kit-BL-270: Pruefsummen\n" + "".join(f"{kit_stand.pruefsumme(str(ziel / rel))}  {rel}\n"
                                                 for rel in dateien), encoding="utf-8", newline="\n")


def _werkzeug(name, *args, cwd, **umgebung):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("TEAM_", "CLAUDE"))}
    env.update(umgebung)
    return subprocess.run([sys.executable, str(WERKZEUGE / name), *args], cwd=cwd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=env, timeout=120)


# --- (1) kit_stand.py abweichend ----------------------------------------------------------------------

def test_abweichend_nennt_geaenderte_und_fehlende_kit_dateien(tmp_path):
    r = _werkzeug("kit_stand.py", "abweichend", "--ziel", str(tmp_path), cwd=tmp_path)
    assert r.returncode == 3, "Ohne Liste gibt es nichts zu vergleichen."
    _stand(tmp_path, {"team/lib.sh": "# lib\n", "team/tools/a.py": "A = 1\n", "TEAM.md": "# Team\n"})
    r = _werkzeug("kit_stand.py", "abweichend", "--ziel", str(tmp_path), cwd=tmp_path)
    assert (r.returncode, r.stdout) == (0, ""), r.stdout + r.stderr
    (tmp_path / "team" / "lib.sh").write_text("# lib, im Projekt geaendert\n", encoding="utf-8")
    (tmp_path / "team" / "tools" / "a.py").unlink()
    (tmp_path / "TEAM.md").write_bytes(b"\xef\xbb\xbf# Team\r\n")  # BOM und CRLF sind keine Aenderung
    r = _werkzeug("kit_stand.py", "abweichend", "--ziel", str(tmp_path), cwd=tmp_path)
    assert r.returncode == 0 and r.stdout.splitlines() == ["geaendert  team/lib.sh", "fehlt  team/tools/a.py"], (
        r.stdout + r.stderr)


def test_die_pflichtzeile_wird_erkannt():
    for text in (f"**{ZEILE}:** keine", f"{ZEILE}: gemeldet (plans/kit-meldungen/a.md)", f"- **{ZEILE}:** abgelegt"):
        assert kit_stand.zeile_wert("# Abschluss\n\n" + text + "\n"), text
    for text in (f"**{ZEILE}:**", f"{ZEILE}:   ", "Kit-Meldungen: keine", ""):
        assert kit_stand.zeile_wert(text) is None, text


# --- (2) Warnen, nicht anhalten ------------------------------------------------------------------------

def test_die_startpruefung_warnt_und_laesst_den_lauf_starten(tmp_path):
    repo = h330._repo(tmp_path)
    _stand(repo, {"team/lib.sh": "# lib\n"})
    h330._git(repo, "add", "-A")
    h330._git(repo, "commit", "-qm", "Kit")
    rc, aus = h330._voll(repo, TEAM_REDTEAM_OHNE_FOKUS="1")
    assert rc == 0 and "Kit-Stand" not in aus, aus
    (repo / "team" / "lib.sh").write_text("# lib, im Projekt geaendert\n", encoding="utf-8")
    rc, aus = h330._voll(repo, TEAM_REDTEAM_OHNE_FOKUS="1")
    assert rc == 3 and "Kein Lauf gestartet" not in aus, "Exit 3 heisst: nur Warnungen, der Lauf startet.\n" + aus
    assert "⚠ Kit-Stand: 1 Kit-Datei(en) weichen von team/.kit-stand ab" in aus, aus
    assert "geaendert  team/lib.sh" in aus and "kit-melden neu" in aus and ZEILE in aus, aus


def test_team_status_nennt_eine_geaenderte_kit_datei(tmp_path):
    h5a._nur_im_kit()
    ziel = h5a._ziel(tmp_path)
    rc, aus = h5a._installiere(ziel)
    assert rc == 0, aus
    env = {k: v for k, v in os.environ.items() if not k.startswith(("TEAM_", "CLAUDE"))}

    def status():
        r = subprocess.run([BASH, "./team-status.sh"], cwd=ziel, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", env=env, timeout=120)
        return r.stdout + r.stderr

    assert "Kit-Stand" not in status()
    with open(ziel / "team" / "lib.sh", "a", encoding="utf-8") as fh:
        fh.write("# im Projekt geaendert\n")
    aus = status()
    assert "Kit-Stand (Welle S6)" in aus and "geaendert  team/lib.sh" in aus and "kit-melden" in aus, aus


# --- (3) Der Closeout verlangt die Zeile ----------------------------------------------------------------

def test_der_kostenabschluss_bucht_erst_mit_der_zeile(tmp_path):
    (tmp_path / "plans").mkdir()
    (tmp_path / ".team-logs").mkdir()
    doc = tmp_path / "plans" / "kaskade-7-abschluss.md"
    doc.write_text("# Kaskade 7 — Abschluss-Protokoll\n\n## 0. Für Menschen\n\nText.\n", encoding="utf-8")
    args = ("rollen-abschluss", "--kaskade", "7", "--domaene", "produkt")
    r = _werkzeug("kosten.py", *args, cwd=tmp_path, TEAM_DOMAENEN="produkt")
    assert r.returncode == 1 and f"„{ZEILE}:“ nicht -- nicht gebucht" in r.stderr, r.stdout + r.stderr
    assert not (tmp_path / ".budget-ledger").exists()
    doc.write_text(doc.read_text(encoding="utf-8").replace("\n\n## 0.", f"\n**{ZEILE}:** keine\n\n## 0."),
                   encoding="utf-8")
    r = _werkzeug("kosten.py", *args, cwd=tmp_path, TEAM_DOMAENEN="produkt")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "| 7 | 0.0000 | abo | produkt | roles |" in (tmp_path / ".budget-ledger").read_text(encoding="utf-8")


def test_ohne_abschluss_doc_bleibt_der_kostenabschluss_wie_er_war(tmp_path):
    (tmp_path / ".team-logs").mkdir()
    r = _werkzeug("kosten.py", "rollen-abschluss", "--kaskade", "vor-7", "--domaene", "produkt", cwd=tmp_path,
                  TEAM_DOMAENEN="produkt")
    assert r.returncode == 0 and ZEILE not in r.stdout + r.stderr, r.stdout + r.stderr


# --- (4) Kit-BL-378: das Update nennt die betroffenen Tests -------------------------------------------

def test_das_update_nennt_die_tests_einer_ersetzten_datei(tmp_path):
    h5a._nur_im_kit()
    ziel = h5a._ziel(tmp_path)
    rc, aus = h5a._installiere(ziel)
    assert rc == 0, aus
    (ziel / "tests").mkdir(exist_ok=True)
    (ziel / "tests" / "test_eigen.py").write_text("import smoke_warten\n\n\ndef test_a():\n    assert smoke_warten\n",
                                                  encoding="utf-8")
    (ziel / "tests" / "test_fremd.py").write_text("def test_b():\n    assert True\n", encoding="utf-8")
    with open(ziel / "team" / "tools" / "smoke_warten.py", "a", encoding="utf-8") as fh:
        fh.write("# ein Fix im Projekt\n")
    h5a._git(ziel, "add", "-A")
    h5a._git(ziel, "commit", "-qm", "Projekt mit eigenem Test und geaenderter Kit-Datei")
    rc, aus = h5a._installiere(ziel, "--update")
    assert rc == 0, aus
    assert "team/tools/smoke_warten.py" in aus.split("Im Projekt geaendert und ersetzt")[1], aus[-2500:]
    assert "Kit-BL-378" in aus and "team/tools/smoke_warten.py: tests/test_eigen.py" in aus, aus[-2500:]
    assert "test_fremd.py" not in aus


def test_tests_zu_nennt_nur_python_module_als_wort(tmp_path):
    (tmp_path / "pruefungen" / "tief").mkdir(parents=True)
    (tmp_path / "pruefungen" / "tief" / "test_x.py").write_text("from team.tools import kosten\n", encoding="utf-8")
    (tmp_path / "pruefungen" / "test_y.py").write_text("kostenstelle = 1\n", encoding="utf-8")
    treffer = kit_stand.tests_zu(str(tmp_path), "pruefungen/", ["team/tools/kosten.py", "team/lib.sh"])
    assert treffer == [("team/tools/kosten.py", ["pruefungen/tief/test_x.py"])]
    assert kit_stand.tests_zu(str(tmp_path), "gibt-es-nicht/", ["team/tools/kosten.py"]) == []
    # Welle S116 (BL-743): Die Bruecke liegt selbst unter tests/ und nennt sich; das Update zaehlte sie als Test auf.
    (tmp_path / "pruefungen" / "pwshbruecke.py").write_text('"""pwshbruecke: ruft Code in PowerShell"""\n', encoding="utf-8")
    assert kit_stand.tests_zu(str(tmp_path), "pruefungen/", ["pruefungen/pwshbruecke.py"]) == []
    (tmp_path / "pruefungen" / "test_z.py").write_text("from pwshbruecke import rufe\n", encoding="utf-8")
    assert kit_stand.tests_zu(str(tmp_path), "pruefungen/", ["pruefungen/pwshbruecke.py"]) == [
        ("pruefungen/pwshbruecke.py", ["pruefungen/test_z.py"])]


# --- (5) Die Regel im Briefing ------------------------------------------------------------------------

def test_das_briefing_verlangt_die_zeile_im_closeout():
    briefing = kit_pfad("prompts", "rolle-architekt.md").read_text(encoding="utf-8")
    closeout = briefing.split("**Nach jedem Lauf (Closeout, Pflicht):**")[1].split("\n2. ")[0]
    assert f"**{ZEILE}:**" in closeout and "gemeldet" in closeout and "abgelegt" in closeout, closeout[:1500]


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
