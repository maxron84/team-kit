#!/usr/bin/env python3
"""BL-369: Nach einem Versionsschnitt landen CHANGELOG-Eintraege unter der
alten Version.

DER FELDBEFUND (`Feld I`, zwei Meldungen)
    Nach dem Schnitt stand unter `## [Unreleased]` ein leerer Block, darunter
    `## [0.1.0]` mit `### Fixes` und `### Added`. Frank sollte „unter
    `### Fixes`" eintragen und fand die Ueberschrift nur unter der Version —
    drei von fuenf Fixen landeten dort, bei Ralph sechs von sieben Stufen.
    Sie fehlten in den naechsten Versionsnotizen, und keine Erfolgspruefung
    las den CHANGELOG.

WAS GEBAUT IST (Entscheid des Owners 2026-12-04: Ralph schreibt je Stufe einen
Eintrag; Prompt und Pruefung gelten fuer beide Rollen)
    * `team/tools/changelog.py pruefen --seit REV`: jede hinzugefuegte Zeile
      unter der ersten Versionsueberschrift, mit Zeile; mit `--fund HM-N`, ob
      die Fundnummer im Block steht; mit `--verlangt`, ob der Lauf ueberhaupt
      etwas in den Block geschrieben hat. Exit 3 = Hinweise.
    * Frank ruft es nach der Dreisatz-Pruefung (`--fund`), Ralph in seinem
      Nachlauf nach der Quittung (`--verlangt`), die Vollautomatik im
      Abschlussbericht ueber den ganzen Lauf. Ein Hinweis, kein Exit, kein
      Rollback.
    * Prompts beider Rollen: im Block, nie unter einer Versionsnummer; fehlt
      die Ueberschrift dort, wird sie dort angelegt. Der Architekt und
      `TEAM.md` lassen beim Schnitt die leeren Ueberschriften stehen.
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
from conftest import (entrypoint_pfad, kit_pfad, kopiere_team_namensraum,  # noqa: E402
                      pfad_voran, quelle, ueberspringe_ohne_bahn, werkzeug_wert)

WERKZEUG = kit_pfad("tools", "changelog.py")
LF = b"\n"

GESCHNITTEN = """# Changelog

## [Unreleased]

## [0.1.0] — 2026-11-02

### Fixes

- **Alter Fix** (HM-1).

### Added

- Stufe 1.
"""


def _git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True,
                          text=True, encoding="utf-8", errors="replace",
                          check=True).stdout.strip()


def _repo(tmp_path, changelog=GESCHNITTEN):
    repo = tmp_path / "repo"
    repo.mkdir()
    for befehl in (["init", "-q"], ["config", "user.email", "t@l"],
                   ["config", "user.name", "T"],
                   ["config", "core.autocrlf", "false"]):
        _git(repo, *befehl)
    (repo / "CHANGELOG.md").write_bytes(changelog.encode("utf-8"))
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "start")
    return repo, _git(repo, "rev-parse", "HEAD")


def _schreibe(repo, text, nachricht="arbeit"):
    (repo / "CHANGELOG.md").write_bytes(text.encode("utf-8"))
    _git(repo, "commit", "-qam", nachricht)


def _pruefe(repo, *args):
    return subprocess.run([sys.executable, str(WERKZEUG), "pruefen", *args],
                          cwd=repo, capture_output=True, text=True,
                          encoding="utf-8", errors="replace",
                          env={k: v for k, v in os.environ.items()
                               if k != "TEAM_CHANGELOG"})


# --- Das Werkzeug -------------------------------------------------------------

def test_der_feldfall_frank_traegt_unter_der_version_ein(tmp_path):
    """Leerer [Unreleased]-Block, `### Fixes` nur unter `## [0.1.0]`:
    Franks Eintrag landet unter der Version — Hinweis mit Zeile. Vorher
    meldete Frank „Dreisatz verifiziert", und niemand las den CHANGELOG."""
    repo, start = _repo(tmp_path)
    _schreibe(repo, GESCHNITTEN.replace(
        "### Fixes\n\n- **Alter Fix** (HM-1).",
        "### Fixes\n\n- **Neuer Fix** (HM-7).\n- **Alter Fix** (HM-1)."))
    r = _pruefe(repo, "--seit", start, "--fund", "HM-7")
    assert r.returncode == 3, r.stdout + r.stderr
    assert "CHANGELOG.md:9:" in r.stdout and "## [0.1.0]" in r.stdout, r.stdout
    assert "HM-7 steht nicht im [Unreleased]-Block" in r.stdout, r.stdout
    assert "Kit-BL-369" in r.stdout


def test_ein_eintrag_im_block_bleibt_still(tmp_path):
    repo, start = _repo(tmp_path)
    _schreibe(repo, GESCHNITTEN.replace(
        "## [Unreleased]\n",
        "## [Unreleased]\n\n### Fixes\n\n- **Neuer Fix** (HM-7).\n"))
    r = _pruefe(repo, "--seit", start, "--fund", "HM-7")
    assert (r.returncode, r.stdout) == (0, ""), r.stdout + r.stderr


def test_ralph_traegt_unter_der_version_ein(tmp_path):
    """Dieselbe Bauart bei Ralph, mit `### Added`."""
    repo, start = _repo(tmp_path)
    _schreibe(repo, GESCHNITTEN.replace("- Stufe 1.\n", "- Stufe 2.\n- Stufe 1.\n"))
    r = _pruefe(repo, "--seit", start, "--verlangt")
    assert r.returncode == 3, r.stdout + r.stderr
    assert "CHANGELOG.md:13:" in r.stdout, r.stdout
    assert "nichts in den [Unreleased]-Block" in r.stdout, r.stdout


def test_ralph_mit_eintrag_im_block_bleibt_still(tmp_path):
    repo, start = _repo(tmp_path)
    _schreibe(repo, GESCHNITTEN.replace(
        "## [Unreleased]\n", "## [Unreleased]\n\n### Added\n\n- Stufe 2.\n"))
    r = _pruefe(repo, "--seit", start, "--verlangt")
    assert (r.returncode, r.stdout) == (0, ""), r.stdout + r.stderr


def test_ohne_versionsschnitt_ist_alles_im_block(tmp_path):
    """Ein CHANGELOG ohne Versionsueberschrift: Alles ist [Unreleased]."""
    text = "# Changelog\n\n## [Unreleased]\n\n### Fixes\n"
    repo, start = _repo(tmp_path, text)
    _schreibe(repo, text + "\n- **Fix** (HM-2).\n")
    r = _pruefe(repo, "--seit", start, "--fund", "HM-2")
    assert (r.returncode, r.stdout) == (0, ""), r.stdout + r.stderr


def test_eine_fremde_fundnummer_zaehlt_nicht(tmp_path):
    """HM-1 ist nicht HM-12: Die Nummer wird als ganze gesucht."""
    repo, start = _repo(tmp_path)
    _schreibe(repo, GESCHNITTEN.replace(
        "## [Unreleased]\n", "## [Unreleased]\n\n### Fixes\n\n- Fix (HM-12).\n"))
    r = _pruefe(repo, "--seit", start, "--fund", "HM-1")
    assert r.returncode == 3 and "HM-1 steht nicht" in r.stdout, r.stdout


def test_crlf_zaehlt_wie_lf(tmp_path):
    """Ein CHANGELOG mit CRLF (Windows, autocrlf aus) wird gleich gelesen."""
    repo, start = _repo(tmp_path, GESCHNITTEN.replace("\n", "\r\n"))
    _schreibe(repo, GESCHNITTEN.replace("\n", "\r\n").replace(
        "## [Unreleased]\r\n", "## [Unreleased]\r\n\r\n### Fixes\r\n\r\n- Fix (HM-3).\r\n"))
    r = _pruefe(repo, "--seit", start, "--fund", "HM-3")
    assert (r.returncode, r.stdout) == (0, ""), r.stdout + r.stderr


def test_ein_unbekannter_stand_ist_nicht_geprueft(tmp_path):
    repo, _ = _repo(tmp_path)
    r = _pruefe(repo, "--seit", "0" * 40)
    assert r.returncode == 1 and "NICHT geprueft" in r.stderr, r.stderr


def test_ohne_seit_ist_ein_bedienfehler(tmp_path):
    repo, _ = _repo(tmp_path)
    r = _pruefe(repo)
    assert r.returncode == 2 and "--seit" in r.stderr, r.stderr


# --- Die Rollen ---------------------------------------------------------------

BEUTEBUCH = """# Beutebuch

## Funde

### HM-7 — Der Ton fehlt
- **Angreifer**: Harry
- **Schweregrad**: klein
- **Status**: an Frank übergeben
- **Reproschritte**: 1. `ton()` aufrufen
- **Erwartung**: 1
- **Realität**: 0
- **Betrifft**: `src/app.py`
- **Reproducer-Test**: `tests/test_hm7_ton.py`
"""

PLAN = "# Kaskade 1 — Ton\nRALPH_CAP=1\n\n## Stufe 1 — Ton pruefen\n"

FRANK_BASH = """#!/usr/bin/env bash
set -e
printf 'def ton():\\n    return 1\\n' > src/app.py
printf 'from src.app import ton\\n\\n\\ndef test_ton():\\n    assert ton() == 1\\n' > tests/test_hm7_ton.py
git add src/app.py tests/test_hm7_ton.py >&2
git commit -q -m 'fix(uat): Ton repariert (HM-7)' >&2
cp "$BL369_CHANGELOG" CHANGELOG.md
"{python}" team/tools/beutebuch.py set HM-7 'erledigt (Frank-Fix, abc1234)' >&2
git add CHANGELOG.md plans/beutebuch.md >&2
git commit -q -m 'docs: CHANGELOG und Status (HM-7)' >&2
cat <<'TEAMJSON'
{antwort}
TEAMJSON
"""

FRANK_PWSH = """param()
Set-Content -LiteralPath 'src/app.py' -Value "def ton():`n    return 1" -NoNewline
Set-Content -LiteralPath 'tests/test_hm7_ton.py' -Value "from src.app import ton`n`n`ndef test_ton():`n    assert ton() == 1`n" -NoNewline
& git add src/app.py tests/test_hm7_ton.py 2>&1 | Out-Null
& git commit -q -m 'fix(uat): Ton repariert (HM-7)' 2>&1 | Out-Null
Copy-Item -LiteralPath $env:BL369_CHANGELOG -Destination 'CHANGELOG.md' -Force
& '{python}' team/tools/beutebuch.py set HM-7 'erledigt (Frank-Fix, abc1234)' 2>&1 | Out-Null
& git add CHANGELOG.md plans/beutebuch.md 2>&1 | Out-Null
& git commit -q -m 'docs: CHANGELOG und Status (HM-7)' 2>&1 | Out-Null
Write-Output @'
{antwort}
'@
exit 0
"""

RALPH_BASH = """#!/usr/bin/env bash
set -e
printf 'def test_stufe():\\n    assert True\\n' > tests/test_stufe1.py
git add tests/test_stufe1.py >&2
git commit -q -m 'feat(stufe1): Ton geprueft' >&2
cat <<'TEAMJSON'
{antwort}
TEAMJSON
"""

RALPH_PWSH = """param()
Set-Content -LiteralPath 'tests/test_stufe1.py' -Value "def test_stufe():`n    assert True`n" -NoNewline
& git add tests/test_stufe1.py 2>&1 | Out-Null
& git commit -q -m 'feat(stufe1): Ton geprueft' 2>&1 | Out-Null
Write-Output @'
{antwort}
'@
exit 0
"""


def _antwort(promise):
    return json.dumps({"subtype": "success", "is_error": False,
                       "stop_reason": "end_turn", "num_turns": 3,
                       "result": f"Fertig. <promise>{promise}</promise>",
                       "total_cost_usd": 0.0}, ensure_ascii=False)


def _stub(tmp_path, schale, bash_text, pwsh_text, promise):
    werte = {"python": conftest.PYTHON_BEFEHL, "antwort": _antwort(promise)}
    if schale.name == "bash":
        stub = tmp_path / "claude-stub.sh"
        stub.write_text(bash_text.format(**werte), encoding="utf-8", newline="\n")
        stub.chmod(0o755)
        return stub.as_posix()
    stub = tmp_path / "claude-stub.ps1"
    stub.write_text(pwsh_text.format(**werte), encoding="utf-8-sig", newline="\n")
    return str(stub)


def _projekt(tmp_path, schale, rolle, stub_wert):
    repo = tmp_path / "repo"
    for ordner in ("src", "tests", "plans"):
        (repo / ordner).mkdir(parents=True, exist_ok=True)
    wrapper = entrypoint_pfad(f"{rolle}{schale.endung}")
    if not wrapper.is_file():
        pytest.skip(f"{wrapper.name} liegt in dieser Ablage nicht")
    shutil.copy(wrapper, repo / wrapper.name)
    kopiere_team_namensraum(repo / "team")
    schale.config_schreiben(repo, {
        "TEAM_DOMAENEN": "produkt", "TEAM_PRODUKTIVCODE": "src/",
        "TEAM_TEST_ORDNER": "tests/", "TEAM_PLAN_ORDNER": "plans/",
        "TEAM_BEUTEBUCH": "plans/beutebuch.md",
        "TEAM_BEUTEBUCH_TOOL": werkzeug_wert("team/tools/beutebuch.py"),
        "TEAM_KOSTEN_TOOL": werkzeug_wert("team/tools/kosten.py"),
        "TEAM_CLAUDE_BIN": stub_wert,
        "TEAM_CHANGELOG": "CHANGELOG.md", "TEAM_BACKLOG": "plans/backlog.md",
        "TEAM_ROADMAP": "plans/roadmap.md",
        "TEAM_ERMITTLUNGSAKTEN": "plans/ermittlungsakten",
        "TEAM_FEAT_PRAEFIX": "feat", "TEAM_FIX_PRAEFIX": "fix(uat)",
    })
    (repo / "src" / "app.py").write_bytes(b"def ton():" + LF + b"    return 0" + LF)
    (repo / "CHANGELOG.md").write_bytes(GESCHNITTEN.encode("utf-8"))
    (repo / "plans" / "beutebuch.md").write_bytes(BEUTEBUCH.encode("utf-8"))
    (repo / "plans" / "ralph-kaskade-1-ton.md").write_bytes(PLAN.encode("utf-8"))
    (repo / ".ralph-plan").write_bytes(b"plans/ralph-kaskade-1-ton.md" + LF)
    (repo / ".ralph-state").write_bytes(b"1" + LF)
    (repo / ".gitignore").write_bytes(
        b".team-logs/" + LF + b".ralph-logs/" + LF + b".frank-attempts" + LF
        + b".ralph-state" + LF + b".team-loop.lock" + LF)
    for befehl in (["init", "-q"], ["config", "user.email", "t@l"],
                   ["config", "user.name", "T"],
                   ["config", "core.autocrlf", "false"], ["add", "-A"],
                   ["commit", "-qm", "fixture"]):
        subprocess.run(["git", *befehl], cwd=repo, check=True,
                       capture_output=True)
    return repo


def _fahre(repo, schale, rolle, tmp_path, stub_wert, changelog_neu):
    neu = tmp_path / "CHANGELOG-neu.md"
    neu.write_bytes(changelog_neu.encode("utf-8"))
    if schale.name == "bash":
        befehl = [conftest.BASH or "bash", str(repo / f"{rolle}.sh")]
    else:
        befehl = ["pwsh", "-NoProfile", "-NonInteractive", "-File",
                  str(repo / f"{rolle}.ps1")]
    umgebung = dict(os.environ)
    for weg in ("ANTHROPIC_API_KEY", "TEAM_REDTEAM_FOCUS", "TEAM_SMOKE_TEST",
                "TEAM_SMOKE_TEST_SCHNELL", "TEAM_WEITERER_CODE", "TEAM_CHANGELOG"):
        umgebung.pop(weg, None)
    umgebung.update(AUTH_MODE="abo", TEAM_LOCK_HELD="1",
                    TEAM_CLAUDE_BIN=stub_wert, BL369_CHANGELOG=str(neu))
    return subprocess.run(befehl, cwd=repo, env=umgebung, capture_output=True,
                          text=True, encoding="utf-8", errors="replace",
                          stdin=subprocess.DEVNULL, timeout=300)


UNTER_DER_VERSION = GESCHNITTEN.replace(
    "### Fixes\n\n- **Alter Fix** (HM-1).",
    "### Fixes\n\n- **Ton repariert** (HM-7).\n- **Alter Fix** (HM-1).")
IM_BLOCK = GESCHNITTEN.replace(
    "## [Unreleased]\n", "## [Unreleased]\n\n### Fixes\n\n- **Ton repariert** (HM-7).\n")


def test_frank_meldet_einen_eintrag_unter_der_version(tmp_path, schale):
    """Der Feldfall ueber `frank.*`: Der Fix ist richtig, der Dreisatz komplett,
    der Eintrag steht unter `## [0.1.0]`. Exit bleibt 0 (ein Hinweis, kein
    Urteil), aber der Hinweis steht da. Vorher: „Dreisatz verifiziert" ohne
    ein Wort."""
    stub = _stub(tmp_path, schale, FRANK_BASH, FRANK_PWSH, "FRANK_FIX_COMPLETE")
    repo = _projekt(tmp_path, schale, "frank", stub)
    r = _fahre(repo, schale, "frank", tmp_path, stub, UNTER_DER_VERSION)
    aus = r.stdout + r.stderr
    assert r.returncode == 0, f"{schale.name}: Exit {r.returncode}\n{aus}"
    assert "Dreisatz verifiziert" in r.stdout, aus
    assert "Kit-BL-369" in aus and "CHANGELOG.md:" in aus, (
        f"{schale.name}: Frank meldet den Eintrag unter der Version nicht.\n{aus}")


def test_frank_mit_eintrag_im_block_bleibt_still(tmp_path, schale):
    stub = _stub(tmp_path, schale, FRANK_BASH, FRANK_PWSH, "FRANK_FIX_COMPLETE")
    repo = _projekt(tmp_path, schale, "frank", stub)
    r = _fahre(repo, schale, "frank", tmp_path, stub, IM_BLOCK)
    aus = r.stdout + r.stderr
    assert r.returncode == 0, f"{schale.name}: Exit {r.returncode}\n{aus}"
    assert "Kit-BL-369" not in aus, aus


def test_ralph_meldet_eine_stufe_ohne_eintrag(tmp_path, schale):
    """Ralph quittiert eine Stufe, die nichts in den Block geschrieben hat —
    der Hinweis steht da, die Stufe ist trotzdem quittiert. Vorher: kein
    Wort."""
    stub = _stub(tmp_path, schale, RALPH_BASH, RALPH_PWSH, "STUFE_1_COMPLETE")
    repo = _projekt(tmp_path, schale, "ralph", stub)
    r = _fahre(repo, schale, "ralph", tmp_path, stub, GESCHNITTEN)
    aus = r.stdout + r.stderr
    assert "Promise erhalten" in aus, f"{schale.name}: Exit {r.returncode}\n{aus}"
    assert "Kit-BL-369" in aus and "nichts in den [Unreleased]-Block" in aus, (
        f"{schale.name}: Ralph meldet die Stufe ohne Eintrag nicht.\n{aus}")


# --- Die Prompts und die Texte -------------------------------------------------

@pytest.mark.parametrize("pfade", [("bash/entry/frank.sh", "frank.sh"),
                                   ("pwsh/entry/frank.ps1", "frank.ps1")],
                         ids=["frank.sh", "frank.ps1"])
def test_franks_prompt_sagt_im_block(pfade):
    ueberspringe_ohne_bahn("bash" if pfade[1].endswith(".sh") else "pwsh")
    t = re.sub(r"\s+", " ", quelle(*pfade).read_text(encoding="utf-8"))
    assert "im Block '## [Unreleased]'" in t and "nie unter einer Versionsnummer" in t, (
        f"{pfade[0]}: Franks Schritt 3 sagt nicht, dass der Eintrag in den "
        f"[Unreleased]-Block gehoert (Kit-BL-369)")
    assert "lege sie DORT an (Kit-BL-369)" in t


@pytest.mark.parametrize("pfade", [("bash/entry/ralph.sh", "ralph.sh"),
                                   ("pwsh/entry/ralph.ps1", "ralph.ps1")],
                         ids=["ralph.sh", "ralph.ps1"])
def test_ralphs_prompt_verlangt_den_eintrag_je_stufe(pfade):
    ueberspringe_ohne_bahn("bash" if pfade[1].endswith(".sh") else "pwsh")
    t = re.sub(r"\s+", " ", quelle(*pfade).read_text(encoding="utf-8"))
    assert "Trage deine Stufe dort unter '### Added' ein" in t
    assert "nie unter einer Versionsnummer" in t and "Kit-BL-369" in t


@pytest.mark.parametrize("rolle", ["frank", "ralph"])
def test_die_briefings_sagen_nie_unter_einer_version(rolle):
    t = quelle(f"geteilt/prompts/rolle-{rolle}.md",
               f"team/prompts/rolle-{rolle}.md").read_text(encoding="utf-8")
    assert "nie unter einer Version" in re.sub(r"\s+", " ", t)


def test_der_schnitt_laesst_die_ueberschriften_stehen():
    """Der Schnitt ist die Stelle, an der es anfaengt: Steht im neuen Block
    keine Ueberschrift, finden die Rollen sie nur unter der Version."""
    for pfade in (("geteilt/prompts/rolle-architekt.md", "team/prompts/rolle-architekt.md"),
                  ("bootstrap/TEAM.md", "TEAM.md")):
        t = re.sub(r"\s+", " ", quelle(*pfade).read_text(encoding="utf-8"))
        assert "leeren Überschriften stehen" in t and "Kit-BL-369" in t, pfade[0]


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
