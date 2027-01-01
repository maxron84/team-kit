"""Skizze H, Welle S5a: die Werkbank im Kit nimmt die Ordner aus der Konfiguration und liest keinen Weg.

In `Feld H` standen src/, tests/ und plans/ fest im Code, und werkbank.toml trug die Wege je Rolle. Im Kit
gilt beides nicht mehr (Entscheid des Owners vor S5: „werkbank.toml ohne [wege] (Recommended)“; die
Bedingung aus der Uebergabe: „die Pfade aus der Konfiguration des Kits“). Diese Faelle halten fest, dass ein
Projekt mit anderen Ordnern genauso baut wie eines mit der Vorgabe, und dass eine alte Tabelle [wege] laut
wird statt still zu gelten.
"""
import re
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

import abnahmetest
import bau
import bauauftrag
import bausteine
import kitpfade
import wege

WERKBANK = Path(__file__).resolve().parent.parent


def _plan(wurzel, text, name):
    pfad = wurzel / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(text, encoding="utf-8", newline="\n")
    return name


def _stufe(zaun):
    return f"# Plan\n\n## Stufe 1 — Rechner\n\nBaue den Rechner.\n\n{zaun}\n"


# --- die Ordner ----------------------------------------------------------------------------------

def test_ohne_wert_gilt_die_vorgabe_des_kits():
    assert (kitpfade.produktivcode(), kitpfade.testordner(), kitpfade.planordner()) == ("src", "tests", "plans")
    assert kitpfade.weiterer_code() == []


def test_die_werte_kommen_wie_in_team_config(monkeypatch):
    """team.config.sh haengt einen Schraegstrich an (TEAM_TEST_ORDNER="${TEAM_TEST_ORDNER%/}/")."""
    monkeypatch.setenv("TEAM_TEST_ORDNER", "pruefungen/")
    monkeypatch.setenv("TEAM_PLAN_ORDNER", "./doku/plaene/")
    monkeypatch.setenv("TEAM_PRODUKTIVCODE", "lib\\")
    monkeypatch.setenv("TEAM_WEITERER_CODE", "main.py  werkzeuge/ ")
    assert (kitpfade.testordner(), kitpfade.planordner(), kitpfade.produktivcode()) == (
        "pruefungen", "doku/plaene", "lib")
    assert kitpfade.weiterer_code() == ["main.py", "werkzeuge"]
    assert kitpfade.unter("doku/plaene/p.md", "doku/plaene") and kitpfade.unter("Doku/Plaene/x", "doku/plaene")
    assert not kitpfade.unter("doku/plaene", "doku/plaene") and not kitpfade.unter("doku/plan.md", "doku/plaene")


def test_der_bauauftrag_kennt_den_plan_ordner_des_projekts(tmp_path, monkeypatch):
    monkeypatch.setenv("TEAM_PLAN_ORDNER", "plaene")
    zaun = "```bauauftrag\naendern: plaene/notiz.md\nabnahme: tests/test_x.py\n```\n"
    plan = _plan(tmp_path, _stufe(zaun), "plaene/p.md")
    with pytest.raises(bauauftrag.AuftragFalsch, match=r"Pläne und Abnahmequellen unter plaene/"):
        bauauftrag.lies(tmp_path, plan, 1)
    # plans/ ist hier ein gewoehnlicher Ordner des Projekts.
    zaun = "```bauauftrag\naendern: plans/notiz.md\nabnahme: tests/test_x.py\n```\n"
    plan = _plan(tmp_path, _stufe(zaun), "plaene/q.md")
    a = bauauftrag.lies(tmp_path, plan, 1)
    assert a.aendern == ["plans/notiz.md"]
    assert [(x.ziel, x.quelle) for x in a.abnahme] == [("tests/test_x.py", "plaene/q/stufe-1/tests/test_x.py")]


def test_die_abnahme_zielt_auf_den_test_ordner_des_projekts(tmp_path, monkeypatch):
    monkeypatch.setenv("TEAM_TEST_ORDNER", "pruefungen/")
    gut = "```bauauftrag\naendern: src/a.py\nabnahme: pruefungen/test_a.py\n```\n"
    plan = _plan(tmp_path, _stufe(gut), "plans/p.md")
    assert [x.ziel for x in bauauftrag.lies(tmp_path, plan, 1).abnahme] == ["pruefungen/test_a.py"]
    falsch = "```bauauftrag\naendern: src/a.py\nabnahme: tests/test_a.py\n```\n"
    plan = _plan(tmp_path, _stufe(falsch), "plans/q.md")
    with pytest.raises(bauauftrag.AuftragFalsch, match=r"Ziel muss unter pruefungen/ liegen"):
        bauauftrag.lies(tmp_path, plan, 1)


def test_die_tests_einer_aenderung_liegen_im_test_ordner(tmp_path, monkeypatch):
    monkeypatch.setenv("TEAM_TEST_ORDNER", "pruefungen")
    (tmp_path / "pruefungen").mkdir()
    (tmp_path / "pruefungen" / "test_rechner.py").write_text("def test_a():\n    pass\n", encoding="utf-8")
    (tmp_path / "pruefungen" / "test_anderes.py").write_text("import rechner\n", encoding="utf-8")
    assert bau._tests_der_aenderung(tmp_path, ["src/rechner.py"]) == [
        "pruefungen/test_rechner.py", "pruefungen/test_anderes.py"]


def test_der_smoke_test_faehrt_den_test_ordner(tmp_path, monkeypatch):
    monkeypatch.setenv("TEAM_TEST_ORDNER", "pruefungen")
    gesehen = []
    monkeypatch.setattr(bausteine, "pruefe", lambda wurzel, befehl, *a, **k: gesehen.append(befehl) or (0, "", 0.0))
    bausteine.smoke_test(tmp_path)
    assert gesehen[0][-1] == "pruefungen", gesehen


def test_an_sich_selbst_kennt_den_test_ordner(monkeypatch):
    monkeypatch.setenv("TEAM_TEST_ORDNER", "pruefungen")
    text = "pruefungen/hilfe.py:3: in lade\n"
    assert bausteine.an_sich_selbst(text, "KeyError: 'x'", ["pruefungen/test_a.py"]) is True
    monkeypatch.delenv("TEAM_TEST_ORDNER")
    assert bausteine.an_sich_selbst(text, "KeyError: 'x'", ["pruefungen/test_a.py"]) is False


def test_die_importpruefung_kennt_den_weiteren_code(tmp_path, monkeypatch):
    """In `Feld H` war messstand/ fest als Produktivcode eingetragen (HM-85); im Kit ist es TEAM_WEITERER_CODE."""
    (tmp_path / "messstand").mkdir()
    # Ein eigener Name: Seit Welle S5d liegt messstand/messen.py der Werkbank im Suchpfad mancher Testmodule.
    (tmp_path / "messstand" / "messen_s5a.py").write_text("X = 1\n", encoding="utf-8")
    text = "import messen_s5a\n\ndef test_a():\n    assert messen_s5a.X\n"
    assert abnahmetest.importfehler(text, tmp_path, ()), "Ohne Eintrag ist messstand/ kein Produktivcode."
    monkeypatch.setenv("TEAM_WEITERER_CODE", "main.py messstand/")
    assert abnahmetest.importfehler(text, tmp_path, ()) == []


def test_ein_fix_unter_dem_plan_ordner_des_projekts_heisst_fix_uat(monkeypatch):
    monkeypatch.setenv("TEAM_PLAN_ORDNER", "plaene")
    auftrag = SimpleNamespace(plan="plaene/frank/hm-3.md", stufe=1, titel="Teiler durch null")
    assert bau._nachricht(auftrag, 0.0, [], ["lokal/m"]).startswith("fix(uat): Teiler durch null\n")
    auftrag = SimpleNamespace(plan="plans/frank/hm-3.md", stufe=1, titel="Teiler")
    assert bau._nachricht(auftrag, 0.0, [], ["lokal/m"]).startswith("feat(stufe1): Teiler\n")



@pytest.mark.parametrize("mit_ordner", (True, False))
def test_ein_leerer_bestand_ist_nicht_rot(tmp_path, git_repo, mit_ordner):
    """Ein frisches Projekt im Kit hat noch keinen Test: pytest endet mit 5 („no tests ran“), ohne Test-Ordner
    mit 4. In `Feld H` lag immer schon eine Suite; im Kit baut die Werkbank auch die erste Stufe, und die
    Abnahmetests der Stufe sind die ersten Tests."""
    from test_bau import FIX, NEU, PLAN, PYPROJECT, QUELLE, RECHNER, REZ, Umg, _commit, _schreibe, eigen, plan_text
    _schreibe(git_repo, "pyproject.toml", PYPROJECT)
    _schreibe(git_repo, REZ, RECHNER)
    _schreibe(git_repo, PLAN, plan_text())
    _schreibe(git_repo, QUELLE, NEU)
    _commit(git_repo, "projekt ohne Tests")
    if mit_ordner:
        (git_repo / "tests").mkdir()
    umg = Umg(tmp_path, git_repo)
    with eigen(FIX) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Bestand leer (noch keine Tests)" in r.stdout + r.stderr


def test_ein_roter_bestand_bleibt_rot(tmp_path, git_repo):
    from test_bau import FIX, NEU, PLAN, PYPROJECT, QUELLE, RECHNER, REZ, Umg, _commit, _schreibe, eigen, plan_text
    _schreibe(git_repo, "pyproject.toml", PYPROJECT)
    _schreibe(git_repo, REZ, RECHNER)
    _schreibe(git_repo, "tests/test_kaputt.py", "def test_x():\n    assert False\n")
    _schreibe(git_repo, PLAN, plan_text())
    _schreibe(git_repo, QUELLE, NEU)
    _commit(git_repo, "projekt mit rotem Test")
    umg = Umg(tmp_path, git_repo)
    with eigen(FIX) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == bau.EXIT_ABGELEHNT, r.stdout + r.stderr
    assert "Bestand rot (Code 1)" in r.stderr

# --- der Weg -------------------------------------------------------------------------------------

def test_werkbank_toml_traegt_keinen_weg():
    assert not any(hasattr(wege, name) for name in ("grundeinstellung", "weg", "lokal_bis", "ROLLEN")), (
        "Im Kit gibt den Weg nur das Kit — wege.py liest keinen.")


def test_eine_alte_tabelle_wege_wird_genannt(tmp_path):
    assert wege.alte_wege(tmp_path) is None
    (tmp_path / "werkbank.toml").write_text('[openrouter]\nmodell = "a/b"\n', encoding="utf-8")
    assert wege.alte_wege(tmp_path) is None
    (tmp_path / "werkbank.toml").write_text('[wege]\nralph = "lokal"\n', encoding="utf-8")
    satz = wege.alte_wege(tmp_path)
    assert "[wege] gilt im Kit nicht" in satz and "TEAM_WEG_" in satz, satz
    assert wege.stack(tmp_path) == "python"


# --- der Aufruf ----------------------------------------------------------------------------------

def test_die_hilfe_nennt_genau_die_verben_der_gruppen_a_bis_d():
    """Seit Welle S5d mit den Werkzeugen rund ums Modell (d), seit S7 mit dem Berater (consultant), seit S9a mit dem
    Wissen je Sprache (wissen, Kit-BL-397), seit S24 mit dem Beweis eines Doppels (doppel, Kit-BL-442), seit S25
    mit verwerfen (Kit-BL-445), seit S37 mit fahren (Kit-BL-463), seit S43 mit handabnahme (Kit-BL-487), seit S48
    mit suite (Kit-BL-502), seit S58 mit diagramm (Kit-BL-536), seit S64 mit frankfix (Kit-BL-552), seit S68 mit
    suche und doku (Kit-BL-563, Kit-BL-564), seit S86 mit datenbank (Kit-BL-602), seit S90 mit seite und
    absturzprobe (Kit-BL-627, Kit-BL-629), seit S91 mit strom (Kit-BL-422), seit S92 mit app und android
    (Kit-BL-396), seit S94 mit handy (Kit-BL-682), seit S118 mit leitfaden (Kit-BL-754), seit S120 mit legacy
    (Kit-BL-763), seit S132 mit spezialist (Kit-BL-801)."""
    r = subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "--hilfe"], capture_output=True,
                       text=True, encoding="utf-8", errors="replace", timeout=60)
    assert r.returncode == 0, r.stderr
    verben = set(re.findall(r"^  ([a-z]+)\b", r.stdout.split("Verben:")[1].split("\n\n")[0], re.M))
    assert verben == {"bau", "openrouter", "entladen", "harry", "marv", "frank", "axel",
                      "plan", "aushaertung", "abschluss",
                      "notiz", "textmass", "ausschau", "interview", "stresstest", "benchmark", "durchsicht",
                      "consultant", "stand", "fakten", "wissen", "doppel",
                      "verwerfen", "einstellen", "fahren", "handabnahme", "suite", "diagramm", "frankfix",
                      "suche", "doku", "datenbank", "seite", "absturzprobe", "strom", "app", "android",
                      "handy", "leitfaden", "legacy", "spezialist"}, verben
    for satz in ("Den Weg gibt das Kit", "TEAM_TEST_ORDNER", "TEAM_PLAN_ORDNER", "TEAM_PRODUKTIVCODE",
                 "TEAM_BEUTEBUCH", "TEAM_ERMITTLUNGSAKTEN", "TEAM_CHANGELOG", "TEAM_FIX_PRAEFIX"):
        assert satz in r.stdout, satz


def test_der_bericht_nennt_den_aufruf_aus_der_wurzel(tmp_path):
    """In `Feld H` stand „python src/werkbank.py“ im Bericht; in einem Projekt liegt sie unter team/werkbank/."""
    wurzel = WERKBANK.parent.parent
    assert bau._aufruf(wurzel) == WERKBANK.relative_to(wurzel).as_posix() + "/werkbank.py"
    assert bau._aufruf(tmp_path) == (WERKBANK / "werkbank.py").as_posix()


def test_die_werkbank_nennt_niemanden_beim_namen():
    """Meldungen sagen „an den Menschen“; Entscheide heissen „des Owners“ (die Werkbank kam aus `Feld H`). In Code darf
    der groesste Wert so heissen: $s.Max, [Math]::Max und `Max` nennen niemanden (Welle S109)."""
    treffer = [f"{p.relative_to(WERKBANK)}:{n}" for p in sorted(WERKBANK.rglob("*"))
               if p.is_file() and p.suffix in (".py", ".md", ".toml", ".txt", ".jsonl")
               for n, z in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1)
               if re.search(r"(?<![.:`])\bMax\b", z)]
    assert not treffer, treffer
