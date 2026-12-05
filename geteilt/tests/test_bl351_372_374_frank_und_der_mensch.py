#!/usr/bin/env python3
"""BL-372, BL-374 und Franks Teil von BL-351: Was Frank tut, wenn sein Fix den
Menschen braucht — und was in der Stand-Zeile steht.

BL-372 (`Feld I`, 2026-11-19), Entscheid des Owners 2026-12-04
    Zwei Funde brauchten etwas, das nur der Mensch liefern kann. (A) Frank
    setzte `an Mensch eskaliert`, ohne Commit, ohne Promise — frank.* rollte
    dreimal zurueck, dann ermittelte Axel fuer 9,61 USD. (B) Frank fixte, was
    ohne Lauf am Zielsystem ging, setzte `an Mensch eskaliert` und gab
    bewusst kein Promise — die Vollautomatik las den vierten Ausgang (43),
    und der Lauf stand still, waehrend ein Fund noch wartete.
    Entscheid: Der Status IST der Ausgang — kein neues Promise, kein
    Axel-Ausgang. frank.* endet mit 46: Commits bleiben, der Baum wird
    aufgeraeumt, kein Fehlversuch. Die Fix-Phase nimmt den naechsten Fund,
    der Abschlussbericht nennt jeden Fund, der auf den Menschen wartet.

BL-374 (`Feld I`)
    Franks Quittung ueberschrieb die Stand-Zeile mit der Formel „Status auf
    … gesetzt" — der bewusst offene Rest ging verloren. `beutebuch.py set
    … --stand "<Halbsatz>"` schreibt den Halbsatz; ein offener Rest wird ein
    neuer Fund `offen` (Empfehlung = Entscheid).

BL-351, Franks Teil
    (c) Stellt sein Fix einen Wert um, den der Plan festlegt, nennt der
    Commit-Text die Planstelle — Briefing und Prompt. (d) Ist der Test schon
    ohne Fix gruen, fixt er nicht: Die Praemisse geht an den Menschen, ueber
    denselben Ausgang wie BL-372.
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
import test_bl241_fixphase_hat_einen_eigenen_einstieg as v  # noqa: E402
from conftest import (entrypoint_pfad, kit_pfad, kopiere_team_namensraum,  # noqa: E402
                      quelle, ueberspringe_ohne_bahn, verlange_bash,
                      verlange_pwsh, werkzeug_wert)

BEUTEBUCH_PY = kit_pfad("tools", "beutebuch.py")
LF = b"\n"
HALBSATZ = "Entscheid des Stakeholders nötig: Grenze 16384 oder „24000“"

BEUTEBUCH = """# Beutebuch

## Funde

### HM-7 — Der Joblauf am Zielsystem
- **Angreifer**: Marv
- **Schweregrad**: mittel
- **Status**: an Frank übergeben
- **Reproschritte**: 1. `ton()` mit einer leeren Eingabe aufrufen
- **Erwartung**: 1
- **Realität**: 0
- **Betrifft**: `src/app.py`
- **Reproducer-Test**: `tests/test_hm7_ton.py`
"""


# --- BL-374: --stand ----------------------------------------------------------

def _bb(tmp_path, *args):
    buch = tmp_path / "beutebuch.md"
    if not buch.exists():
        buch.write_text(BEUTEBUCH, encoding="utf-8")
    r = subprocess.run([sys.executable, str(BEUTEBUCH_PY), "--pfad", str(buch),
                        *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r, buch.read_text(encoding="utf-8")


def _stand(text):
    return next(z for z in text.splitlines() if z.startswith("- **Stand**:"))


def test_der_halbsatz_steht_in_der_stand_zeile(tmp_path):
    """Der Fall aus der Triage: Teil 1 gebaut, Teil 2 als neuer Fund offen.
    Vorher: Das Argument fiel still weg, und die Zeile trug die Formel."""
    r, text = _bb(tmp_path, "set", "HM-7", "erledigt (Frank-Fix, abc1234)",
                  "--stand", "Teil 1 gebaut, Teil 2 offen als HM-8")
    assert r.returncode == 0, r.stderr
    assert "- **Status**: erledigt (Frank-Fix, abc1234)" in text
    assert _stand(text).endswith("— Teil 1 gebaut, Teil 2 offen als HM-8"), _stand(text)


def test_ohne_stand_bleibt_die_formel(tmp_path):
    r, text = _bb(tmp_path, "set", "HM-7", "an Axel übergeben")
    assert r.returncode == 0, r.stderr
    assert _stand(text).endswith("Status auf 'an Axel übergeben' gesetzt"), _stand(text)


def test_anfuehrungszeichen_und_umlaute_kommen_an(tmp_path):
    r, text = _bb(tmp_path, "set", "HM-7", "an Mensch eskaliert", "--stand", HALBSATZ)
    assert r.returncode == 0, r.stderr
    assert _stand(text).endswith("— " + HALBSATZ), _stand(text)


@pytest.mark.parametrize("wert", ["", "   "])
def test_ein_leerer_halbsatz_ist_ein_bedienfehler(tmp_path, wert):
    r, text = _bb(tmp_path, "set", "HM-7", "offen", "--stand", wert)
    assert r.returncode == 2 and "Kit-BL-374" in r.stderr, r.stderr
    assert "- **Status**: an Frank übergeben" in text, "trotz Fehler geschrieben"


def test_list_mit_stand_nennt_den_halbsatz(tmp_path):
    _bb(tmp_path, "set", "HM-7", "an Mensch eskaliert", "--stand", HALBSATZ)
    r, _ = _bb(tmp_path, "list", "--stand")
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip() == f"HM-7\tan Mensch eskaliert\t{HALBSATZ}", r.stdout
    r, _ = _bb(tmp_path, "list")
    assert r.stdout.strip() == "HM-7\tan Mensch eskaliert", (
        "list ohne Schalter muss zweispaltig bleiben — awk und split lesen sie")


def test_pwsh_reicht_den_halbsatz_unveraendert_weiter(tmp_path):
    """Auf der pwsh-Bahn geht der Aufruf durch Team-Werkzeug; Anfuehrungs-
    zeichen und Umlaute muessen am Kind ankommen, wie sie gemeint sind."""
    verlange_pwsh()
    ueberspringe_ohne_bahn("pwsh")
    buch = tmp_path / "beutebuch.md"
    buch.write_text(BEUTEBUCH, encoding="utf-8")
    lib = Path(kit_pfad("lib.psm1"))
    skript = tmp_path / "probe.ps1"
    skript.write_text(
        "$ErrorActionPreference = 'Stop'\n"
        f"Import-Module '{lib}' -Force -DisableNameChecking\n"
        f"$werkzeug = '{werkzeug_wert(str(BEUTEBUCH_PY))}'\n"
        "$halbsatz = $env:BL374_HALBSATZ\n"
        f"Team-Werkzeug $werkzeug @('--pfad', '{buch}', 'set', 'HM-7', "
        "'an Mensch eskaliert', '--stand', $halbsatz)\n"
        "exit $LASTEXITCODE\n", encoding="utf-8-sig")
    r = subprocess.run(["pwsh", "-NoProfile", "-NonInteractive", "-File",
                        str(skript)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=120,
                       env=dict(os.environ, BL374_HALBSATZ=HALBSATZ))
    assert r.returncode == 0, r.stdout + r.stderr
    assert _stand(buch.read_text(encoding="utf-8")).endswith("— " + HALBSATZ)


# --- BL-372: Franks Ausgang 46 ------------------------------------------------

FRANK_BASH = """#!/usr/bin/env bash
set -e
if [ "$BL372_FALL" = teilfix ]; then
  printf 'def ton():\\n    return 1\\n' > src/app.py
  git add src/app.py >&2
  git commit -q -m 'fix(uat): Teil 1, der Ton ist da (HM-7)' >&2
  printf 'liegen gelassen\\n' > src/rest.py
fi
"{python}" team/tools/beutebuch.py set HM-7 'an Mensch eskaliert' --stand "$BL372_HALBSATZ" >&2
cat <<'TEAMJSON'
{antwort}
TEAMJSON
"""

# Geht durch str.format wie FRANK_BASH: Die Klammern der pwsh-Bloecke stehen
# deshalb doppelt. Einfach geschrieben las format den Block als Platzhalter,
# und beide [pwsh]-Faelle scheiterten am KeyError, bevor frank.ps1 lief
# (Windows-Nachweis 2026-12-05, Stand 55ea8d2).
FRANK_PWSH = """param()
if ($env:BL372_FALL -eq 'teilfix') {{
    Set-Content -LiteralPath 'src/app.py' -Value "def ton():`n    return 1`n" -NoNewline
    & git add src/app.py 2>&1 | Out-Null
    & git commit -q -m 'fix(uat): Teil 1, der Ton ist da (HM-7)' 2>&1 | Out-Null
    Set-Content -LiteralPath 'src/rest.py' -Value "liegen gelassen`n" -NoNewline
}}
& '{python}' team/tools/beutebuch.py set HM-7 'an Mensch eskaliert' --stand $env:BL372_HALBSATZ 2>&1 | Out-Null
Write-Output @'
{antwort}
'@
exit 0
"""


def _antwort():
    """Regelkonform OHNE Promise — wie im Feld."""
    return json.dumps({"subtype": "success", "is_error": False,
                       "stop_reason": "end_turn", "num_turns": 9,
                       "result": "Der Fix braucht einen Entscheid des Stakeholders.",
                       "total_cost_usd": 0.0}, ensure_ascii=False)


def _git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True,
                          text=True, encoding="utf-8", errors="replace",
                          check=True).stdout.strip()


def _frank_projekt(tmp_path, schale):
    werte = {"python": conftest.PYTHON_BEFEHL, "antwort": _antwort()}
    if schale.name == "bash":
        stub = tmp_path / "claude-stub.sh"
        stub.write_text(FRANK_BASH.format(**werte), encoding="utf-8", newline="\n")
        stub.chmod(0o755)
        stub_wert = stub.as_posix()
    else:
        stub = tmp_path / "claude-stub.ps1"
        stub.write_text(FRANK_PWSH.format(**werte), encoding="utf-8-sig", newline="\n")
        stub_wert = str(stub)
    repo = tmp_path / "repo"
    for ordner in ("src", "tests", "plans"):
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
    })
    (repo / "src" / "app.py").write_bytes(b"def ton():" + LF + b"    return 0" + LF)
    (repo / "CHANGELOG.md").write_bytes(b"# Changelog" + LF + LF + b"## [Unreleased]" + LF)
    (repo / "plans" / "beutebuch.md").write_bytes(BEUTEBUCH.encode("utf-8"))
    (repo / ".gitignore").write_bytes(
        b".team-logs/" + LF + b".ralph-logs/" + LF + b".frank-attempts" + LF
        + b".team-loop.lock" + LF)
    for befehl in (["init", "-q"], ["config", "user.email", "t@l"],
                   ["config", "user.name", "T"],
                   ["config", "core.autocrlf", "false"], ["add", "-A"],
                   ["commit", "-qm", "fixture"]):
        subprocess.run(["git", *befehl], cwd=repo, check=True, capture_output=True)
    return repo, stub_wert


def _frank(tmp_path, schale, fall):
    repo, stub_wert = _frank_projekt(tmp_path, schale)
    start = _git(repo, "rev-parse", "HEAD")
    if schale.name == "bash":
        befehl = [conftest.BASH or "bash", str(repo / "frank.sh")]
    else:
        befehl = ["pwsh", "-NoProfile", "-NonInteractive", "-File", str(repo / "frank.ps1")]
    umgebung = dict(os.environ)
    for weg in ("ANTHROPIC_API_KEY", "TEAM_REDTEAM_FOCUS", "TEAM_SMOKE_TEST",
                "TEAM_SMOKE_TEST_SCHNELL", "TEAM_WEITERER_CODE"):
        umgebung.pop(weg, None)
    umgebung.update(AUTH_MODE="abo", TEAM_LOCK_HELD="1", TEAM_CLAUDE_BIN=stub_wert,
                    BL372_FALL=fall, BL372_HALBSATZ=HALBSATZ)
    r = subprocess.run(befehl, cwd=repo, env=umgebung, capture_output=True,
                       text=True, encoding="utf-8", errors="replace",
                       stdin=subprocess.DEVNULL, timeout=300)
    return repo, start, r


def test_der_teilfix_bleibt_und_der_lauf_geht_weiter(tmp_path, schale):
    """Feldfall (B): ein Teilfix committet, ein Rest uncommittet, der Status
    auf `an Mensch eskaliert`, kein Promise. Vorher: Exit 43 und ein
    stehender Lauf."""
    repo, start, r = _frank(tmp_path, schale, "teilfix")
    aus = r.stdout + r.stderr
    assert r.returncode == 46, (
        f"{schale.name}: Exit {r.returncode}, erwartet 46 (Kit-BL-372).\n{aus}")
    betreffe = _git(repo, "log", "--format=%s", f"{start}..HEAD").splitlines()
    assert any(b.startswith("fix(uat): Teil 1") for b in betreffe), (
        f"Der Teilfix wurde zurueckgerollt — bezahlte Arbeit (BL-214).\n{betreffe}")
    assert any("HM-7 an den Menschen eskaliert" in b for b in betreffe), (
        f"Der Status liegt nicht im Commit — der naechste Lauf rollte ihn "
        f"zurueck.\n{betreffe}")
    assert not (repo / "src" / "rest.py").exists(), (
        "Das Uncommittete dieses Laufs liegt noch im Baum — der naechste "
        "Fund begaenne auf einem schmutzigen Baum.")
    assert _git(repo, "status", "--porcelain") == "", _git(repo, "status", "--porcelain")
    buch = (repo / "plans" / "beutebuch.md").read_text(encoding="utf-8")
    assert "- **Status**: an Mensch eskaliert" in buch
    assert HALBSATZ in buch
    assert not (repo / ".frank-attempts").exists(), "zaehlt als Fehlversuch"
    assert "Exit 46" in aus and HALBSATZ in aus, aus


def test_ohne_commit_kein_rollback_und_kein_fehlversuch(tmp_path, schale):
    """Feldfall (A): nur der Status, kein Commit. Vorher: Rollback (der
    Status war wieder weg), Fehlversuch 1 von 3 — dreimal, dann Axel."""
    repo, start, r = _frank(tmp_path, schale, "nur-status")
    aus = r.stdout + r.stderr
    assert r.returncode == 46, f"{schale.name}: Exit {r.returncode}\n{aus}"
    buch = _git(repo, "show", "HEAD:plans/beutebuch.md")
    assert "- **Status**: an Mensch eskaliert" in buch, buch
    assert not (repo / ".frank-attempts").exists(), "zaehlt als Fehlversuch"
    assert "an Axel" not in buch


# --- BL-372: Die Fix-Phase nimmt den naechsten Fund ---------------------------

BUCH_ZWEI = BEUTEBUCH + """
### HM-8 — Der zweite Fund
- **Angreifer**: Harry
- **Schweregrad**: klein
- **Status**: an Frank übergeben
- **Reproschritte**: 1. `laut()` aufrufen
- **Erwartung**: 1
- **Realität**: 0
- **Betrifft**: `src/app.py`
- **Reproducer-Test**: `tests/test_hm8_laut.py`
"""

STUB_BASH = """#!/usr/bin/env bash
echo "STUB frank"
z=.team-logs/frank-zaehler
n=$(( $(cat "$z" 2>/dev/null || echo 0) + 1 )); echo "$n" > "$z"
case "$n" in
  1) "{python}" team/tools/beutebuch.py set HM-7 'an Mensch eskaliert' --stand "$BL372_HALBSATZ" >/dev/null
     exit 46 ;;
  2) "{python}" team/tools/beutebuch.py set HM-8 'erledigt (Frank-Fix, abc1234)' >/dev/null
     exit 0 ;;
esac
exit 3
"""

STUB_PWSH = """[Console]::Out.WriteLine('STUB frank')
$z = '.team-logs/frank-zaehler'
$n = 1 + $(if (Test-Path $z) {{ [int](Get-Content $z) }} else {{ 0 }})
Set-Content -LiteralPath $z -Value $n
if ($n -eq 1) {{
    & '{python}' team/tools/beutebuch.py set HM-7 'an Mensch eskaliert' --stand $env:BL372_HALBSATZ | Out-Null
    exit 46
}}
if ($n -eq 2) {{
    & '{python}' team/tools/beutebuch.py set HM-8 'erledigt (Frank-Fix, abc1234)' | Out-Null
    exit 0
}}
exit 3
"""


def _fixphase_pruefen(r, schale):
    aus = r.stdout + r.stderr
    assert r.returncode == 0, f"{schale}: Exit {r.returncode}\n{aus}"
    assert "an den Menschen eskaliert (Kit-BL-372) — weiter mit dem nächsten" in aus, (
        f"{schale}: Die Fix-Phase hat Exit 46 nicht als eigenen Ausgang "
        f"gelesen.\n{aus}")
    assert "Frank-Fehlversuch" not in aus, aus
    assert "Runde 2: Frank hat einen Fund gefixt." in aus, (
        f"{schale}: Der zweite Fund kam nicht dran.\n{aus}")
    assert "1 Fund(e) warten auf den Menschen (Kit-BL-372)" in aus, aus
    assert f"HM-7 — {HALBSATZ}" in aus, (
        f"{schale}: Der Bericht nennt nicht, was fehlt.\n{aus}")


def test_bash_die_fixphase_nimmt_den_naechsten_fund(tmp_path):
    verlange_bash()
    ueberspringe_ohne_bahn("bash")
    repo = v._bash_projekt(tmp_path)
    (repo / "plans" / "beutebuch.md").write_text(BUCH_ZWEI, encoding="utf-8")
    (repo / "frank.sh").write_text(STUB_BASH.format(python=conftest.PYTHON_BEFEHL),
                                   encoding="utf-8", newline="\n")
    (repo / "frank.sh").chmod(0o755)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "buch")
    r = v._bash(repo, "fixphase.sh", BL372_HALBSATZ=HALBSATZ)
    _fixphase_pruefen(r, "bash")


def test_pwsh_die_fixphase_nimmt_den_naechsten_fund(tmp_path):
    verlange_pwsh()
    ueberspringe_ohne_bahn("pwsh")
    repo = v._pwsh_projekt(tmp_path)
    (repo / "plans" / "beutebuch.md").write_text(BUCH_ZWEI, encoding="utf-8")
    (repo / "frank.ps1").write_text(STUB_PWSH.format(python=conftest.PYTHON_BEFEHL),
                                    encoding="utf-8-sig")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "buch")
    r = v._pwsh(repo, "fixphase.ps1", BL372_HALBSATZ=HALBSATZ)
    _fixphase_pruefen(r, "pwsh")


# --- Die Texte -----------------------------------------------------------------

FRANK = [("bash/entry/frank.sh", "frank.sh"), ("pwsh/entry/frank.ps1", "frank.ps1")]


def _flach(*pfade):
    return re.sub(r"\s+", " ", quelle(*pfade).read_text(encoding="utf-8"))


@pytest.mark.parametrize("pfade", FRANK, ids=["frank.sh", "frank.ps1"])
def test_franks_prompt_kennt_den_ausgang_und_die_praemisse(pfade):
    ueberspringe_ohne_bahn("bash" if pfade[1].endswith(".sh") else "pwsh")
    t = _flach(*pfade)
    assert "Ist er OHNE deinen Fix schon GRÜN, fixe NICHT" in t, (
        "BL-351 (d): Der schon gruene Test hat keine Folge im Prompt")
    assert "BRAUCHT DER FIX DEN MENSCHEN" in t and "Kit-BL-372" in t
    assert "'an Mensch eskaliert' --stand '<was fehlt>'" in t
    assert "nennt der Commit-Text die Planstelle (Kit-BL-351)" in t
    assert "--stand '<was gebaut ist; was offen bleibt>'" in t and "Kit-BL-374" in t


def test_franks_briefing_nennt_die_planstelle():
    """BL-351 (c), zeilenneutral auf der Zeile, die BL-335 freigegeben hat."""
    t = _flach("geteilt/prompts/rolle-frank.md", "team/prompts/rolle-frank.md")
    assert "nennt er die Planstelle (`Kit-BL-351`)" in t


def test_die_regeldatei_kennt_franks_ausgang():
    t = _flach("bootstrap/CLAUDE.md.vorlage").replace("*", "")
    assert "Frank eskaliert auch selbst an den Menschen (`Kit-BL-372`)" in t
    assert "Ein bewusst offener Rest wird ein neuer Fund `offen`" in t


def test_team_md_erklaert_exit_46():
    t = _flach("bootstrap/TEAM.md", "TEAM.md")
    assert "| `46` | **Fund an den Menschen eskaliert**" in t


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
