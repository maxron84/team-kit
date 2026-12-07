import subprocess
import sys
import time

import pytest

import bausteine
from bausteine import BausteinFehler


def _schreibe(wurzel, name, inhalt=b"x\n"):
    p = wurzel / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(inhalt)
    return p


def _git(wurzel, *args):
    return subprocess.run(["git", "-C", str(wurzel), *args], check=True, capture_output=True).stdout.decode()


def test_ist_wurzel(git_repo, tmp_path):
    assert bausteine.ist_wurzel(git_repo)
    (git_repo / "unter").mkdir()
    assert not bausteine.ist_wurzel(git_repo / "unter")
    assert not bausteine.ist_wurzel(tmp_path / "gibt-es-nicht")


def test_unsauber_aenderung_unversioniert_und_ignoriert(git_repo):
    assert bausteine.unsauber(git_repo) == []
    _schreibe(git_repo, "a.txt")
    _git(git_repo, "add", "a.txt")
    _git(git_repo, "commit", "-q", "-m", "a")
    _schreibe(git_repo, "a.txt", b"anders\n")
    _schreibe(git_repo, "neu/b.txt")
    _schreibe(git_repo, "__pycache__/c.pyc")
    zeilen = bausteine.unsauber(git_repo)
    assert any(z.endswith("a.txt") and z.startswith(" M") for z in zeilen)
    assert any(z == "?? neu/b.txt" for z in zeilen)
    assert not any("__pycache__" in z for z in zeilen)


def test_versioniert(git_repo):
    _schreibe(git_repo, "a.txt")
    assert not bausteine.versioniert(git_repo, "a.txt")
    _git(git_repo, "add", "a.txt")
    assert bausteine.versioniert(git_repo, "a.txt")


def test_unveraendert_mit_crlf_in_der_arbeitskopie(git_repo):
    _schreibe(git_repo, "a.txt", b"eins\nzwei\n")
    _git(git_repo, "add", "a.txt")
    _git(git_repo, "commit", "-q", "-m", "a")
    _schreibe(git_repo, "a.txt", b"eins\r\nzwei\r\n")
    assert bausteine.unveraendert(git_repo, "a.txt")
    _schreibe(git_repo, "a.txt", b"eins\r\ndrei\r\n")
    assert not bausteine.unveraendert(git_repo, "a.txt")
    assert not bausteine.unveraendert(git_repo, "fehlt.txt")


def test_committe_nimmt_nur_die_genannten_pfade(git_repo):
    _schreibe(git_repo, "a.txt")
    _schreibe(git_repo, "weitere.txt")
    kopf = bausteine.committe(git_repo, ["a.txt"], "feat: a")
    assert kopf == _git(git_repo, "rev-parse", "HEAD").strip()
    assert _git(git_repo, "show", "--name-only", "--format=", "HEAD").split() == ["a.txt"]
    assert bausteine.unsauber(git_repo) == ["?? weitere.txt"]


def test_committe_trailer_der_nachricht(git_repo):
    _schreibe(git_repo, "a.txt")
    bausteine.committe(git_repo, ["a.txt"], "feat: a\n\nCo-Authored-By: Wer <wer@example.invalid>")
    trailer = _git(git_repo, "log", "-1", "--format=%(trailers)")
    assert "Co-Authored-By: Wer <wer@example.invalid>" in trailer


def test_committe_mit_ablehnendem_hook_ergibt_fehler_und_keinen_commit(git_repo):
    hook = git_repo / ".git" / "hooks" / "pre-commit"
    hook.write_bytes(b"#!/bin/sh\necho abgelehnt >&2\nexit 1\n")
    hook.chmod(0o755)
    _schreibe(git_repo, "a.txt")
    vorher = _git(git_repo, "rev-parse", "HEAD")
    with pytest.raises(BausteinFehler):
        bausteine.committe(git_repo, ["a.txt"], "feat: a")
    assert _git(git_repo, "rev-parse", "HEAD") == vorher
    assert bausteine.unsauber(git_repo) == ["?? a.txt"]


def test_index_zuruecksetzen(git_repo):
    _schreibe(git_repo, "a.txt")
    _git(git_repo, "add", "a.txt")
    bausteine.index_zuruecksetzen(git_repo, ["a.txt"])
    assert bausteine.unsauber(git_repo) == ["?? a.txt"]


def test_pruefe_liefert_code_und_ausgabe(tmp_path):
    code, aus, sek = bausteine.pruefe(tmp_path, [sys.executable, "-c", "print('hallo'); raise SystemExit(3)"], 30)
    assert code == 3 and "hallo" in aus and sek >= 0


def test_pruefe_umgebung_ohne_pythonpath_und_werkbank(tmp_path, monkeypatch):
    monkeypatch.setenv("PYTHONPATH", "irgendwo")
    monkeypatch.setenv("WERKBANK_X", "1")
    skript = "import os; print(sorted(k for k in os.environ if k == 'PYTHONPATH' or k.startswith('WERKBANK_')))"
    code, aus, _ = bausteine.pruefe(tmp_path, [sys.executable, "-c", skript], 30)
    assert code == 0 and aus.strip() == "[]"


def test_smoke_test_laeuft_in_der_umgebung_des_anwenders(tmp_path, monkeypatch):
    # HM-16: Der Smoke-Test ist der dokumentierte Befehl `python -m pytest -q tests` in der Welt des Anwenders.
    monkeypatch.setenv("PYTHONPATH", "irgendwo")
    monkeypatch.setenv("WERKBANK_X", "1")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_u.py").write_text(
        "import os\n"
        "def test_u():\n"
        "    assert os.environ.get('WERKBANK_X') == '1'\n"
        "    assert os.environ.get('PYTHONPATH') == 'irgendwo'\n")
    code, aus, _ = bausteine.smoke_test(tmp_path)
    assert code == 0, aus


def test_abnahme_bleibt_rein_von_pythonpath_und_werkbank(tmp_path, monkeypatch):
    monkeypatch.setenv("PYTHONPATH", "irgendwo")
    monkeypatch.setenv("WERKBANK_X", "1")
    (tmp_path / "test_r.py").write_text(
        "import os\n"
        "def test_r():\n"
        "    assert 'WERKBANK_X' not in os.environ and 'PYTHONPATH' not in os.environ\n")
    assert bausteine.abnahme(tmp_path, ["test_r.py"])["code"] == 0


def test_pruefe_frist_beendet_den_prozess(tmp_path):
    start = time.monotonic()
    code, _, _ = bausteine.pruefe(tmp_path, [sys.executable, "-c", "import time; time.sleep(30)"], 1)
    assert code == 124
    assert time.monotonic() - start < 15


def test_pruefe_beendet_den_prozess_auch_bei_abbruch(tmp_path, monkeypatch):
    """HM-19: Strg+C im Warten lässt kein Kind zurück, das nach dem Zurücksetzen weiterschreibt."""
    skript = tmp_path / "kind.py"
    skript.write_text("import time\nopen('lebt.txt','w').close()\nwhile True:\n    time.sleep(0.2)\n"
                      "    open('spaet.txt','w').close()\n")
    echt_wait = subprocess.Popen.wait
    gestartet = []

    def wait_mit_abbruch(self, timeout=None):
        gestartet.append(self)
        for _ in range(100):
            if (tmp_path / "lebt.txt").exists():
                break
            time.sleep(0.1)
        raise KeyboardInterrupt

    monkeypatch.setattr(subprocess.Popen, "wait", wait_mit_abbruch)
    with pytest.raises(KeyboardInterrupt):
        bausteine.pruefe(tmp_path, [sys.executable, str(skript)], 30)
    monkeypatch.setattr(subprocess.Popen, "wait", echt_wait)
    assert gestartet[0].wait(timeout=10) is not None
    (tmp_path / "spaet.txt").unlink(missing_ok=True)
    time.sleep(1)
    assert not (tmp_path / "spaet.txt").exists()


def test_abnahme_zaehlt_bestanden_gescheitert_uebersprungen_und_xfail(tmp_path):
    (tmp_path / "test_x.py").write_text(
        "import pytest\n"
        "def test_ok(): pass\n"
        "def test_ok2(): pass\n"
        "def test_rot(): assert False\n"
        "@pytest.mark.skip\n"
        "def test_skip(): pass\n"
        "@pytest.mark.xfail(strict=True)\n"
        "def test_xfail(): assert False\n"
    )
    r = bausteine.abnahme(tmp_path, ["test_x.py"])
    assert r["code"] == 1
    assert (r["gesammelt"], r["bestanden"], r["gescheitert"], r["fehler"], r["uebersprungen"]) == (5, 2, 1, 0, 2)
    assert "test_rot" in r["ausgabe"]


def test_stolperdraht_meldet_neuen_commit_und_neue_datei(git_repo):
    vorher = bausteine.zustand(git_repo)
    assert bausteine.abweichung(vorher, bausteine.zustand(git_repo)) == ""
    _schreibe(git_repo, "neu.txt")
    assert "neu.txt" in bausteine.abweichung(vorher, bausteine.zustand(git_repo))
    _git(git_repo, "add", "neu.txt")
    _git(git_repo, "commit", "-q", "-m", "neu")
    assert "HEAD" in bausteine.abweichung(vorher, bausteine.zustand(git_repo))


def test_stolperdraht_ohne_repo_prueft_nichts(tmp_path):
    assert bausteine.zustand(tmp_path) is None
    assert bausteine.abweichung(None, None) == ""


def test_pruefe_schreibt_keinen_bytecode(git_repo):
    _schreibe(git_repo, "m.py", b"X = 1\n")
    code, _, _ = bausteine.pruefe(git_repo, [sys.executable, "-c", "import m"], 30)
    assert code == 0
    assert not (git_repo / "__pycache__").exists()
