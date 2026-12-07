#!/usr/bin/env python3
"""Skizze H, Welle S5b: die Pruefrollen der Werkbank im Kit — harry, marv, frank, axel.

WAS SICH AENDERT
    Bis S5b rief das Kit fuer Harry, Marv, Frank und Axel ein fremdes Programm (in `Feld H` die Werkbank dort,
    `src/werkbank.py`) und pruefte das Projekt gegen dessen feste Pfade: src/, tests/, plans/beutebuch.md,
    CHANGELOG.md, „fix(uat):“ (`FESTE_PFADE`, Welle S2). Ein Projekt mit anderen Werten lehnte die Startpruefung
    ab — „bis S5 die Pfade aus der Konfiguration nimmt“. Seit S5b bringt das Kit die Verben selbst mit
    (team/werkbank/werkbank.py, install --lokal), und sie nehmen die Pfade aus team.config.

WAS HIER GEPRUEFT WIRD
    (1) Fuer die Werkbank des Kits gelten keine festen Pfade mehr — fuer ein anderes Programm weiter; der
        Notizordner und Franks `### Fixes` gelten fuer beide, bei der Werkbank des Kits in TEAM_CHANGELOG.
    (2) Die Startpruefung nimmt ein Projekt mit anderen Ordnern, wenn die Rollen die Werkbank des Kits rufen.
    (3) Der Weg durchs Werkzeug: Marv lokal ueber die Werkbank des Kits, ohne neuen Commit seit dem Stand —
        „nichts zu tun“, ohne Modell.
"""
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conftest  # noqa: E402
from conftest import kit_pfad  # noqa: E402
import test_bl354_die_pruefrollen_lokal as h354  # noqa: E402

WURZEL = Path(__file__).resolve().parents[2]
KIT_BEFEHLE = {"harry": "python3 team/werkbank/werkbank.py harry --plan {plan} --von {von}",
               "marv": "python3 team/werkbank/werkbank.py marv --plan {plan} --von {von}",
               "frank": "python3 team/werkbank/werkbank.py frank {hm}",
               "axel": "python3 team/werkbank/werkbank.py axel {hm}"}
ANDERE_ORDNER = {"TEAM_PRODUKTIVCODE": "app/", "TEAM_TEST_ORDNER": "pruefungen/", "TEAM_PLAN_ORDNER": "plaene/",
                 "TEAM_BEUTEBUCH": "plaene/funde.md", "TEAM_ERMITTLUNGSAKTEN": "plaene/akten",
                 "TEAM_CHANGELOG": "doku/CHANGES.md", "TEAM_FIX_PRAEFIX": "fix"}


def _programmstufe():
    werkzeuge = str(kit_pfad("tools"))
    if werkzeuge not in sys.path:
        sys.path.insert(0, werkzeuge)
    import programmstufe
    return programmstufe


def _werkbank_quelle():
    for kandidat in (WURZEL / "geteilt" / "werkbank", WURZEL / "team" / "werkbank"):
        if (kandidat / "werkbank.py").is_file():
            return kandidat
    pytest.skip("Die Werkbank liegt in dieser Ablage nicht (eine Installation ohne --lokal).")


def _repo_mit_notizen(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / ".gitignore").write_text("/notizen/\n", encoding="utf-8")
    h354._git(repo, "init", "-q")
    return repo


# --- (1) Keine festen Pfade fuer die Werkbank des Kits ------------------------------------------

@pytest.mark.parametrize("befehl,erkannt", [
    ("python3 team/werkbank/werkbank.py harry --plan {plan} --von {von}", True),
    ('python "C:\\Projekt\\team\\werkbank\\werkbank.py" frank {hm}', True),
    ("python3 geteilt/werkbank/werkbank.py axel {hm}", True),
    ("python3 src/werkbank.py harry --plan {plan} --von {von}", False),
    ("python3 ../werkbank/src/werkbank.py frank {hm}", False),
    ("python3 team/werkbank/werkbank.pyc frank {hm}", False),
    ("", False),
])
def test_die_werkbank_des_kits_wird_am_befehl_erkannt(befehl, erkannt):
    assert _programmstufe().ist_werkbank_des_kits(befehl) is erkannt


def test_fuer_die_werkbank_des_kits_gelten_keine_festen_pfade(tmp_path):
    werkzeug = _programmstufe()
    repo = _repo_mit_notizen(tmp_path)
    (repo / "doku").mkdir()
    (repo / "doku" / "CHANGES.md").write_text("# Changes\n\n## [Unreleased]\n\n### Fixes\n", encoding="utf-8")
    umgebung = dict(ANDERE_ORDNER, **{f"TEAM_PROGRAMM_{r.upper()}": b for r, b in KIT_BEFEHLE.items()})
    assert werkzeug.feste_pfade_befunde(["harry", "marv", "frank", "axel"], umgebung, str(repo)) == []
    # Dasselbe Projekt mit der Werkbank aus `Feld H`: die festen Pfade melden sich.
    fremd = dict(ANDERE_ORDNER, TEAM_PROGRAMM_HARRY="python3 src/werkbank.py harry --plan {plan} --von {von}",
                 TEAM_PROGRAMM_FRANK="python3 src/werkbank.py frank {hm}")
    befunde = " | ".join(werkzeug.feste_pfade_befunde(["harry", "frank"], fremd, str(repo)))
    assert "die Werkbank erwartet 'src'" in befunde and "die Werkbank erwartet 'fix(uat)'" in befunde, befunde


def test_franks_fixes_stehen_im_changelog_der_konfiguration(tmp_path):
    """Die Werkbank des Kits schreibt Franks Eintrag in TEAM_CHANGELOG — dort muss `### Fixes` stehen."""
    werkzeug = _programmstufe()
    repo = _repo_mit_notizen(tmp_path)
    (repo / "doku").mkdir()
    (repo / "doku" / "CHANGES.md").write_text("# Changes\n\n## [Unreleased]\n\n### Added\n", encoding="utf-8")
    (repo / "CHANGELOG.md").write_text("# Changelog\n\n## [Unreleased]\n\n### Fixes\n", encoding="utf-8")
    umgebung = dict(ANDERE_ORDNER, TEAM_PROGRAMM_FRANK=KIT_BEFEHLE["frank"])
    befunde = werkzeug.feste_pfade_befunde(["frank"], umgebung, str(repo))
    assert len(befunde) == 1 and "### Fixes" in befunde[0], befunde


def test_die_rolle_nimmt_ihren_befehl_nicht_aus_der_umgebung_allein(tmp_path):
    """Das Verb `rolle` kennt den Befehl aus --befehl; die Pruefung bekommt ihn mit (sonst griffe sie bei einem
    Lauf, dessen Konfiguration den Befehl nicht exportiert)."""
    werkzeug = _programmstufe()
    repo = _repo_mit_notizen(tmp_path)
    befunde = werkzeug.feste_pfade_befunde(["harry"], dict(ANDERE_ORDNER), str(repo),
                                           befehle={"harry": KIT_BEFEHLE["harry"]})
    assert befunde == []


# --- (2) Die Startpruefung --------------------------------------------------------------------

def test_die_startpruefung_nimmt_andere_ordner_mit_der_werkbank_des_kits(tmp_path):
    repo = h354._grundrepo(tmp_path / "repo")
    werte = dict(h354.ALLE_LOKAL, **{f"TEAM_PROGRAMM_{r.upper()}": b for r, b in KIT_BEFEHLE.items()})
    werte["TEAM_PRODUKTIVCODE"] = "app/"
    werte["TEAM_FIX_PRAEFIX"] = "fix"
    rc, aus = h354._startpruefung(repo, **werte)
    assert "festen Pfaden" not in aus and "die Werkbank erwartet" not in aus, aus
    # Gegenprobe: dieselben Werte mit einem fremden Programm halten an.
    rc, aus = h354._startpruefung(repo, **dict(h354.ALLE_LOKAL, TEAM_PRODUKTIVCODE="app/"))
    assert "die Werkbank erwartet 'src'" in aus, aus


# --- (3) Durchs Werkzeug: Marv lokal mit der Werkbank des Kits --------------------------------------

def test_marv_lokal_mit_der_werkbank_des_kits_ohne_neuen_commit(tmp_path):
    quelle = _werkbank_quelle()
    repo = h354._grundrepo(tmp_path / "repo")
    shutil.copytree(quelle, repo / "team" / "werkbank",
                    ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "tests"))
    (repo / "team" / "tools").mkdir(parents=True, exist_ok=True)
    shutil.copy(kit_pfad("tools", "beutebuch.py"), repo / "team" / "tools" / "beutebuch.py")
    h354._git(repo, "add", "-A")
    h354._git(repo, "commit", "-qm", "Werkbank des Kits")
    kopf = h354._git(repo, "rev-parse", "HEAD")
    (repo / ".marv-state").write_text(kopf + "\n", encoding="utf-8")
    befehl = f"{conftest.PYTHON_BEFEHL} team/werkbank/werkbank.py marv --plan {{plan}} --von {{von}}"
    r = h354._rolle(repo, "marv", None, befehl=befehl,
                    umgebung={"WERKBANK_NOTIZEN": str(tmp_path / "notizen"),
                              "WERKBANK_SPERRE": str(tmp_path / "sperre.lock")})
    assert r.returncode == 0, r.stdout + r.stderr
    assert "nichts zu tun" in r.stdout + r.stderr, r.stdout + r.stderr
    assert (repo / ".marv-state").read_text(encoding="utf-8").strip() == kopf


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
