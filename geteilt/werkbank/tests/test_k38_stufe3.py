"""Stufe 3 — verb: Schritt 6b Naht-Check."""

from unittest.mock import MagicMock

import aushaertung
import abschluss
import abnahmetest
import bauauftrag
import textmass


def _mock_vor_schritt_6b(git_repo, monkeypatch):
    """Alle Schritte 1–6 grün machen, damit nur Schritt 6b geprüft wird."""
    plan = "K01_test.md"
    (git_repo / plan).write_text("Plan: Kaskade 1 — Test\n", encoding="utf-8")

    # Schritt 1: git rev-parse → Repo-Wurzel
    fake_subprocess = MagicMock()
    fake_subprocess.run.return_value = MagicMock(returncode=0, stdout=str(git_repo) + "\n")
    monkeypatch.setattr(aushaertung, "subprocess", fake_subprocess)

    # Planname validieren
    monkeypatch.setattr(abschluss, "kaskade", lambda p: 1)


    # Plan lesen
    monkeypatch.setattr(aushaertung, "stufen", lambda t: [1])
    monkeypatch.setattr(textmass, "mass", lambda t: {"token": 10})

    # Schritt 2: fehler_plan
    monkeypatch.setattr(aushaertung, "fehler_plan", lambda *a, **k: [])

    # Schritt 3: Abnahme (lokal=False, abnahme leer → nichts fehlt)
    monkeypatch.setattr(bauauftrag, "lies", lambda *a, **k: MagicMock(abnahme=[]))

    # Schritt 4: Abnahmetest-Form (abnahme leer → nichts zu prüfen)
    monkeypatch.setattr(abnahmetest, "testfehler", lambda t: [])

    # Schritt 5: fehler_schnitt
    monkeypatch.setattr(aushaertung, "fehler_schnitt", lambda *a, **k: [])

    # Schritt 5b: funktion_pruefen
    monkeypatch.setattr(aushaertung, "funktion_pruefen", lambda *a, **k: ([], []))

    # Schritt 6: Fokus (kein Hochkomma, kein Zeilenende → fokusfehler leer)
    monkeypatch.setattr(aushaertung, "fokus", lambda *a, **k: "Testfokus ohne Hochkomma")

    return plan


def test_naht_pruefen_mit_fehlern_gibt_3_und_stderr(git_repo, monkeypatch, capsys):
    """naht_pruefen liefert Meldungen → jede auf stderr mit Präfix, Return 3."""
    plan = _mock_vor_schritt_6b(git_repo, monkeypatch)

    meldungen = ["Naht 1: passt nicht", "Naht 2: fehlt"]
    monkeypatch.setattr(aushaertung, "naht_pruefen", lambda wurzel, p: meldungen)

    result = aushaertung.verb(plan, lokal=False)
    assert result == 3

    err = capsys.readouterr().err
    for meldung in meldungen:
        assert f"werkbank: aushaertung: {meldung}" in err


def test_naht_pruefen_ohne_fehler_geht_weiter(git_repo, monkeypatch, capsys):
    """naht_pruefen liefert leere Liste → Schritt 6b hält nicht an, Verarbeitung geht weiter."""
    plan = _mock_vor_schritt_6b(git_repo, monkeypatch)

    monkeypatch.setattr(aushaertung, "naht_pruefen", lambda wurzel, p: [])

    result = aushaertung.verb(plan, lokal=False)
    # Kein Naht-Fehler → nicht 3
    assert result != 3
