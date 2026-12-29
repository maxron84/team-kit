"""Abnahme K6, Stufe 3 (BL-6): Mit commit.gpgsign=true lehnt bau nur ab, wenn Signieren scheitert.

Vor dem Modell signiert bau einmal probehalber (`git commit-tree -S` auf den leeren Baum, eigener
Objektordner, Frist FRIST_GIT_S); im Repo bleibt davon nichts. Signiert wird mit einem ssh-Schlüssel
ohne Passwort; `ssh-keygen` gehört zu Windows 10/11 und zu OpenSSH.
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

import bausteine
from attrappe_server import Attrappe, stueck

WURZEL = Path(__file__).resolve().parent.parent
LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
FIX = "datei: src/rechner.py\n<<<<<<< SEARCH\n    return a - b\n=======\n    return a + b\n>>>>>>> REPLACE\n"
HAENGT = ("import time\nfrom pathlib import Path\nende = time.monotonic() + 30\nwhile time.monotonic() < ende:\n"
          "    Path({puls!r}).write_text(str(time.monotonic()))\n    time.sleep(0.1)\n")


def _git(wurzel, *args):
    return subprocess.run(["git", "-C", str(wurzel), *args], check=True,
                          capture_output=True).stdout.decode("utf-8", "replace")


@pytest.fixture
def signiert(git_repo, tmp_path):
    """Repo mit commit.gpgsign=true und einem ssh-Schlüssel ohne Passwort."""
    schluessel = tmp_path / "schluessel" / "k"
    schluessel.parent.mkdir()
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "werkbank-test", "-f", str(schluessel)],
                   check=True, capture_output=True)
    _git(git_repo, "config", "gpg.format", "ssh")
    _git(git_repo, "config", "user.signingkey", str(schluessel))
    _git(git_repo, "config", "commit.gpgsign", "true")
    return git_repo


def test_signieren_klappt_kein_hindernis(signiert):
    assert bausteine.commit_hindernisse(signiert) == []


def test_probe_hinterlaesst_nichts_im_repo(signiert):
    def dateien():
        return sorted(p.relative_to(signiert).as_posix() for p in (signiert / ".git").rglob("*") if p.is_file())
    vorher, kopf = dateien(), _git(signiert, "rev-parse", "HEAD")
    bausteine.commit_hindernisse(signiert)
    assert dateien() == vorher and _git(signiert, "rev-parse", "HEAD") == kopf


def test_signieren_scheitert_mit_grund(signiert, tmp_path):
    _git(signiert, "config", "gpg.ssh.program", str(tmp_path / "gibtsnicht.exe"))
    (grund,) = bausteine.commit_hindernisse(signiert)
    assert grund.startswith("commit.gpgsign=true, aber Signieren scheitert: ")
    assert "gibtsnicht" in grund and "\n" not in grund


def test_signieren_haengt_frist_ohne_rest(signiert, tmp_path, monkeypatch):
    puls = tmp_path / "puls.txt"
    programm = tmp_path / "haengt"
    # Unter Windows sucht git nur den Namen hinter dem letzten / und nur als .exe, im PATH
    python = Path(sys.executable).with_suffix(".exe") if os.name == "nt" else Path(sys.executable)
    programm.write_bytes((f"#!{python.as_posix()}\n" + HAENGT.format(puls=str(puls))).encode())
    programm.chmod(0o755)
    _git(signiert, "config", "gpg.ssh.program", str(programm))
    monkeypatch.setattr(bausteine, "FRIST_GIT_S", 3)
    start = time.monotonic()
    (grund,) = bausteine.commit_hindernisse(signiert)
    assert time.monotonic() - start < 20
    assert grund == ("commit.gpgsign=true, aber Signieren antwortet nicht binnen 3 s "
                     "(wartet es auf eine Passworteingabe?)")
    assert puls.exists()  # das Programm lief wirklich
    time.sleep(0.5)
    stand = puls.read_text()
    time.sleep(1.0)
    assert puls.read_text() == stand  # und lebt nicht mehr


def _bau(repo, tmp_path):
    plan = ("# Plan\n\n## Stufe 1 — Addieren\n\nAdd soll addieren.\n\n"
            "```bauauftrag\naendern: src/rechner.py\nabnahme: tests/test_neu.py\n```\n")
    for name, inhalt in {
        "pyproject.toml": '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n',
        "src/rechner.py": "def add(a, b):\n    return a - b\n",
        "tests/test_alt.py": "def test_alt():\n    assert True\n",
        "plans/plan.md": plan,
        "plans/plan/stufe-1/tests/test_neu.py": "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n",
    }.items():
        pfad = repo / name
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text(inhalt, encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "--no-gpg-sign", "-m", "projekt")
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}))
    strom = [stueck({"content": FIX}), stueck({}, finish="stop"),
             stueck(usage={"prompt_tokens": 100, "completion_tokens": 20}), b"data: [DONE]\n\n"]
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    with Attrappe("eigen", stuecke=strom) as a:
        env.update(WERKBANK_URL=a.url, WERKBANK_LMS=str(LMS), ATTRAPPE_LMS_ZUSTAND=str(zustand))
        r = subprocess.run([sys.executable, str(WURZEL / "werkbank.py"), "bau", "plans/plan.md", "1"],
                           cwd=repo, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r, a


def test_bau_signiert_den_commit(signiert, tmp_path):
    r, _ = _bau(signiert, tmp_path)
    assert r.returncode == 0, r.stderr
    assert _git(signiert, "log", "-1", "--format=%s").strip() == "feat(stufe1): Addieren"
    assert "gpgsig" in _git(signiert, "cat-file", "-p", "HEAD")


def test_bau_lehnt_ab_wenn_signieren_scheitert(signiert, tmp_path):
    _git(signiert, "config", "gpg.ssh.program", str(tmp_path / "gibtsnicht.exe"))
    r, a = _bau(signiert, tmp_path)
    assert r.returncode == 3, r.stderr
    assert "commit.gpgsign=true, aber Signieren scheitert" in r.stderr
    assert a.anfragen == [] and bausteine.unsauber(signiert) == []
