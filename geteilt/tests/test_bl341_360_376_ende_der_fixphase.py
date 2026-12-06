#!/usr/bin/env python3
"""BL-341, BL-360 (4), BL-376: Was am Ende der Fix-Phase gemessen und
berichtet wird.

BL-341 (`Feld G`), Entscheid des Owners 2026-12-04: ja, eng geschnitten; die
Bauphase nicht
    Nach Franks letztem Commit mass niemand mehr: Sein Docs-Commit trug ein
    BEL, die Suite am HEAD war rot, und die Vollautomatik meldete "beendet".
    Die volle Suite am Phasenende lief nur, wenn die Stufen mit dem schnellen
    Befehl verifiziert hatten. Jetzt laeuft sie am Ende der FIX-Phase auch
    ohne ihn, sobald die Fix-Phase committet hat; rot setzt das Gate (Exit
    44). Der Start der Fix-Phase steht in `.team-logs/fixphase-start` und
    ueberlebt einen Abbruch — ein wiederaufgenommener Lauf (BL-217) misst
    auch die Commits des abgebrochenen.

BL-360 (4) (`Feld H`)
    Die Dauer der Suite erreichte den Bericht nie; die 75-%-Warnung aus
    BL-232 steht nur in der Selbstpruefung, die ein Lauf mit Promise nie
    erreicht. Jetzt nennt der Abschlussbericht die juengste Dauer — die
    eigene Messung am Phasenende, sonst den Zwei-Schritt-Weg — und warnt ab
    75 % der Frist. Ohne Dauer: "unbekannt", kein Schaetzwert.

BL-376 (`Feld I`)
    Die Rundenlimit-Warnung kam auch nach einem regulaeren Ende in der
    letzten erlaubten Runde. Jetzt nur, wenn die Schleife NICHT mit "nichts
    mehr zu tun" endete.
"""
import os
import subprocess
import uuid
from pathlib import Path

import pytest

import conftest
import test_bl207_vordergrund_zeitlimit_und_paralleler_lauf as h207
import test_bl241_fixphase_hat_einen_eigenen_einstieg as v
from conftest import ueberspringe_ohne_bahn, verlange_bash, verlange_pwsh

FRANK_COMMIT_BASH = """#!/usr/bin/env bash
echo "STUB frank"
z=.team-logs/frank-zaehler
n=$(( $(cat "$z" 2>/dev/null || echo 0) + 1 )); echo "$n" > "$z"
if [ "$n" -eq 1 ]; then
  echo x > fix.txt && git add fix.txt && git commit -qm 'fix(uat): x (HM-1)'
  echo y > doku.txt && git add doku.txt && git commit -qm 'docs: y (HM-1)'
  exit 0
fi
exit 3
"""

FRANK_COMMIT_PWSH = """[Console]::Out.WriteLine('STUB frank')
$z = '.team-logs/frank-zaehler'
$n = 1 + $(if (Test-Path $z) { [int](Get-Content $z) } else { 0 })
Set-Content -LiteralPath $z -Value $n
if ($n -eq 1) {
    Set-Content -LiteralPath 'fix.txt' -Value 'x'
    & git add fix.txt 2>&1 | Out-Null
    & git commit -qm 'fix(uat): x (HM-1)' 2>&1 | Out-Null
    Set-Content -LiteralPath 'doku.txt' -Value 'y'
    & git add doku.txt 2>&1 | Out-Null
    & git commit -qm 'docs: y (HM-1)' 2>&1 | Out-Null
    exit 0
}
exit 3
"""


def _git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True,
                          text=True, encoding="utf-8", errors="replace",
                          check=True).stdout.strip()


def _suite(repo, bahn, code=1, schlaf=0):
    """Die 'volle Suite': ein Skript mit festem Exit, auf Wunsch langsam.

    Der Name ist je Aufruf eigen. Der Parallellauf-Schutz (BL-207) sucht den
    Befehl in der Prozesstabelle der ganzen Maschine; unter pytest-xdist lief
    daneben das './voll.sh' eines anderen Falls (30 s Schlaf), und drei Faelle
    endeten mit 0 statt 44 (Feld H, Update vom 2026-12-06, `-n auto` in
    dessen pyproject.toml)."""
    name = f"voll-{uuid.uuid4().hex[:8]}"
    if bahn == "bash":
        pfad = repo / f"{name}.sh"
        pfad.write_text(f"#!/usr/bin/env bash\nsleep {schlaf}\necho voll\nexit {code}\n",
                        encoding="utf-8", newline="\n")
        pfad.chmod(0o755)
        return f"./{name}.sh"
    (repo / f"{name}.ps1").write_text(
        f"Start-Sleep -Seconds {schlaf}\n[Console]::Out.WriteLine('voll')\nexit {code}\n",
        encoding="utf-8-sig")
    return f"./{name}.ps1"


def _projekt(tmp_path, bahn, frank=None):
    ueberspringe_ohne_bahn(bahn)
    if bahn == "bash":
        verlange_bash()
        repo = v._bash_projekt(tmp_path)
        if frank is not None:
            (repo / "frank.sh").write_text(frank, encoding="utf-8", newline="\n")
            (repo / "frank.sh").chmod(0o755)
    else:
        verlange_pwsh()
        repo = v._pwsh_projekt(tmp_path)
        if frank is not None:
            (repo / "frank.ps1").write_text(frank, encoding="utf-8-sig")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "stub", "--allow-empty")
    return repo


def _fixphase(repo, bahn, **env):
    env.setdefault("TEAM_SMOKE_TEST_SCHNELL", "")
    # Ein Fehlalarm des Parallellauf-Schutzes soll scheitern, nicht warten.
    env.setdefault("TEAM_SELBSTPRUEFUNG_WARTEN", "0")
    if bahn == "bash":
        return v._bash(repo, "fixphase.sh", **env)
    return v._pwsh(repo, "fixphase.ps1", **env)


BAHNEN = ("bash", "pwsh")


def _frank_mit_commit(bahn):
    return FRANK_COMMIT_BASH if bahn == "bash" else FRANK_COMMIT_PWSH


# --- BL-341 -------------------------------------------------------------------

@pytest.mark.parametrize("bahn", BAHNEN)
def test_nach_dem_letzten_fix_misst_die_volle_suite(tmp_path, bahn):
    """Der Feldfall: Frank committet Fix und Docs, die volle Suite ist rot, ein
    schneller Befehl ist nicht gesetzt. Vorher: Exit 0, "Vollautomatik
    beendet" auf einem roten HEAD."""
    repo = _projekt(tmp_path, bahn, _frank_mit_commit(bahn))
    voll = _suite(repo, bahn, code=1)
    r = _fixphase(repo, bahn, TEAM_SMOKE_TEST=voll)
    aus = r.stdout + r.stderr
    assert r.returncode == 44, f"{bahn}: Exit {r.returncode}, erwartet 44\n{aus}"
    assert "Kit-BL-341" in aus and "Volle Suite ROT am Ende der Fix-Phase" in aus, aus
    assert "GATE ROT" in aus, aus


@pytest.mark.parametrize("bahn", BAHNEN)
def test_ohne_commit_in_der_fixphase_keine_volle_suite(tmp_path, bahn):
    """Die Abgrenzung: Hat die Fix-Phase nichts committet, gilt, was die
    Rollen gemessen haben — kein zusaetzlicher Lauf. Den bash-Fall haelt auch
    test_bl232; hier steht der pwsh-Zwilling daneben."""
    repo = _projekt(tmp_path, bahn)
    voll = _suite(repo, bahn, code=1)
    r = _fixphase(repo, bahn, TEAM_SMOKE_TEST=voll)
    aus = r.stdout + r.stderr
    assert r.returncode == 0, f"{bahn}: Exit {r.returncode}\n{aus}"
    assert "Volle Suite" not in aus, aus


def test_die_wiederaufnahme_misst_die_commits_des_abgebrochenen_laufs(tmp_path):
    """Ein Lauf brach in der Fix-Phase ab, nachdem Frank committet hatte; der
    naechste nimmt den Faden bei Phase 4 auf, und Frank hat nichts mehr zu
    tun. Der Start der Fix-Phase steht noch in .team-logs/ — gemessen wird
    trotzdem. Ein frischer Start an derselben Stelle misst nicht."""
    repo = _projekt(tmp_path, "bash")
    start = _git(repo, "rev-parse", "HEAD")
    (repo / "fix.txt").write_text("x\n", encoding="utf-8")
    _git(repo, "add", "fix.txt")
    _git(repo, "commit", "-qm", "fix(uat): x (HM-1)")
    voll = _suite(repo, "bash", code=1)
    (repo / ".team-logs" / "fixphase-start").write_text(start + "\n", encoding="utf-8")
    r = _fixphase(repo, "bash", TEAM_SMOKE_TEST=voll)
    aus = r.stdout + r.stderr
    assert r.returncode == 44 and "Kit-BL-341" in aus, aus
    # Gegenprobe: ohne die Marke beginnt die Fix-Phase hier — nichts zu messen.
    (repo / ".team-logs" / "fixphase-start").unlink(missing_ok=True)
    (repo / ".team-gate-rot").unlink(missing_ok=True)
    r = _fixphase(repo, "bash", TEAM_SMOKE_TEST=voll)
    aus = r.stdout + r.stderr
    assert r.returncode == 0 and "Volle Suite" not in aus, aus
    assert not (repo / ".team-logs" / "fixphase-start").exists(), (
        "Am regulaeren Ende faellt die Marke weg, wie der Phasen-Zeiger.")


@pytest.mark.parametrize("bahn", BAHNEN)
def test_ein_paralleler_lauf_wird_nicht_ueberrannt(tmp_path, bahn):
    """Franks Suite laeuft noch (er hat sie nicht abgewartet): Die volle Suite
    stellt keine zweite daneben — zwei Laeufe kollidieren und melden Rot fuer
    einen gruenen Baum (BL-207). Nach der Frist: "NICHT gemessen", kein Gate.

    Die bash-Bahn erkennt den Lauf an `ps -eo args=`; die MSYS-`ps` von Git
    for Windows zeigt keine Kommandozeilen, dort ueberspringt der Fall mit
    dem Grund aus test_bl207 (am Windows-Nachweis 2026-12-05 war er dort rot:
    Exit 44). Der pwsh-Zwilling liest `Win32_Process` und laeuft gerade dort."""
    repo = _projekt(tmp_path, bahn, _frank_mit_commit(bahn))
    if bahn == "bash":
        h207._verlange_prozesstabelle_mit_argumenten(conftest.Schale("bash"))
    voll = _suite(repo, bahn, code=1, schlaf=30)
    # Die Kommandozeile traegt den Befehl woertlich — die Spur, an der die
    # Erkennung ihn findet (wie test_bl207).
    befehl = ([conftest.BASH or "bash", voll] if bahn == "bash" else
              ["pwsh", "-NoProfile", "-NonInteractive", "-Command", f"& '{voll}'"])
    laeufer = subprocess.Popen(befehl, cwd=repo,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        r = _fixphase(repo, bahn, TEAM_SMOKE_TEST=voll, TEAM_SELBSTPRUEFUNG_WARTEN="1")
    finally:
        laeufer.kill()
        laeufer.wait()
    aus = r.stdout + r.stderr
    assert r.returncode == 0, f"{bahn}: Exit {r.returncode}\n{aus}"
    assert "Es läuft noch ein Verifikationslauf" in aus and "NICHT gemessen" in aus, aus
    assert not (repo / ".team-gate-rot").exists(), "ungemessen ist nicht rot (BL-207)"


# --- BL-360 (4) ---------------------------------------------------------------

@pytest.mark.parametrize("bahn", BAHNEN)
def test_der_bericht_nennt_die_dauer_und_warnt_ab_drei_vierteln(tmp_path, bahn):
    """Die volle Suite am Ende der Fix-Phase braucht 2 s, die Frist ist 2 s.
    Vorher: kein Wort im Bericht — die Warnung stand nur in der
    Selbstpruefung."""
    repo = _projekt(tmp_path, bahn, _frank_mit_commit(bahn))
    voll = _suite(repo, bahn, code=0, schlaf=2)
    r = _fixphase(repo, bahn, TEAM_SMOKE_TEST=voll, TEAM_SMOKE_TEST_TIMEOUT="2")
    aus = r.stdout + r.stderr
    assert r.returncode == 0, f"{bahn}: Exit {r.returncode}\n{aus}"
    assert "Suite-Dauer: zuletzt" in aus and "volle Suite am Ende der Fix-Phase" in aus, aus
    assert "mehr als 75 % der Frist" in aus and "Kit-BL-360" in aus, aus


@pytest.mark.parametrize("bahn", BAHNEN)
def test_ohne_messung_heisst_die_dauer_unbekannt(tmp_path, bahn):
    """Kein Lauf am Phasenende, kein Zwei-Schritt-Lauf: "unbekannt", kein
    Schaetzwert."""
    repo = _projekt(tmp_path, bahn)
    r = _fixphase(repo, bahn, TEAM_SMOKE_TEST=_suite(repo, bahn, code=0))
    aus = r.stdout + r.stderr
    assert r.returncode == 0, f"{bahn}: Exit {r.returncode}\n{aus}"
    assert "Suite-Dauer: unbekannt" in aus, aus
    assert "75 %" not in aus, aus


# --- BL-376 -------------------------------------------------------------------

@pytest.mark.parametrize("bahn", BAHNEN)
def test_ein_regulaeres_ende_in_der_letzten_runde_warnt_nicht(tmp_path, bahn):
    """TEAM_MAX_RUNDEN=1, und Frank hat nichts zu tun. Vorher: "WARNUNG:
    Rundenlimit (1) erreicht" nach einem sauberen Ende."""
    repo = _projekt(tmp_path, bahn)
    r = _fixphase(repo, bahn, TEAM_MAX_RUNDEN="1")
    aus = r.stdout + r.stderr
    assert r.returncode == 0, f"{bahn}: Exit {r.returncode}\n{aus}"
    assert "nichts mehr zu tun" in aus, aus
    assert "Rundenlimit" not in aus, aus


@pytest.mark.parametrize("bahn", BAHNEN)
def test_arbeit_bis_zum_limit_warnt_wie_bisher(tmp_path, bahn):
    """Die Gegenrichtung: Frank scheitert in jeder Runde — dann bleibt die
    Warnung. Eine Pruefung, die nie anschlaegt, ist keine."""
    frank = ('#!/usr/bin/env bash\necho "STUB frank"\nexit 1\n' if bahn == "bash"
             else "[Console]::Out.WriteLine('STUB frank')\nexit 1\n")
    repo = _projekt(tmp_path, bahn, frank)
    r = _fixphase(repo, bahn, TEAM_MAX_RUNDEN="1", TEAM_FIX_MAX_STAGNATION="5")
    aus = r.stdout + r.stderr
    assert "WARNUNG: Rundenlimit (1) erreicht" in aus, f"{bahn}\n{aus}"


if __name__ == "__main__":
    import sys
    sys.exit(pytest.main([__file__, "-q"]))
