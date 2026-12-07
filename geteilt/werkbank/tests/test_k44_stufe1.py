"""Abnahmetest Stufe 1: AUSSER ergänzt um pruefstand/bau/aufgaben/.

Im Kit (Skizze H, Welle S5d) liegt pruefstand/ nur im Bereich, wenn TEAM_WEITERER_CODE es nennt — wie in `Feld H`,
wenn es die Werkbank des Kits faehrt."""
import subprocess

import durchsicht


def test_ausser_wert():
    assert durchsicht.AUSSER == ("pruefstand/ergebnisse/", "pruefstand/bau/aufgaben/")


def test_ausser_ist_tupel_von_strings():
    assert isinstance(durchsicht.AUSSER, tuple)
    assert all(isinstance(e, str) for e in durchsicht.AUSSER)


def test_dateien_schliesst_aufgaben_ordner_aus(git_repo, monkeypatch):
    monkeypatch.setenv("TEAM_WEITERER_CODE", "messstand pruefstand")
    (git_repo / "pruefstand" / "bau" / "aufgaben").mkdir(parents=True)
    (git_repo / "pruefstand" / "bau" / "aufgaben" / "aufgabe1.md").write_text("Aufgabe", encoding="utf-8")
    (git_repo / "pruefstand" / "ergebnisse").mkdir(parents=True)
    (git_repo / "pruefstand" / "ergebnisse" / "alt.md").write_text("Ergebnis", encoding="utf-8")
    (git_repo / "pruefstand" / "aenderbar.md").write_text("Aenderbar", encoding="utf-8")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "test"], check=True, capture_output=True)
    pfade = [p for p, _ in durchsicht.dateien(git_repo)]
    assert "pruefstand/bau/aufgaben/aufgabe1.md" not in pfade
    assert "pruefstand/ergebnisse/alt.md" not in pfade
    assert "pruefstand/aenderbar.md" in pfade


def test_alte_namen_unter_den_aufgaben_nicht_gefunden(git_repo, monkeypatch):
    """Der alte Name steht zusammengesetzt, damit die Suche diese Datei nicht trifft (wie in
    tests/test_bl36_durchsicht_suche.py)."""
    monkeypatch.setenv("TEAM_WEITERER_CODE", "messstand pruefstand")
    alt = "MODELL_" + "32K"
    (git_repo / "pruefstand" / "bau" / "aufgaben" / "dauer").mkdir(parents=True)
    (git_repo / "pruefstand" / "bau" / "aufgaben" / "dauer" / "test_bau_dauer.py").write_text(
        f"from modellwahl import {alt}\n", encoding="utf-8")
    (git_repo / "pruefstand" / "messung.py").write_text(f"x = {alt}\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "test"], check=True, capture_output=True)
    treffer = durchsicht.alte_namen(durchsicht.dateien(git_repo))
    assert treffer == [("pruefstand/messung.py", 1, alt)]
