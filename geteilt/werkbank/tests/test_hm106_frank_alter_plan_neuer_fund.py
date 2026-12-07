from pathlib import Path

import pytest

import bausteine
import bau
import frank


BEUTEBUCH_ORIGINAL = """\
## Funds

### HM-106: Ein alter Plan wird ungeprueft weiterverwendet
- **Angreifer**: Architekt
- **Schweregrad**: klein
- **Status**: an Frank übergeben
- **Stand**: 2026-11-03
- **Reproducer-Test**: `tests/test_hm106_frank_alter_plan_neuer_fund.py`

Dateien: `src/zeigefinger.py`
Erwartung: Die Funktion gibt 42 zurueck.
"""

BEUTEBUCH_GEAENDERT = """\
## Funds

### HM-106: Ein alter Plan wird ungeprueft weiterverwendet
- **Angreifer**: Architekt
- **Schweregrad**: klein
- **Status**: an Frank übergeben
- **Stand**: 2026-11-03
- **Reproducer-Test**: `tests/test_hm106_frank_alter_plan_neuer_fund.py`

Dateien: `src/zeigefinger.py`
Erwartung: Die Funktion gibt 43 zurueck.
"""

CHANGELOG = """\
# Changelog

## [Unreleased]

### Fixes

## [0.1.0] - 2026-01-01
"""


def _git(wurzel, *args):
    import subprocess
    subprocess.run(["git", "-C", str(wurzel), *args], check=True, capture_output=True)


def _fund_block(text):
    """Den Fund-Block von HM-106 aus dem Beutebuch-Text extrahieren."""
    zeilen = text.replace("\r\n", "\n").split("\n")
    start = next(i for i, z in enumerate(zeilen) if z.startswith("### HM-106"))
    ende = next(
        (j for j in range(start + 1, len(zeilen)) if zeilen[j].startswith(("### ", "## "))),
        len(zeilen),
    )
    return "\n".join(zeilen[start + 1:ende]).strip()


def _setup(wurzel, beutebuch_text):
    """Repo aufbauen: src-Datei, Beutebuch, CHANGELOG, Plan (mit passendem Block), alles committet."""
    (wurzel / "src").mkdir(parents=True, exist_ok=True)
    (wurzel / "src" / "zeigefinger.py").write_text("def f():\n    return 0\n", encoding="utf-8")
    (wurzel / "plans").mkdir(parents=True, exist_ok=True)
    (wurzel / "plans" / "beutebuch.md").write_text(beutebuch_text, encoding="utf-8", newline="\n")
    (wurzel / "CHANGELOG.md").write_text(CHANGELOG, encoding="utf-8", newline="\n")

    block = _fund_block(beutebuch_text)
    f = {
        "hm": "HM-106",
        "titel": "Ein alter Plan wird ungeprueft weiterverwendet",
        "status": "an Frank übergeben",
        "block": block,
        "dateien": ["src/zeigefinger.py", "tests/test_hm106_frank_alter_plan_neuer_fund.py"],
        "reproducer": "tests/test_hm106_frank_alter_plan_neuer_fund.py",
    }
    plan = frank.plan_pfad("HM-106")
    (wurzel / plan).parent.mkdir(parents=True, exist_ok=True)
    (wurzel / plan).write_text(
        frank.plan_text(f, ["src/zeigefinger.py"], []),
        encoding="utf-8",
        newline="\n",
    )

    _git(wurzel, "add", "-A")
    _git(wurzel, "commit", "-q", "-m", "setup")


def test_geaenderter_block_endet_mit_exit_3(git_repo, monkeypatch):
    """HM-106: Ein vorhandener Plan, dessen Fund-Block sich geändert hat, wird nicht still weiterverwendet."""
    wurzel = git_repo
    _setup(wurzel, BEUTEBUCH_ORIGINAL)

    # Fund-Block im Beutebuch ändern und committen
    (wurzel / "plans" / "beutebuch.md").write_text(
        BEUTEBUCH_GEAENDERT, encoding="utf-8", newline="\n"
    )
    _git(wurzel, "add", "plans/beutebuch.md")
    _git(wurzel, "commit", "-q", "-m", "Fund geändert")

    # bau wird nicht ausgeführt; falls er doch erreicht wird, liefert er einen fremden Code
    monkeypatch.setattr(bau, "baue_stufe", lambda *a, **kw: 99)

    code, meldung = frank.behebe(wurzel, "HM-106")

    assert code == frank.EXIT_FALSCH
    assert not bausteine.unsauber(wurzel)
    assert frank.plan_pfad("HM-106") in meldung


def test_gleicher_block_geht_weiter(git_repo, monkeypatch):
    """HM-106: Ist der Fund-Block unverändert, geht frank weiter wie bisher (kein Exit 3)."""
    wurzel = git_repo
    _setup(wurzel, BEUTEBUCH_ORIGINAL)

    monkeypatch.setattr(bau, "baue_stufe", lambda *a, **kw: 99)

    code, meldung = frank.behebe(wurzel, "HM-106")

    assert code != frank.EXIT_FALSCH
