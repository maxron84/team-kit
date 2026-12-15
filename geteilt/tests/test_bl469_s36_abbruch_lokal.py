#!/usr/bin/env python3
"""Welle S36 (Kit-BL-469): Nach einem Strg+C im lokalen Bau faehrt derselbe
Befehl der Sequenz weiter.

WAS IM FELD PASSIERTE (2026-12-14, Kaskade 6 im naechsten Projekt des local kit)
    Der Mensch fuhr die Sequenz der Werkbank (`bash <planstamm>/sequenz.sh`).
    Fuenf Sekunden nach dem Start brach ein Strg+C den Bau von Stufe 1 ab
    (Exit 130). Der Aufruf hinterliess seinen Stub aus BL-326, lokal gelaufen,
    und der Baum blieb sauber. Jeder neue Anlauf derselben Zeile endete danach
    mit Exit 3: Der Konsistenz-Check der Sequenz (`vollautomatik --pruefen`,
    mit `&&` vor dem Start) meldete den Stub als Kostenluecke, und vermerkt
    haette ihn erst ein Start, zu dem es nie kam. Drei Runden, bis der Berater
    die Sequenz mit einem eigenen Befehl umging.

WAS GEBAUT IST
    Ein lokaler Aufruf kostet keine USD. Lief jeder abgebrochene Aufruf lokal
    (`team_weg` lokal), meldet die Pruefung bei sauberem Baum keine
    Kostenluecke, auch `--pruefen` nicht (0 statt 3); der Start vermerkt den
    Stub wie bisher. Ein Stub eines anderen Wegs bleibt eine Kostenluecke
    (3, `test_bl330_pruefen_ohne_start.py`), und ein schmutziger Baum haelt an
    wie bisher (2 bei `--pruefen`, 42 beim Start).
"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_bl326_abgebrochener_rollenaufruf as h326  # noqa: E402
import test_bl330_333_336_startpruefung as h330  # noqa: E402
import test_bl330_pruefen_ohne_start as h330p  # noqa: E402

BAHNEN = ("bash", "pwsh")
PROGRAMM = {"befehl": "python3 team/werkbank/werkbank.py bau plans/team-kaskade-6-x.md 1", "stufe": 1}


def _lokaler_stub(repo):
    """Der Stub aus dem Feld: Ralph, lokal ueber die Werkbank, ohne Sitzung."""
    return h326._stub_datei(repo / ".ralph-logs", "stufe-1-20261214-225226.json",
                            sitzung=None, start="2026-12-14T22:52:26",
                            team_weg="lokal", team_programm=PROGRAMM)


def _gesichtet(stub):
    return json.loads(stub.read_text(encoding="utf-8")).get("team_gesichtet")


@pytest.mark.parametrize("bahn", BAHNEN)
def test_ein_lokaler_stub_auf_sauberem_baum_haelt_die_sequenz_nicht_an(tmp_path, bahn):
    """Der Feldfall: Die Probe meldet nichts, und der Start danach vermerkt
    den Stub und laeuft — derselbe Befehl der Sequenz faehrt also weiter."""
    repo = h330._vollautomatik(tmp_path, bahn)
    stub = _lokaler_stub(repo)
    rc, aus = h330p._pruefe(repo, bahn, "--pruefen", TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 0, (f"{bahn}: Der Konsistenz-Check haelt die Sequenz nach einem "
                     f"lokalen Abbruch an (Exit {rc}):\n{aus}")
    assert "Lokal gelaufen" in aus and "Kit-BL-469" in aus, aus
    assert "UNBEKANNT" not in aus and "nichts zu melden" in aus, aus
    assert not _gesichtet(stub), f"{bahn}: Die Probe hat den Stub vermerkt"
    rc, aus = h330p._pruefe(repo, bahn, TEAM_REDTEAM_FOCUS="Naht A")
    assert rc != 42 and "ANGEHALTEN" not in aus, aus
    assert "STUB ralph" in aus, f"{bahn}: Der Start kam nicht bis zum Bau:\n{aus}"
    assert _gesichtet(stub), f"{bahn}: Der Start hat den Stub nicht vermerkt"


@pytest.mark.parametrize("bahn", BAHNEN)
def test_ein_stub_eines_anderen_wegs_bleibt_eine_kostenluecke(tmp_path, bahn):
    """Neben dem lokalen Stub einer aus der Agenten-CLI: Dessen Kosten sind
    unbekannt, die Probe meldet 3 wie bisher (BL-330)."""
    repo = h330._vollautomatik(tmp_path, bahn)
    _lokaler_stub(repo)
    h326._stub_datei(repo / ".team-logs", "frank-HM-3-v1-20261010-214712.json", rolle="frank")
    rc, aus = h330p._pruefe(repo, bahn, "--pruefen", TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 3, aus
    assert "UNBEKANNT" in aus and "Lokal gelaufen" not in aus, aus


@pytest.mark.parametrize("bahn", BAHNEN)
def test_ein_lokaler_stub_auf_schmutzigem_baum_haelt_an_wie_bisher(tmp_path, bahn):
    """Halbe Arbeit bleibt zu sichten, auch nach einem lokalen Aufruf; nur die
    Kosten nennt die Meldung jetzt richtig."""
    repo = h330._vollautomatik(tmp_path, bahn)
    stub = _lokaler_stub(repo)
    (repo / "src").mkdir(exist_ok=True)
    (repo / "src" / "halbe-arbeit.sh").write_text("x=1\n", encoding="utf-8")
    rc, aus = h330p._pruefe(repo, bahn, "--pruefen", TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 2, aus
    assert "Ein Start hielte vor der ersten Rolle an" in aus, aus
    assert "Lokal gelaufen: Er kostet keine USD" in aus and "UNBEKANNT" not in aus, aus
    assert not _gesichtet(stub)
    rc, aus = h330p._pruefe(repo, bahn, TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 42 and "ANGEHALTEN" in aus, aus
