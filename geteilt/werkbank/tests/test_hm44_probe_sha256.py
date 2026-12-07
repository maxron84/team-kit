"""HM-44: Die Signier-Probe prüft das Signieren, nicht das Objektformat des Repos."""
import subprocess
import sys

import bausteine


def _git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


def test_sha256_repo_mit_gelingender_signatur(tmp_path):
    repo = tmp_path / "r"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", "--object-format=sha256", str(repo)], check=True, capture_output=True)
    _git(repo, "config", "user.name", "t")
    _git(repo, "config", "user.email", "t@example.org")
    _git(repo, "config", "commit.gpgsign", "true")
    # Attrappe: liest den Rohtext von stdin, schreibt eine gültige Signatur.
    prog = tmp_path / "gpg-attrappe.py"
    prog.write_text(
        "import sys\n"
        "if '--status-fd=2' in sys.argv:\n"
        "    sys.stderr.write('[GNUPG:] SIG_CREATED D 1 8 00 0 FFFF\\n')\n"
        "sys.stdin.buffer.read()\n"
        "sys.stdout.write('-----BEGIN PGP SIGNATURE-----\\n\\nAAAA\\n-----END PGP SIGNATURE-----\\n')\n",
        encoding="utf-8")
    if sys.platform == "win32":
        wrapper = tmp_path / "gpg-attrappe.cmd"
        wrapper.write_text(f'@"{sys.executable}" "{prog}" %*\r\n', encoding="utf-8")
    else:
        wrapper = tmp_path / "gpg-attrappe.sh"
        wrapper.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{prog}" "$@"\n', encoding="utf-8")
        wrapper.chmod(0o755)
    _git(repo, "config", "gpg.program", wrapper.as_posix())
    assert bausteine.commit_hindernisse(repo) == []
