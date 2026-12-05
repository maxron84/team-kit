#!/usr/bin/env python3
"""BL-375: Ein Fix, der eine Logzeile aendert, zieht die Auswerteregel nicht
nach.

DER FELDBEFUND (`Feld I`)
    Das Projekt belegt Laufzeitverhalten ueber Logzeilen mit festem Praefix
    (TEAM_LAUFZEIT_BELEG, BL-325); eine Auswerteregel je Zeilentyp rechnet
    nach, ob der Lauf richtig gehandelt hat. In einer Fix-Phase aenderten drei
    Fixe, was im Log steht, und keiner zog die Regel nach — jeder Fix gruen,
    jedes Mal "Dreisatz verifiziert"; die Regel meldete danach falsche
    Gruende. Der Satz aus BL-325 stand im Prompt; befolgt wurde sein zweiter
    Teil, nicht der erste.

WAS GEBAUT IST (Entscheid des Owners 2026-12-04: zwei Werte mit leerem Default)
    * (2) Im Satz aus BL-325 beider Bibliotheken: Aendert dein Fix, was im Log
      steht oder wann, zieh die Auswerteregel im selben Commit nach — auch
      wenn der Fund sie nicht nennt. Ist der Pfad gesetzt, steht er dabei.
    * (1) TEAM_LAUFZEIT_AUSWERTUNG (Pfad der Regel) und TEAM_LAUFZEIT_PRAEFIX
      (Praefix der Logzeilen), leer per Default; `team/tools/auswerteregel.py`
      meldet einen Fix, der im Produktivcode eine Zeile mit dem Praefix
      hinzufuegt oder aendert und die Regel nicht beruehrt. Franks Quittung
      ruft es; ein Hinweis, kein Exit.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conftest  # noqa: E402
from conftest import (Variable, entrypoint_pfad, kit_pfad,  # noqa: E402
                      kopiere_team_namensraum, werkzeug_wert)

WERKZEUG = kit_pfad("tools", "auswerteregel.py")
LF = b"\n"
BELEG = "Joblog des Handlaufs unter logs/job.log"


def _git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True,
                          text=True, encoding="utf-8", errors="replace",
                          check=True).stdout.strip()


# --- Das Werkzeug -------------------------------------------------------------

def _repo(tmp_path):
    repo = tmp_path / "repo"
    (repo / "src").mkdir(parents=True)
    (repo / "tools").mkdir()
    for befehl in (["init", "-q"], ["config", "user.email", "t@l"],
                   ["config", "user.name", "T"], ["config", "core.autocrlf", "false"]):
        _git(repo, *befehl)
    (repo / "src" / "job.py").write_text(
        'def lauf():\n    print("[BELEG] start")\n    return 0\n', encoding="utf-8")
    (repo / "tools" / "auswerten.py").write_text("REGELN = ['start']\n", encoding="utf-8")
    (repo / "README.md").write_text("[BELEG] steht auch in der Doku\n", encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "start")
    return repo, _git(repo, "rev-parse", "HEAD")


def _pruefe(repo, start, *code):
    return subprocess.run(
        [sys.executable, str(WERKZEUG), "pruefen", "--seit", start,
         "--praefix", "[BELEG]", "--regel", "tools/auswerten.py",
         "--code", *(code or ("src/",))],
        cwd=repo, capture_output=True, text=True, encoding="utf-8", errors="replace")


def test_eine_neue_logzeile_ohne_die_regel_bekommt_den_hinweis(tmp_path):
    """Der Feldfall: Ein Fix schreibt eine zweite Zeile nach einem
    Fehlschlag, die Regel liegt unberuehrt. Vorher: kein Wort."""
    repo, start = _repo(tmp_path)
    (repo / "src" / "job.py").write_text(
        'def lauf():\n    print("[BELEG] start")\n    print("[BELEG] fehlschlag zweite=1")\n'
        '    return 0\n', encoding="utf-8")
    _git(repo, "commit", "-qam", "fix(uat): zweite Zeile (HM-3)")
    r = _pruefe(repo, start)
    assert r.returncode == 3, r.stdout + r.stderr
    assert "src/job.py:3: print(\"[BELEG] fehlschlag zweite=1\")" in r.stdout, r.stdout
    assert "tools/auswerten.py" in r.stdout and "Kit-BL-375" in r.stdout


def test_eine_geaenderte_logzeile_zaehlt_auch(tmp_path):
    """Ein neuer Wert in einer bestehenden Zeile — der erste Fall der Meldung."""
    repo, start = _repo(tmp_path)
    (repo / "src" / "job.py").write_text(
        'def lauf():\n    print("[BELEG] start grund=neu")\n    return 0\n', encoding="utf-8")
    _git(repo, "commit", "-qam", "fix(uat): neuer Wert (HM-4)")
    r = _pruefe(repo, start)
    assert r.returncode == 3 and "src/job.py:2:" in r.stdout, r.stdout


def test_mit_nachgezogener_regel_bleibt_es_still(tmp_path):
    repo, start = _repo(tmp_path)
    (repo / "src" / "job.py").write_text(
        'def lauf():\n    print("[BELEG] start grund=neu")\n    return 0\n', encoding="utf-8")
    (repo / "tools" / "auswerten.py").write_text("REGELN = ['start', 'grund']\n",
                                                 encoding="utf-8")
    _git(repo, "commit", "-qam", "fix(uat): neuer Wert samt Regel (HM-4)")
    r = _pruefe(repo, start)
    assert (r.returncode, r.stdout) == (0, ""), r.stdout + r.stderr


def test_ausserhalb_des_produktivcodes_zaehlt_es_nicht(tmp_path):
    """Die Doku darf das Praefix nennen; gemeint sind Zeilen im Programm."""
    repo, start = _repo(tmp_path)
    (repo / "README.md").write_text("[BELEG] steht auch in der Doku\n[BELEG] neu\n",
                                    encoding="utf-8")
    _git(repo, "commit", "-qam", "docs: x")
    r = _pruefe(repo, start)
    assert (r.returncode, r.stdout) == (0, ""), r.stdout + r.stderr


def test_ein_unbekannter_stand_ist_nicht_geprueft(tmp_path):
    repo, _ = _repo(tmp_path)
    r = _pruefe(repo, "0" * 40)
    assert r.returncode == 1 and "NICHT geprueft" in r.stderr, r.stderr


def test_ohne_code_ist_es_ein_bedienfehler(tmp_path):
    repo, start = _repo(tmp_path)
    r = subprocess.run([sys.executable, str(WERKZEUG), "pruefen", "--seit", start,
                        "--praefix", "[BELEG]", "--regel", "tools/auswerten.py"],
                       cwd=repo, capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    assert r.returncode == 2 and "--code" in r.stderr, r.stderr


# --- Der Satz im Prompt (2) -----------------------------------------------------

def _bausteine(tmp_path, schale, **env):
    lib = schale.lib_kopieren(tmp_path)
    env = {"TEAM_SMOKE_TEST": "./smoke.sh", **env}
    r = schale.lauf([Variable("SMOKE_ZEILE"), Variable("SMOKE_SUFFIX")],
                    cwd=tmp_path, lib=lib, env=env)
    assert r.returncode == 0, r.stderr
    return " ".join(r.stdout.split())


def test_der_satz_steht_bei_ralph_und_frank(tmp_path, schale):
    text = _bausteine(tmp_path, schale, TEAM_LAUFZEIT_BELEG=BELEG)
    assert text.count("zieh die Auswerteregel im selben Commit nach") == 2, (
        "SMOKE_ZEILE (Ralph) und SMOKE_SUFFIX (Frank) tragen den Satz aus "
        "Kit-BL-375 nicht:\n" + text)
    assert "Die Auswerteregel liegt in:" not in text, "ohne Pfad kein Pfad"


def test_mit_pfad_nennt_der_prompt_die_regel(tmp_path, schale):
    text = _bausteine(tmp_path, schale, TEAM_LAUFZEIT_BELEG=BELEG,
                      TEAM_LAUFZEIT_AUSWERTUNG="tools/auswerten.py")
    assert text.count("Die Auswerteregel liegt in: tools/auswerten.py.") == 2, text


def test_beide_vorlagen_tragen_die_werte_leer():
    for pfad, muster in (("bash/entry/team.config.sh", 'TEAM_LAUFZEIT_{}="${{TEAM_LAUFZEIT_{}:-}}"'),
                         ("pwsh/entry/team.config.ps1", "$TEAM_LAUFZEIT_{} = Team-Wert 'TEAM_LAUFZEIT_{}' ''")):
        datei = Path(__file__).resolve().parents[2] / pfad
        if not datei.is_file():
            pytest.skip("die Vorlagen liegen nur im Kit")
        text = datei.read_text(encoding="utf-8")
        for name in ("AUSWERTUNG", "PRAEFIX"):
            assert muster.format(name, name) in text, (pfad, name)


# --- Franks Quittung (1) ----------------------------------------------------------

BEUTEBUCH = """# Beutebuch

## Funde

### HM-7 — Der Job meldet den Fehlschlag nur einmal
- **Angreifer**: Marv
- **Schweregrad**: mittel
- **Status**: an Frank übergeben
- **Reproschritte**: 1. `lauf()` mit einem Fehlschlag
- **Erwartung**: eine zweite Zeile
- **Realität**: keine
- **Betrifft**: `src/app.py`
- **Reproducer-Test**: `tests/test_hm7_zweite_zeile.py`
"""

FRANK_BASH = """#!/usr/bin/env bash
set -e
printf 'def lauf():\\n    print("[BELEG] fehlschlag zweite=1")\\n    return 1\\n' > src/app.py
printf 'from src.app import lauf\\n\\n\\ndef test_lauf():\\n    assert lauf() == 1\\n' > tests/test_hm7_zweite_zeile.py
git add src/app.py tests/test_hm7_zweite_zeile.py >&2
if [ "$BL375_REGEL" = mit ]; then
  printf "REGELN = ['start', 'zweite']\\n" > tools/auswerten.py
  git add tools/auswerten.py >&2
fi
git commit -q -m 'fix(uat): zweite Zeile (HM-7)' >&2
"{python}" team/tools/beutebuch.py set HM-7 'erledigt (Frank-Fix, abc1234)' >&2
git add plans/beutebuch.md >&2
git commit -q -m 'docs: Status (HM-7)' >&2
cat <<'TEAMJSON'
{antwort}
TEAMJSON
"""

FRANK_PWSH = """param()
Set-Content -LiteralPath 'src/app.py' -Value "def lauf():`n    print(`"[BELEG] fehlschlag zweite=1`")`n    return 1`n" -NoNewline
Set-Content -LiteralPath 'tests/test_hm7_zweite_zeile.py' -Value "from src.app import lauf`n`n`ndef test_lauf():`n    assert lauf() == 1`n" -NoNewline
& git add src/app.py tests/test_hm7_zweite_zeile.py 2>&1 | Out-Null
if ($env:BL375_REGEL -eq 'mit') {{
    Set-Content -LiteralPath 'tools/auswerten.py' -Value "REGELN = ['start', 'zweite']`n" -NoNewline
    & git add tools/auswerten.py 2>&1 | Out-Null
}}
& git commit -q -m 'fix(uat): zweite Zeile (HM-7)' 2>&1 | Out-Null
& '{python}' team/tools/beutebuch.py set HM-7 'erledigt (Frank-Fix, abc1234)' 2>&1 | Out-Null
& git add plans/beutebuch.md 2>&1 | Out-Null
& git commit -q -m 'docs: Status (HM-7)' 2>&1 | Out-Null
Write-Output @'
{antwort}
'@
exit 0
"""


def _frank(tmp_path, schale, regel, **werte):
    antwort = json.dumps({"subtype": "success", "is_error": False,
                          "stop_reason": "end_turn", "num_turns": 3,
                          "result": "Fertig. <promise>FRANK_FIX_COMPLETE</promise>",
                          "total_cost_usd": 0.0})
    vorlage = FRANK_BASH if schale.name == "bash" else FRANK_PWSH
    text = vorlage.format(python=conftest.PYTHON_BEFEHL, antwort=antwort)
    if schale.name == "bash":
        stub = tmp_path / "claude-stub.sh"
        stub.write_text(text, encoding="utf-8", newline="\n")
        stub.chmod(0o755)
        stub_wert = stub.as_posix()
    else:
        stub = tmp_path / "claude-stub.ps1"
        stub.write_text(text, encoding="utf-8-sig", newline="\n")
        stub_wert = str(stub)
    repo = tmp_path / "repo"
    for ordner in ("src", "tests", "plans", "tools"):
        (repo / ordner).mkdir(parents=True, exist_ok=True)
    wrapper = entrypoint_pfad(f"frank{schale.endung}")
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
        **werte,
    })
    (repo / "src" / "app.py").write_bytes(b"def lauf():" + LF + b"    return 0" + LF)
    (repo / "tools" / "auswerten.py").write_bytes(b"REGELN = ['start']" + LF)
    (repo / "CHANGELOG.md").write_bytes(b"# Changelog" + LF + LF + b"## [Unreleased]" + LF)
    (repo / "plans" / "beutebuch.md").write_bytes(BEUTEBUCH.encode("utf-8"))
    (repo / ".gitignore").write_bytes(b".team-logs/" + LF + b".frank-attempts" + LF
                                      + b".team-loop.lock" + LF)
    for befehl in (["init", "-q"], ["config", "user.email", "t@l"],
                   ["config", "user.name", "T"], ["config", "core.autocrlf", "false"],
                   ["add", "-A"], ["commit", "-qm", "fixture"]):
        subprocess.run(["git", *befehl], cwd=repo, check=True, capture_output=True)
    if schale.name == "bash":
        befehl = [conftest.BASH or "bash", str(repo / "frank.sh")]
    else:
        befehl = ["pwsh", "-NoProfile", "-NonInteractive", "-File", str(repo / "frank.ps1")]
    umgebung = dict(os.environ)
    for weg in ("ANTHROPIC_API_KEY", "TEAM_REDTEAM_FOCUS", "TEAM_SMOKE_TEST",
                "TEAM_SMOKE_TEST_SCHNELL", "TEAM_WEITERER_CODE",
                "TEAM_LAUFZEIT_AUSWERTUNG", "TEAM_LAUFZEIT_PRAEFIX"):
        umgebung.pop(weg, None)
    umgebung.update(AUTH_MODE="abo", TEAM_LOCK_HELD="1", TEAM_CLAUDE_BIN=stub_wert,
                    BL375_REGEL=regel)
    return subprocess.run(befehl, cwd=repo, env=umgebung, capture_output=True,
                          text=True, encoding="utf-8", errors="replace",
                          stdin=subprocess.DEVNULL, timeout=300)


KOPF = "Hinweis (sperrt nicht) — Auswerteregel (Kit-BL-375):"
WERTE = {"TEAM_LAUFZEIT_BELEG": BELEG, "TEAM_LAUFZEIT_AUSWERTUNG": "tools/auswerten.py",
         "TEAM_LAUFZEIT_PRAEFIX": "[BELEG]"}


def test_franks_quittung_nennt_die_liegengebliebene_regel(tmp_path, schale):
    """Der Feldfall ueber frank.*: Fix und Dreisatz stehen, die neue Logzeile
    ist da, die Regel unberuehrt. Exit bleibt 0 — ein Hinweis, kein Urteil.
    Vorher: "Dreisatz verifiziert" ohne ein Wort."""
    r = _frank(tmp_path, schale, "ohne", **WERTE)
    aus = r.stdout + r.stderr
    assert r.returncode == 0, f"{schale.name}: Exit {r.returncode}\n{aus}"
    assert "Dreisatz verifiziert" in r.stdout, aus
    assert KOPF in aus and "src/app.py:2:" in aus, aus


def test_mit_nachgezogener_regel_schweigt_die_quittung(tmp_path, schale):
    r = _frank(tmp_path, schale, "mit", **WERTE)
    aus = r.stdout + r.stderr
    assert r.returncode == 0, f"{schale.name}: Exit {r.returncode}\n{aus}"
    assert KOPF not in aus, aus


def test_ohne_die_werte_keine_pruefung(tmp_path, schale):
    """Leer per Default (Entscheid): ohne Pfad und Praefix kein Hinweis."""
    r = _frank(tmp_path, schale, "ohne", TEAM_LAUFZEIT_BELEG=BELEG)
    aus = r.stdout + r.stderr
    assert r.returncode == 0, f"{schale.name}: Exit {r.returncode}\n{aus}"
    assert KOPF not in aus, aus


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
