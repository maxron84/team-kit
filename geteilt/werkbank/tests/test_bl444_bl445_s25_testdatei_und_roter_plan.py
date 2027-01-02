"""BL-444 und BL-445 (Skizze H, Welle S25): ein Auftrag mit neuer Testdatei, ein Plan aus einem roten Lauf.

WAS IM FELD PASSIERT IST (2026-12-13)
    Der Berater schrieb den Auftrag einer Kaskade neu und nannte darin „dazu der neue Test tests/<name>.py“. Der
    Planer schnitt dafür eine dritte Stufe (abgelehnt: keine Datei src/<name>.sh) und legte die Testdatei dann in
    Stufe 2 aus dem Startblock des Skripts an; deren Abnahmetest prüfte, dass es die Datei gibt. Nach 25 Minuten
    endete plan mit Exit 6 (über architekt.sh 1), der Plan lag nicht committet da, im Protokoll stand zuletzt ein ok,
    und `stand` riet: „Plan committen; dann aushaertung“.

DER FIX
    plan hält einen Auftrag mit neuer Testdatei vor dem Modell an (Exit 7, über architekt.sh 46), der Schnitt nennt
    dem Modell den Grund, das Ende jedes Laufs steht im Protokoll, stand erkennt einen roten Plan an seinem Entwurf,
    und werkbank.py verwerfen räumt einen Plan weg, der nicht committet ist.
"""
import json
import os
import subprocess
import time
from pathlib import Path

import pytest

import planer
import stand
import werkbank
import wege

AUFTRAG = "plans/team-kaskade-2-neu/auftrag.md"
PLAN = "plans/team-kaskade-2-neu.md"
ENTWURF = "notizen/plan/team-kaskade-2-neu-20261213-132531.md"
KOPF = ("**Plan:** Kaskade 2 — Neu\n**Typ:** Bau\n**Auftrag:** Ein leerer Wert endet mit Exit 1.\n"
        "**Vorbild:** keins\n---\n\n")
MIT_TESTDATEI = "## Schnittstelle\n\n- Geänderte Datei: src/probe.sh; dazu der neue Test\n  tests/test_neu.py.\n"
OHNE_TESTDATEI = "## Lage\n\n- Ein leerer Wert ist ein Fehler; alle Tests unter tests/ bleiben grün.\n"
WURZEL = Path(__file__).resolve().parents[3]


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _schreibe(repo, name, text):
    pfad = Path(repo) / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(text, encoding="utf-8", newline="\n")
    return pfad


def _projekt(repo, rumpf):
    _schreibe(repo, "src/probe.sh", "#!/usr/bin/env bash\nwert() {\n    printf '1\\n'\n}\n")
    _schreibe(repo, "tests/test_probe.py", "def test_da():\n    assert True\n")
    _schreibe(repo, AUFTRAG, KOPF + rumpf)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "start")


def _roter_plan(repo, alter=5):
    """Wie im Feld: Der Plan liegt, nicht committet, mit dem Test einer Stufe; der Lauf sicherte danach (alter > 0)
    oder lange davor (alter < 0) seinen Entwurf."""
    _schreibe(repo, PLAN, "# Kaskade 2 — Neu\n\n## Stufe 1 — Wert\n\n## Stufe 2 — Test\n")
    _schreibe(repo, "plans/team-kaskade-2-neu/stufe-2/tests/test_k2_stufe2.py", "def test_x():\n    assert False\n")
    entwurf = _schreibe(repo, ENTWURF, "Entwurf\n")
    zeit = time.time() + alter
    os.utime(entwurf, (zeit, zeit))


def _stand(repo, monkeypatch, capsys):
    monkeypatch.chdir(repo)
    monkeypatch.setenv("WERKBANK_NOTIZEN", "notizen")
    monkeypatch.setattr(stand, "letzter_eintrag", lambda: None)
    assert stand.stand(repo) == 0
    return capsys.readouterr().out


# --- BL-444: ein Auftrag mit neuer Testdatei ----------------------------------------------------------------------

def test_neue_testdateien_findet_nur_neue_unter_dem_testordner(git_repo):
    _projekt(git_repo, OHNE_TESTDATEI)
    text = ("dazu der neue Test\n  tests/test_neu.py. Bestand: `tests/test_probe.py`; Franks Fassung "
            "plans/frank/hm-3/stufe-1/tests/test_hm3.py; Abnahme tests/test_k2_stufe1.py; Daten tests/daten/a.b.json")
    assert planer.neue_testdateien(git_repo, text) == ["tests/test_neu.py", "tests/daten/a.b.json"]


def test_plan_haelt_einen_auftrag_mit_neuer_testdatei_vor_dem_modell_an(git_repo, monkeypatch, capsys):
    _projekt(git_repo, MIT_TESTDATEI)

    def kein_modell(*_a, **_k):
        raise AssertionError("plan fragte das Modell")

    monkeypatch.setattr(planer, "lauf", kein_modell)
    monkeypatch.chdir(git_repo)
    assert werkbank.main(["plan", AUFTRAG]) == 7
    assert ("plan: Der Auftrag verlangt eine neue Testdatei: tests/test_neu.py. Die Tests schreibt die Werkbank "
            "selbst") in capsys.readouterr().err


def test_ein_auftrag_mit_vorhandenen_tests_geht_durch(git_repo, monkeypatch):
    _projekt(git_repo, OHNE_TESTDATEI + "- Der Bestand tests/test_probe.py bleibt.\n")
    gerufen = []
    monkeypatch.setattr(planer, "lauf", lambda _w, auftrag: gerufen.append(auftrag) or (0, "Plan geschrieben"))
    monkeypatch.chdir(git_repo)
    assert werkbank.main(["plan", AUFTRAG]) == 0
    assert gerufen == [AUFTRAG]


def test_der_schnitt_nennt_dem_modell_den_grund_einer_teststufe(git_repo):
    """Im Feld: „Stufe 3: src/../tests/… ist keine Datei src/<name>.sh“, danach legte Stufe 2 die Datei an."""
    _projekt(git_repo, OHNE_TESTDATEI)
    text = ("## Stufe 1 — Wert\nneu: src/neu.sh\ninhalt: der Wert\n\n"
            "## Stufe 2 — Test\nneu: src/../tests/test_neu.py\ninhalt: der Test\n")
    with pytest.raises(planer.NichtInForm) as fehler:
        planer.schnitt_lesen(text, git_repo, wege.SPRACHEN["bash"])
    assert ("Stufe 2: src/../tests/test_neu.py ist keine Datei src/<name>.sh; sie ist eine Testdatei, und die Tests "
            "schreibt die Werkbank selbst") in str(fehler.value), fehler.value
    assert "Stufe 1" not in str(fehler.value), fehler.value


# --- BL-445: das Ende im Protokoll, ein roter Plan, verwerfen -----------------------------------------------------

def test_das_ende_eines_laufs_steht_im_protokoll(git_repo, monkeypatch, tmp_path):
    _projekt(git_repo, OHNE_TESTDATEI)
    notizen = tmp_path / "notizen"
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(notizen))
    rot = "Plan geschrieben: x; Selbstprüfung Stufe 2: rot nach den Runden"
    monkeypatch.setattr(planer, "_lauf", lambda *_a: (6, rot))
    assert planer.lauf(git_repo, AUFTRAG) == (6, rot)
    zeile = json.loads((notizen / "protokoll.jsonl").read_text(encoding="utf-8").splitlines()[-1])
    assert (zeile["quelle"], zeile["art"], zeile["ergebnis"], zeile["exit"], zeile["grund"]) == (
        PLAN, "plan", "fehler", 6, rot)


def test_auch_eine_ausnahme_steht_am_ende_im_protokoll(git_repo, monkeypatch, tmp_path):
    _projekt(git_repo, OHNE_TESTDATEI)
    notizen = tmp_path / "notizen"
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(notizen))

    def kaputt(*_a):
        raise OSError("Platte voll")

    monkeypatch.setattr(planer, "_lauf", kaputt)
    with pytest.raises(OSError):
        planer.lauf(git_repo, AUFTRAG)
    zeile = json.loads((notizen / "protokoll.jsonl").read_text(encoding="utf-8").splitlines()[-1])
    assert (zeile["quelle"], zeile["ergebnis"], zeile["exit"], zeile["grund"]) == (
        PLAN, "fehler", None, "OSError: Platte voll")


def test_stand_nennt_den_roten_plan_und_die_testdatei(git_repo, monkeypatch, capsys):
    """Der Fall aus dem Feld: Vorher stand hier „Schritt 3: Plan committen …; dann aushaertung“."""
    _projekt(git_repo, MIT_TESTDATEI)
    _roter_plan(git_repo)
    aus = _stand(git_repo, monkeypatch, capsys)
    assert "Der Auftrag verlangt eine neue Testdatei: tests/test_neu.py." in aus, aus
    assert (f"Der Plan ist nicht committet und stammt aus einem Lauf, der nicht grün endete (Entwurf {ENTWURF}): "
            "nie committen, verwerfen") in aus, aus
    assert (f"Nächster Schritt laut Briefing: Schritt 1: den Plan verwerfen (werkbank.py verwerfen {PLAN}), den "
            "Auftrag ohne die Testdatei neu schreiben") in aus, aus
    assert "Plan committen" not in aus, aus


def test_stand_ohne_testdatei_nennt_den_roten_plan(git_repo, monkeypatch, capsys):
    _projekt(git_repo, OHNE_TESTDATEI)
    _roter_plan(git_repo)
    aus = _stand(git_repo, monkeypatch, capsys)
    assert "Der Auftrag verlangt" not in aus, aus
    assert (f"Nächster Schritt laut Briefing: Schritt 2: den Plan verwerfen (werkbank.py verwerfen {PLAN}), die "
            "Ursache aus dem Entwurf") in aus, aus


def test_ein_entwurf_vor_dem_plan_heisst_nicht_rot(git_repo, monkeypatch, capsys):
    """Ein Entwurf, der älter ist als der Plan, stammt aus einem früheren Lauf; der Plan kam aus einem grünen."""
    _projekt(git_repo, OHNE_TESTDATEI)
    _roter_plan(git_repo, alter=-600)
    aus = _stand(git_repo, monkeypatch, capsys)
    assert "nicht grün endete" not in aus, aus
    # Welle S98 (Kit-BL-691): ein Plan ohne Sequenz ist nicht abgeschlossen; die Zeile dazu nennt stand
    assert "Nächster Schritt laut Briefing: Schritt 3: Der Plan steht, seine Sequenz fehlt noch" in aus, aus


def test_verwerfen_raeumt_einen_plan_weg_der_nicht_committet_ist(git_repo, monkeypatch, capsys):
    _projekt(git_repo, OHNE_TESTDATEI)
    _roter_plan(git_repo)
    monkeypatch.chdir(git_repo)
    assert werkbank.main(["verwerfen", PLAN]) == 0
    aus = capsys.readouterr().out
    assert f"{PLAN}: verworfen, 2 Dateien" in aus
    assert not (git_repo / PLAN).exists() and not (git_repo / "plans/team-kaskade-2-neu/stufe-2").exists()
    assert (git_repo / AUFTRAG).is_file() and (git_repo / ENTWURF).is_file()
    # Welle S135 (Kit-BL-834): In der Probe verwarf der Berater auf „Hallo“ hin den alten Plan, dachte dann anderthalb
    # Minuten im Kreis und gab dem Menschen einen Befehl und dazu A, B und C. Die Frage steht wörtlich in stand
    assert aus.rstrip().endswith("Als Nächstes werkbank.py stand: Es sagt, ob erst der Auftrag dran ist, und druckt sonst "
                                 "den Satz und die Frage für den Menschen (Kit-BL-834)."), aus
    aus = _stand(git_repo, monkeypatch, capsys)
    assert "**Soll ich den Befehl selbst im Terminal fahren?**" in aus and "Befehl für den Menschen, wörtlich: " in aus, aus


def test_verwerfen_laesst_committetes_stehen_und_prueft_den_aufruf(git_repo, monkeypatch, capsys):
    """Seit Welle S29 (Kit-BL-452) räumt verwerfen einen committeten Plan weg, solange keine Stufe gebaut ist;
    stehen bleibt einer, nach dem gebaut wurde."""
    _projekt(git_repo, OHNE_TESTDATEI)
    _roter_plan(git_repo)
    _git(git_repo, "add", PLAN)
    _git(git_repo, "commit", "-qm", "plan")
    _git(git_repo, "commit", "--allow-empty", "-qm", "feat(stufe1): Wert")
    monkeypatch.chdir(git_repo)
    assert werkbank.main(["verwerfen", PLAN]) == 1
    assert "1 Stufe(n) schon gebaut" in capsys.readouterr().err
    assert (git_repo / PLAN).is_file()
    assert (git_repo / "plans/team-kaskade-2-neu/stufe-2/tests/test_k2_stufe2.py").is_file()
    assert werkbank.main(["verwerfen", "plans/irgendwas.md"]) == 2
    assert werkbank.main(["verwerfen", "plans/team-kaskade-3-leer.md"]) == 1


def test_ein_plan_den_es_gibt_nennt_verwerfen(git_repo):
    _projekt(git_repo, OHNE_TESTDATEI)
    _roter_plan(git_repo)
    with pytest.raises(planer.PlanFalsch, match="verwerfen"):
        planer.auftrag_lesen(git_repo, AUFTRAG)


# --- Briefing und Howto ---------------------------------------------------------------------------------------

def test_briefing_und_howto_sagen_es():
    briefing, howto = WURZEL / "bootstrap" / "consultant.md", WURZEL / "doku" / "howto-lokal-mit-cline.md"
    if not briefing.is_file() or not howto.is_file():
        pytest.skip("Briefing und Howto liegen hier nicht (Installation des Projekts)")
    zeile = ("| 1 | ohne Ergebnis, etwa ein Plan, dessen Prüfung rot blieb | Berater starten: „Weiter mit K<N>, "
             "Exit 1.“ |")
    assert zeile in howto.read_text(encoding="utf-8")
