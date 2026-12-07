"""HM-45: Die Signier-Probe urteilt über den Ausgang von git, nicht über Kinder, die die Ausgabe-Griffe halten.

Mit echtem git ist das nicht auslösbar (git liest gpg selbst über Pipes und hinge mit); darum ersetzt der Test
nur den `commit-tree`-Aufruf durch ein Stand-in, das mit Code 0 endet und ein Kind mit den geerbten Griffen
zurücklässt — das Verhalten eines Dienstes, der Griffe erbt und nicht schließt.
"""
import os
import subprocess
import sys
import time

import bausteine

STANDIN = (
    "import subprocess, sys\n"
    "k = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(300)'], close_fds=False)\n"
    "open(sys.argv[1], 'w').write(str(k.pid))\n"
)


def _git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


def test_kind_mit_geerbten_griffen_haelt_die_probe_nicht_auf(tmp_path, monkeypatch):
    repo = tmp_path / "r"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True, capture_output=True)
    _git(repo, "config", "user.name", "t")
    _git(repo, "config", "user.email", "t@example.org")
    _git(repo, "config", "commit.gpgsign", "true")
    pidd = tmp_path / "kind.pid"
    echt = subprocess.Popen

    def popen(cmd, *a, **kw):
        if "commit-tree" in cmd:
            cmd = [sys.executable, "-c", STANDIN, str(pidd)]
        return echt(cmd, *a, **kw)

    monkeypatch.setattr(bausteine.subprocess, "Popen", popen)
    monkeypatch.setattr(bausteine, "FRIST_GIT_S", 8)
    start = time.monotonic()
    try:
        gruende = bausteine.commit_hindernisse(repo)
        dauer = time.monotonic() - start
    finally:
        if pidd.is_file():
            pid = pidd.read_text().strip()
            if os.name == "nt":
                subprocess.run(["taskkill", "/F", "/T", "/PID", pid], capture_output=True)
            else:
                try:
                    os.kill(int(pid), 9)
                except OSError:
                    pass
    assert gruende == []
    assert dauer < 6
