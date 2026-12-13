"""BL-442 und BL-443 (Skizze H, Welle S24): „proper guidance“ — was das Kit beweisen kann, beweist es selbst.

WAS DER OWNER SAGTE (2026-12-13)
    „Wie soll ich denn jemals auf solche Aufträge kommen von selbst? Wir müssen über eine "proper guidance" sprechen,
    damit der consultant solche Fehler selbst erkennt und garnicht erst aufkommen lässt. Das ist viel zu technisch und
    außerhalb meines scopes als Anwender des teamkit local.“ und „Du als Frontier LLM kannst das leicht sehen, ich als
    Mensch nicht.“ Dazu, zum Cache im Arbeitsbaum: „1. sind sie so korrekt formatiert 2. gehören sie dort rein?“

DER FALL
    Ein Fix zu HM-2 behob auch den Fehler von HM-3; Franks Test zu HM-3 ist danach ohne Änderung grün (K29). Hier ist
    der Fall ein Projekt unter tmp_path: wert liefert 2, Franks Auftrag hält den roten Test, ein Commit an anderem
    Code, dann der Fix zu HM-2. doppel.beweis findet den Fix ohne Modell; Axel legt das Doppel ohne Modell ab, stand
    nennt es mit dem Befehl, plan hält einen Auftrag an, der nur Behobenes trägt, und stand geht nach dem Abschluss
    zur nächsten Kaskade. Ein Auftrag, der Funde mit endgültigem Status nur als Lage nennt, geht durch: So sah der
    neu geschnittene Auftrag im Feld aus, und ein erster Entwurf hätte ihn angehalten. BL-443: --lokal nimmt
    __pycache__/ aus Git, auch beim Update.
"""
import subprocess
import sys
from pathlib import Path

import pytest

import axel
import doppel
import frank
import lmsteuerung
import stand
import sweep
import werkbank

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
TEST = "from probe import wert\n\n\ndef test_wert_ist_eins():\n    assert wert() == 1\n"
GRUEN = "def test_immer():\n    assert True\n"
REPRO = "tests/test_hm3_probe.py"
QUELLE = "plans/frank/hm-3/stufe-1/tests/test_hm3_probe.py"
PLAN = "plans/team-kaskade-1-probe.md"
AUFTRAG_2 = "plans/team-kaskade-2-neu/auftrag.md"


def _buch(status):
    return ("# Beutebuch\n\n## Funde\n\n"
            "### HM-2 — `probe`: wert liefert 2\n- **Status**: erledigt (Frank-Fix, abc1234)\n"
            "- **Erwartung**: wert liefert 1.\n- **Ort des Fixes**: `src/probe.py` (`wert`)\n"
            "- **Reproducer-Test**: `tests/test_hm2_probe.py`\n\n"
            f"### HM-3 — `probe`: wert ist nicht eins\n- **Status**: {status}\n"
            "- **Reproschritte**: `wert()` aufrufen.\n- **Erwartung**: wert liefert 1.\n"
            f"- **Ort des Fixes**: `src/probe.py` (`wert`)\n- **Reproducer-Test**: `{REPRO}`\n")


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _schreibe(repo, name, text):
    pfad = Path(repo) / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(text, encoding="utf-8", newline="\n")


def _commit(repo, nachricht):
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", nachricht)
    return _git(repo, "rev-parse", "--short", "HEAD").strip()


def _projekt(repo, status="an Mensch eskaliert", behoben=True, trailer=True, test=TEST, wieder_rot=False):
    _schreibe(repo, "pyproject.toml", PYPROJECT)
    _schreibe(repo, "src/probe.py", "def wert():\n    return 2\n")
    _schreibe(repo, "plans/beutebuch.md", _buch(status))
    _commit(repo, "start")
    f = frank.fund(_buch(status), "HM-3")
    _schreibe(repo, QUELLE, test)
    _schreibe(repo, frank.plan_pfad("HM-3"), frank.plan_text(f, ["src/probe.py"], []))
    ids = {"auftrag": _commit(repo, "docs(frank): HM-3 Auftrag und Reproducer-Test für Frank lokal")}
    _schreibe(repo, "src/anders.py", "x = 1\n")
    _commit(repo, "feat: anderer Code")
    if behoben:
        _schreibe(repo, "src/probe.py", "def wert():\n    return 1\n")
        ids["fix"] = _commit(repo, "fix(probe): wert liefert 1 (HM-2)"
                             + ("\n\nWerkbank-Plan: plans/frank/hm-2.md, Stufe 1\n" if trailer else ""))
    if wieder_rot:
        _schreibe(repo, "src/probe.py", "def wert():\n    return 3\n")
        _commit(repo, "feat: wert liefert 3")
    return ids


def test_der_beweis_nennt_den_fix_und_seinen_fund(git_repo):
    ids = _projekt(git_repo)
    assert doppel.beweis(git_repo, "HM-3") == {"auftrag": ids["auftrag"], "fix": ids["fix"], "von": "HM-2",
                                               "betreff": "fix(probe): wert liefert 1 (HM-2)"}
    assert _git(git_repo, "status", "--porcelain", "--untracked-files=all") == "", "Das Projekt bleibt unberührt."


def test_ohne_trailer_nennt_der_betreff_den_fund(git_repo):
    _projekt(git_repo, trailer=False)
    assert doppel.beweis(git_repo, "HM-3")["von"] == "HM-2"


@pytest.mark.parametrize("fall", ["ohne Fix", "schon beim Auftrag grün", "an HEAD wieder rot"])
def test_ohne_beweis_kein_doppel(git_repo, fall):
    if fall == "ohne Fix":
        _projekt(git_repo, behoben=False)
    elif fall == "schon beim Auftrag grün":
        _projekt(git_repo, test=GRUEN)
    else:
        _projekt(git_repo, wieder_rot=True)
    assert doppel.beweis(git_repo, "HM-3") is None


def test_axel_legt_ein_bewiesenes_doppel_ohne_modell_ab(git_repo, monkeypatch):
    """Der Weg im Loop: Franks Test ist ohne Änderung grün (K29), Axel braucht weder Modell noch Menschen."""
    _projekt(git_repo, status=frank.AN_AXEL)

    def kein_modell(*_a, **_k):
        raise AssertionError("Axel fragte das Modell")

    monkeypatch.setattr(sweep, "suche", kein_modell)
    monkeypatch.setattr(lmsteuerung, "Sitzung", kein_modell)
    code, meldung = axel.ermittle(git_repo, "HM-3")
    assert code == 0, meldung
    assert "bewiesen ohne Modell" in meldung, meldung
    status = frank.fund((git_repo / "plans/beutebuch.md").read_text(encoding="utf-8"), "HM-3")["status"]
    assert status == "überholt (Doppel von HM-2, AX-1)"
    assert "Ursache: Doppel (HM-2)." in (git_repo / "plans/ermittlungsakten/AX-1.md").read_text(encoding="utf-8")


def test_der_befehl_doppel_zeigt_und_setzt(git_repo, monkeypatch, capsys):
    ids = _projekt(git_repo)
    monkeypatch.chdir(git_repo)
    assert werkbank.main(["doppel", "HM-3"]) == 0
    assert f"HM-3: behoben: Franks Test ist rot beim Auftrag ({ids['auftrag']}) und grün seit {ids['fix']}, dem Fix " \
           "zu HM-2" in capsys.readouterr().out
    assert werkbank.main(["doppel", "hm-3", "--setzen"]) == 0
    status = frank.fund((git_repo / "plans/beutebuch.md").read_text(encoding="utf-8"), "HM-3")["status"]
    assert status == f"überholt (Doppel von HM-2, Fix {ids['fix']})"
    assert _git(git_repo, "log", "-1", "--format=%s") == (f"docs(beute): HM-3 überholt, Doppel von HM-2, Fix "
                                                          f"{ids['fix']}\n")
    assert _git(git_repo, "status", "--porcelain") == ""


def test_der_befehl_doppel_ohne_beweis_und_falsch_gerufen(git_repo, monkeypatch, capsys):
    _projekt(git_repo, behoben=False)
    monkeypatch.chdir(git_repo)
    assert werkbank.main(["doppel", "HM-3", "--setzen"]) == 1
    assert "kein Beweis eines Doppels" in capsys.readouterr().err
    assert werkbank.main(["doppel", "X-3"]) == 2


def _kaskaden(repo, auftrag_2):
    """Kaskade 1 mit Doc (abgeschlossen), .ralph-plan zeigt noch auf sie; der Auftrag der Kaskade 2 liegt."""
    _schreibe(repo, PLAN, "# Kaskade 1 — Probe\n\n## Stufe 1 — Probe\n")
    _schreibe(repo, "plans/team-kaskade-1-probe/auftrag.md", "**Plan:** Kaskade 1 — Probe\n")
    _schreibe(repo, "plans/kaskade-1-abschluss.md", "# Kaskade 1 — Abschluss-Protokoll\n")
    _schreibe(repo, ".ralph-plan", PLAN + "\n")
    _schreibe(repo, AUFTRAG_2, auftrag_2)
    _commit(repo, "docs: Kaskade 1 abgeschlossen, Auftrag der Kaskade 2")


def test_stand_geht_zur_naechsten_kaskade_und_nennt_den_beweis(git_repo, monkeypatch, capsys):
    ids = _projekt(git_repo)
    _kaskaden(git_repo, "**Plan:** Kaskade 2 — Neu\n**Auftrag:** Ein leerer Wert endet mit Exit 1.\n")
    monkeypatch.setattr(stand, "letzter_eintrag", lambda: None)
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert ("Kaskade 2: Plan plans/team-kaskade-2-neu.md (die nächste Kaskade; Kaskade 1 ist abgeschlossen, "
            ".ralph-plan zeigt noch auf sie)") in aus, aus
    assert (f"Offen im Beutebuch: HM-3 (an Mensch eskaliert) — behoben: Franks Test ist rot beim Auftrag "
            f"({ids['auftrag']}) und grün seit {ids['fix']}, dem Fix zu HM-2. Vorschlag: werkbank.py doppel HM-3 "
            "--setzen (setzt ihn auf überholt)") in aus, aus
    assert "Der Auftrag gilt Funden" not in aus, aus


def test_ein_auftrag_nur_fuer_behobenes_haelt_stand_und_plan_an(git_repo, monkeypatch, capsys):
    _projekt(git_repo)
    _kaskaden(git_repo, "**Plan:** Kaskade 2 — Neu\n**Auftrag:** HM-3 beheben: wert liefert 1.\n")
    monkeypatch.setattr(stand, "letzter_eintrag", lambda: None)
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert "Der Auftrag gilt Funden, die schon behoben sind, und keinem offenen: HM-3 behoben: " in aus, aus
    assert "Nächster Schritt laut Briefing: Schritt 1: die behobenen Funde auf überholt setzen" in aus, aus

    def kein_plan(*_a, **_k):
        raise AssertionError("plan fragte das Modell")

    monkeypatch.setattr(werkbank.planer, "lauf", kein_plan)
    monkeypatch.chdir(git_repo)
    assert werkbank.main(["plan", AUFTRAG_2]) == 7
    assert "plan: Der Auftrag gilt Funden, die schon behoben sind" in capsys.readouterr().err


def test_ein_auftrag_mit_offenem_fund_geht_durch(git_repo):
    _projekt(git_repo, behoben=False)
    _kaskaden(git_repo, "**Plan:** Kaskade 2 — Neu\n**Auftrag:** HM-3 beheben: wert liefert 1.\n")
    assert doppel.auftrag_funde(git_repo, AUFTRAG_2) == [("HM-3", "offen", "an Mensch eskaliert")]
    assert doppel.auftrag_meldung(git_repo, AUFTRAG_2) == ""


def test_ein_auftrag_der_funde_nur_als_lage_nennt_geht_durch(git_repo, monkeypatch, capsys):
    """Wie im Feld nach dem neuen Schnitt: Der Auftrag nennt die Funde als überholt in seiner Lage. plan fragt das
    Modell, und stand meldet nichts."""
    _projekt(git_repo, status="überholt (Doppel von HM-2, AX-1)")
    _kaskaden(git_repo, "**Plan:** Kaskade 2 — Neu\n**Auftrag:** Ein leerer Wert endet mit Exit 1.\n\n## Lage\n\n"
                        "- HM-3 ist ein Doppel von HM-2 und überholt.\n")
    assert doppel.auftrag_funde(git_repo, AUFTRAG_2) == [("HM-3", "erledigt", "überholt (Doppel von HM-2, AX-1)"),
                                                         ("HM-2", "erledigt", "erledigt (Frank-Fix, abc1234)")]
    assert doppel.auftrag_meldung(git_repo, AUFTRAG_2) == ""
    monkeypatch.setattr(stand, "letzter_eintrag", lambda: None)
    assert stand.stand(git_repo) == 0
    assert "Der Auftrag gilt Funden" not in capsys.readouterr().out
    gerufen = []
    monkeypatch.setattr(werkbank.planer, "lauf",
                        lambda _wurzel, auftrag: gerufen.append(auftrag) or (0, "Plan geschrieben"))
    monkeypatch.chdir(git_repo)
    assert werkbank.main(["plan", AUFTRAG_2]) == 0
    assert gerufen == [AUFTRAG_2]


# --- BL-443: --lokal nimmt den Cache von Python aus Git -----------------------------------------------------------

def test_der_installer_traegt_pycache_in_die_gitignore_ein():
    """Beide Bahnen haben die Zeile in ihrem Schritt für die Werkbank, den auch das Update fährt."""
    wurzel = Path(__file__).resolve().parents[3]
    bash, pwsh = wurzel / "bash" / "install.sh", wurzel / "pwsh" / "install.ps1"
    if not bash.is_file():
        pytest.skip("Die Installer liegen hier nicht (Installation des Projekts)")
    text = bash.read_text(encoding="utf-8")
    funktion = text[text.index("werkbank_gitignore() {"):text.index("\n}\n", text.index("werkbank_gitignore() {"))]
    assert 'grep -Fxq -- "__pycache__/"' in funktion and "\\n__pycache__/\\n" in funktion
    text = pwsh.read_text(encoding="utf-8-sig")
    funktion = text[text.index("function Werkbank-Gitignore {"):text.index("\nfunction ", text.index(
        "function Werkbank-Gitignore {") + 10)]
    assert "'^__pycache__/$'" in funktion and "`n__pycache__/`n" in funktion


def test_der_installer_fuegt_die_zeile_ein_mal_ein(tmp_path):
    """Die Bash-Bahn wirklich gefahren: werkbank_gitignore zweimal, die Zeile steht genau einmal."""
    wurzel = Path(__file__).resolve().parents[3]
    bash = wurzel / "bash" / "install.sh"
    if not bash.is_file() or sys.platform == "win32":
        pytest.skip("Bash-Bahn des Installers nicht da")
    text = bash.read_text(encoding="utf-8")
    anfang = text.index("werkbank_gitignore() {")
    funktion = text[anfang:text.index("\n}\n", anfang) + 3]
    ziel = tmp_path / "projekt"
    ziel.mkdir()
    subprocess.run(["git", "-C", str(ziel), "init", "-q"], check=True)
    skript = f'gruen() {{ :; }}\ngelb() {{ :; }}\nZIEL="{ziel}"\n{funktion}\nwerkbank_gitignore\nwerkbank_gitignore\n'
    subprocess.run(["bash", "-c", skript], check=True)
    zeilen = (ziel / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert zeilen.count("__pycache__/") == 1 and zeilen.count("/notizen/") == 1, zeilen
