#!/usr/bin/env python3
"""BL-363: Die Umgebungsprobe aus `BL-320` sah pytest-xdist-Optionen nur im
Befehl.

WAS GEMELDET WURDE (`Feld H`, 2026-10-31)
    Steht `-n` in den `addopts` der Projektkonfiguration und fehlt xdist im
    Interpreter, bricht pytest am Parser ab, ohne dass ein Test lief — und
    `smoke_warten.py umgebung` meldete nichts, weil der Befehl selbst kein
    `-n` traegt. Die Selbstpruefung hielt das wieder fuer einen roten Baum,
    genau den Fall, gegen den `BL-320` gebaut ist. Das Feld hat es lokal
    gefixt, aber so, dass es MEHRERE Konfigurationsdateien las.

WAS GEBAUT IST
    pytest liest GENAU EINE Datei: die erste passende in seiner Reihenfolge,
    je Ordner, vom gemeinsamen Vorfahren der Pfadargumente aufwaerts.
    Nachgebaut nach `_pytest/config/findpaths.py` (pytest 8.3.5 und 9.2.0);
    dazu `PYTEST_ADDOPTS`, und ein `-o addopts=` im Befehl hebt die addopts der
    Datei auf. Wer mehr Dateien liest, meldet einen Befund, den pytest nicht
    haette. Kann dieses Python eine TOML-Datei nicht lesen (vor 3.11 ohne
    tomli), sagt das Werkzeug das als Hinweis — nicht still.

DETERMINISTISCH
    Wie in `test_bl320`: Ein Interpreter mit `-S` sieht keine site-packages,
    dort FEHLT xdist sicher, und die Probe antwortet mit 3. Jeder Fall setzt
    `PYTEST_ADDOPTS` selbst und laeuft in einem eigenen Ordner.
"""
import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import Ruf, Schreib, kit_pfad  # noqa: E402
import test_bl207_vordergrund_zeitlimit_und_paralleler_lauf as h  # noqa: E402

SMOKE_WARTEN = kit_pfad("tools", "smoke_warten.py")
PY = f'"{sys.executable}"'
OHNE_XDIST = f"{PY} -S -m pytest tests -q"
PYPROJECT_N = '[tool.pytest.ini_options]\naddopts = "-n auto"\n'


def _umgebung(ordner, befehl=OHNE_XDIST, addopts=None):
    if not SMOKE_WARTEN.is_file():
        pytest.skip("smoke_warten.py liegt hier nicht")
    env = dict(os.environ)
    env.pop("PYTEST_ADDOPTS", None)
    if addopts is not None:
        env["PYTEST_ADDOPTS"] = addopts
    return subprocess.run([sys.executable, str(SMOKE_WARTEN), "umgebung",
                           "--befehl", befehl], cwd=ordner, env=env,
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=120)


def _projekt(tmp_path, **dateien):
    wurzel = tmp_path / "projekt"
    (wurzel / "tests").mkdir(parents=True)
    for name, inhalt in dateien.items():
        (wurzel / name.replace("__", ".")).write_text(inhalt, encoding="utf-8")
    return wurzel


def test_addopts_in_der_pyproject_toml(tmp_path):
    """Der Feldfall. Gegen den alten Stand: Exit 0 (so nachgestellt)."""
    if sys.version_info < (3, 11):
        pytest.importorskip("tomli")
    r = _umgebung(_projekt(tmp_path, pyproject__toml=PYPROJECT_N))
    assert r.returncode == 3, r.stdout + r.stderr
    assert "pyproject.toml" in r.stdout and "Kit-BL-363" in r.stdout, r.stdout
    assert "pytest-xdist" in r.stdout and "UMGEBUNG" in r.stdout, r.stdout


def test_addopts_in_der_pytest_ini_und_ohne_n(tmp_path):
    wurzel = _projekt(tmp_path, pytest__ini="[pytest]\naddopts = -q -n 2\n")
    r = _umgebung(wurzel)
    assert r.returncode == 3, r.stdout + r.stderr
    assert "pytest.ini" in r.stdout, r.stdout
    # Gegenfall: addopts ohne xdist-Option sind kein Befund.
    (wurzel / "pytest.ini").write_text("[pytest]\naddopts = -q --tb=short\n",
                                       encoding="utf-8")
    r = _umgebung(wurzel)
    assert r.returncode == 0 and r.stdout.strip() == "", r.stdout


def test_ein_o_addopts_im_befehl_hebt_die_datei_auf(tmp_path):
    wurzel = _projekt(tmp_path, pytest__ini="[pytest]\naddopts = -n auto\n")
    assert _umgebung(wurzel).returncode == 3
    for form in ("-o addopts=", "-oaddopts=", "--override-ini=addopts=",
                 '-o "addopts=-q"'):
        r = _umgebung(wurzel, f"{OHNE_XDIST} {form}")
        assert r.returncode == 0, f"{form}: {r.stdout}"
    # Ein -o, das selbst -n setzt, ist wieder ein Befund.
    r = _umgebung(wurzel, f'{OHNE_XDIST} -o "addopts=-n 3"')
    assert r.returncode == 3, r.stdout


def test_pytest_addopts_aus_der_umgebung(tmp_path):
    wurzel = _projekt(tmp_path)
    r = _umgebung(wurzel, addopts="-n 2")
    assert r.returncode == 3, r.stdout + r.stderr
    assert "PYTEST_ADDOPTS" in r.stdout, r.stdout
    assert _umgebung(wurzel, addopts="-q").returncode == 0


def test_pytest_liest_genau_eine_datei(tmp_path):
    """Zwei Dateien mit addopts, die von pytest gewaehlte ohne -n: kein
    Befund. Erst ohne sie zaehlt die andere."""
    if sys.version_info < (3, 11):
        pytest.importorskip("tomli")
    wurzel = _projekt(tmp_path, pytest__ini="[pytest]\naddopts = -q\n",
                      pyproject__toml=PYPROJECT_N)
    r = _umgebung(wurzel)
    assert r.returncode == 0, (
        f"pytest nimmt pytest.ini vor pyproject.toml — der Befund stammt aus "
        f"einer Datei, die pytest nie liest.\n{r.stdout}")
    (wurzel / "pytest.ini").unlink()
    assert _umgebung(wurzel).returncode == 3


@pytest.mark.parametrize("dateien,gewaehlt", [
    ({"tox.ini": "[tox]\n", "setup.cfg": "[tool:pytest]\naddopts = -n 2\n"},
     "setup.cfg"),
    ({"tox.ini": "[pytest]\naddopts = -n 2\n",
      "setup.cfg": "[tool:pytest]\naddopts = -q\n"}, "tox.ini"),
    ({"pytest.ini": "", "setup.cfg": "[tool:pytest]\naddopts = -n 2\n"},
     None),
])
def test_die_reihenfolge_von_pytest(tmp_path, dateien, gewaehlt):
    """Je Ordner: pytest.toml, .pytest.toml, pytest.ini, .pytest.ini,
    pyproject.toml, tox.ini (nur mit [pytest]), setup.cfg (nur mit
    [tool:pytest]). Eine pytest.ini gilt auch leer."""
    wurzel = _projekt(tmp_path)
    for name, inhalt in dateien.items():
        (wurzel / name).write_text(inhalt, encoding="utf-8")
    r = _umgebung(wurzel)
    if gewaehlt:
        assert r.returncode == 3 and gewaehlt in r.stdout, r.stdout
    else:
        assert r.returncode == 0, r.stdout
        (wurzel / "pytest.ini").unlink()
        assert _umgebung(wurzel).returncode == 3


def test_die_suche_beginnt_beim_pfadargument_und_geht_aufwaerts(tmp_path):
    wurzel = _projekt(tmp_path, pytest__ini="[pytest]\naddopts = -q\n")
    (wurzel / "sub" / "tests").mkdir(parents=True)
    (wurzel / "sub" / "pytest.ini").write_text("[pytest]\naddopts = -n 4\n",
                                               encoding="utf-8")
    r = _umgebung(wurzel, f"{PY} -S -m pytest sub/tests -q")
    assert r.returncode == 3 and "sub/pytest.ini" in r.stdout, r.stdout
    assert _umgebung(wurzel).returncode == 0, "tests/ sieht nur die Wurzel"
    # -c nennt die Datei selbst.
    r = _umgebung(wurzel, f"{PY} -S -m pytest tests -q -c sub/pytest.ini")
    assert r.returncode == 3, r.stdout


def test_eine_unlesbare_toml_ist_ein_hinweis_kein_befund(
        tmp_path, monkeypatch, capsys):
    """Python vor 3.11 ohne tomli: kein Befund (im Zweifel nichts behaupten),
    aber auch nicht still."""
    if not SMOKE_WARTEN.is_file():
        pytest.skip("smoke_warten.py liegt hier nicht")
    spec = importlib.util.spec_from_file_location("smoke_warten_bl363",
                                                  SMOKE_WARTEN)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    wurzel = _projekt(tmp_path, pyproject__toml=PYPROJECT_N)
    monkeypatch.chdir(wurzel)
    monkeypatch.delenv("PYTEST_ADDOPTS", raising=False)
    monkeypatch.setattr(modul, "_toml", None)
    assert modul.umgebung(OHNE_XDIST) == 0
    aus = capsys.readouterr().out
    assert aus.startswith("Hinweis:") and "pyproject.toml" in aus, aus
    assert "ungeprueft" in aus and "Kit-BL-363" in aus, aus


# --- Die Bibliotheken, beide Bahnen -------------------------------------------

def _repo_mit_werkzeug(tmp_path, schale, werkzeug_text=None):
    repo = h._projekt(tmp_path, schale)
    (repo / "team" / "tools").mkdir()
    ziel = repo / "team" / "tools" / "smoke_warten.py"
    if werkzeug_text is None:
        shutil.copy(SMOKE_WARTEN, ziel)
    else:
        ziel.write_text(werkzeug_text, encoding="utf-8")
    return repo


def test_die_selbstpruefung_sieht_die_addopts(tmp_path, schale):
    """Am lebenden Objekt: Die Selbstpruefung nennt die Umgebung statt
    "ROT". Gegen den alten Stand: kein Befund, die Suite laeuft und ist rot."""
    if not SMOKE_WARTEN.is_file():
        pytest.skip("smoke_warten.py liegt hier nicht")
    if sys.version_info < (3, 11):
        pytest.importorskip("tomli")
    repo = _repo_mit_werkzeug(tmp_path, schale)
    (repo / "pyproject.toml").write_text(PYPROJECT_N, encoding="utf-8")
    r = schale.lauf(
        [Schreib("src/modul.py", "y = 2\n"),
         Schreib("tests/test_stufe1_sache.py", "def test_x(): pass\n"),
         Ruf("team_quittung_selbstpruefung", "ralph", "1")],
        cwd=repo, lib=repo / "team" / schale.lib_name,
        env={"TEAM_SMOKE_TEST": OHNE_XDIST, "TEAM_TEST_ORDNER": "tests/",
             "TEAM_SELBSTPRUEFUNG_WARTEN": "0"})
    assert r.returncode != 0, "ungeprueft darf nicht quittiert werden"
    assert "Kit-BL-363" in r.stderr and "pyproject.toml" in r.stderr, r.stderr
    assert "ist ROT" not in r.stderr and "ungeprüft" in r.stderr, r.stderr


def test_ein_hinweis_des_werkzeugs_erreicht_den_lauf(tmp_path, schale):
    """Exit 0 mit Text auf stdout ist ein Hinweis: Er steht auf stderr des
    Laufs und ist kein Befund. Gegen den alten Stand: verworfen."""
    attrappe = ("import sys\n"
                "print('Hinweis: pyproject.toml nicht lesbar - Probe')\n"
                "sys.exit(0)\n")
    repo = _repo_mit_werkzeug(tmp_path, schale, attrappe)
    r = schale.lauf([Ruf("team_smoke_umgebung_pruefen", OHNE_XDIST)],
                    cwd=repo, lib=repo / "team" / schale.lib_name)
    assert r.returncode == 0, (
        f"{schale.name}: Ein Hinweis ist kein Befund — die Pruefung muss "
        f"bestehen.\n{r.stderr}")
    assert "Hinweis: pyproject.toml nicht lesbar" in r.stderr, (
        f"{schale.name}: Der Hinweis des Werkzeugs kommt im Lauf nicht an."
        f"\n{r.stderr}")


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
