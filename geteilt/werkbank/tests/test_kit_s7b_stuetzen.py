"""Skizze H, Welle S7b: die Stützen des Beraters ohne Modell — `werkbank.py fakten` und `werkbank.py stand`.

Entscheid des Owners vor S7b, wörtlich: „Kit-Fassung nach Feld H (Recommended)“ — die Stützen aus `Feld H`
(`pruefstand/abschluss_fakten.py`, `pruefstand/stand.py`) mit den Pfaden des Kits, das Briefing als eigene Fassung des
Kits. Hier an einer künstlichen Kaskade 10 (aus test_kit_s5c_architekt.py), ohne Modell.
"""
import os
import shutil
from pathlib import Path

import pytest

import abschluss
import fakten
import kitpfade
import stand
from test_kit_s5c_architekt import PLAN, _kaskade, _schreibe

WERKBANK = Path(__file__).resolve().parent.parent
FRAGEN = "plans/kaskade-10-abschluss-fragen.md"
# Im Kit die Vorlage, in einer Installation mit --lokal das gelegte Briefing des Projekts.
BRIEFINGE = (WERKBANK.parent.parent / "bootstrap" / "consultant.md", WERKBANK.parent.parent / ".clinerules" / "consultant.md")


def _fragen_lokal(repo, kit="keine"):
    """Die Fragen-Datei wie von `abschluss --lokal` (ohne Abschnitt 6), mit der Zeile der Kit-Meldungen."""
    _schreibe(repo, FRAGEN, abschluss.fragen(10, "Probe fuer den Abschluss", lokal=True, kit=(kit, "")))


def test_ohne_fragen_nennt_fakten_den_befehl(git_repo, capsys):
    _kaskade(git_repo)
    assert fakten.main([PLAN], git_repo) == 0
    assert f"Fragen-Datei fehlt: erst der Mensch: architekt abschluss {PLAN}" in capsys.readouterr().out


def test_ohne_abschnitt_6_ist_fuer_menschen_nicht_offen(git_repo, capsys):
    _kaskade(git_repo)
    _fragen_lokal(git_repo)
    zeit = 2000000000
    _schreibe(git_repo, ".team-logs/volle-suite-20330518-033320.log", "...\n12 passed in 1.00s\n")
    os.utime(git_repo / ".team-logs" / "volle-suite-20330518-033320.log", (zeit, zeit))
    assert fakten.main([PLAN], git_repo) == 0
    aus = capsys.readouterr().out
    assert f"Fragen-Datei {FRAGEN}: offen Antwort 1, 2, 3, 4, 5\n" in aus, aus[:400]
    assert "Belege für Antwort 1 (Abnahme und Qualitäts-Gates)" in aus and "- Stufe 1 Probe:" in aus, aus
    assert "Letzte volle Suite: 12 passed in 1.00s (volle-suite-20330518-033320.log" in aus, aus
    assert f"werkbank.py fakten {PLAN} --antwort 1" in aus, aus  # seit Welle S121 (Kit-BL-774), vorher der Editor
    pfad = git_repo / FRAGEN
    pfad.write_text(pfad.read_text(encoding="utf-8").replace("Antwort:\n", "Antwort:\nja\n"), encoding="utf-8")
    assert fakten.main([PLAN], git_repo) == 0
    aus = capsys.readouterr().out
    assert "alle Antworten stehen" in aus and f"Der Mensch: architekt abschluss {PLAN}" in aus, aus
    assert "Für Menschen schreibt dabei das Modell" in aus, aus


def test_eine_offene_kit_zeile_kommt_zuerst(git_repo, capsys):
    _kaskade(git_repo)
    _fragen_lokal(git_repo, kit="")
    assert fakten.main([PLAN], git_repo) == 0
    aus = capsys.readouterr().out
    assert f"Offen ist zuerst die Zeile „{abschluss.KIT_ZEILE}:“" in aus and "Belege für Antwort" not in aus, aus
    assert "Keine Kit-Datei weicht von team/.kit-stand ab." in aus, aus


def test_verlangt_liest_das_briefing_des_kits(git_repo, capsys):
    _kaskade(git_repo)
    _fragen_lokal(git_repo)
    briefing = next((b for b in BRIEFINGE if b.is_file()), None)
    if briefing is None:
        pytest.skip("Kein Briefing des Beraters in dieser Ablage (eine Installation ohne --lokal).")
    (git_repo / ".clinerules").mkdir()
    shutil.copy(briefing, git_repo / ".clinerules" / "consultant.md")
    assert fakten.main([PLAN, "4"], git_repo) == 0
    aus = capsys.readouterr().out
    assert "Verlangt (Briefing): 4. Wie das Projekt ausgeliefert wird" in aus, aus[:600]


def test_falscher_aufruf_ist_exit_2(git_repo, capsys):
    _kaskade(git_repo)
    assert fakten.main([], git_repo) == 2
    assert fakten.main([PLAN, "7"], git_repo) == 2
    assert fakten.main(["plans/backlog.md"], git_repo) == 2
    assert f"Aufruf: {kitpfade.PYTHON} " in capsys.readouterr().out


def test_stand_ohne_plan_und_nach_dem_bau(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    assert stand.stand(git_repo) == 0
    assert "Kein aktiver Plan einer Kaskade in .ralph-plan (fehlt)." in capsys.readouterr().out
    _kaskade(git_repo)
    _schreibe(git_repo, ".ralph-plan", PLAN + "\n")
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert f"Kaskade 10: Plan {PLAN} (aus .ralph-plan)" in aus and "Stufen gebaut seit dem Plan: 1 von 1" in aus, aus
    assert f"Schritt 4: Closeout; der Mensch: architekt abschluss {PLAN}" in aus, aus
    _fragen_lokal(git_repo, kit="")
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert f"Closeout: Fragen ja (offen: {abschluss.KIT_ZEILE}, 1, 2, 3, 4, 5), Doc nein" in aus, aus
    assert f"werkbank.py fakten {PLAN}" in aus, aus
