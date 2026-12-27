"""Kit-BL-651 (Welle S92): Zur Handabnahme zeigt das Kit dem Berater die Schnittstelle, damit er dem Menschen Schritte
zum Ausprobieren schreibt. Es waren höchstens 20 Zeilen, ohne einen Hinweis; gliedert der Auftrag nach Überschriften je
Datei, fehlte so am Ende, was die Seite zeigt: die Liste, das Löschen, das Laden."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import handabnahme  # noqa: E402

KOPF = "**Plan:** Kaskade 1 — A\n**Typ:** Bau\n**Auftrag:** Die App zeigt eine Liste.\n**Vorbild:** keins\n---\n"


def _punkte(n):
    return "".join(f"- Zusage {i}\n\n" for i in range(1, n + 1))


@pytest.fixture
def zeige(git_repo, capsys, monkeypatch):
    """Was werkbank.py handabnahme zu einer Kaskade ausgibt, deren Schnittstelle n Punkte hat."""
    plan = "plans/team-kaskade-1-a.md"
    monkeypatch.setattr(handabnahme, "geschlossene", lambda wurzel: {1: plan})
    monkeypatch.setattr(handabnahme, "lage", lambda wurzel, n=None: {
        "n": 1, "umfasst": [1], "bis": 0, "plan": plan, "datei": handabnahme.datei(1), "befund": "", "buchstabe": "",
        "noetig": True})

    def ausgabe(n):
        pfad = git_repo / "plans/team-kaskade-1-a/auftrag.md"
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text(f"{KOPF}## Lage\n\nNeu.\n\n## Schnittstelle\n\n- Geänderte Datei: `tests/test_a.py`\n\n"
                        f"{_punkte(n)}", encoding="utf-8")
        assert handabnahme.main(wurzel=git_repo) == 0
        text = capsys.readouterr().out.split("Schnittstelle (Auftrag von Kaskade 1):\n")[1]
        return text.split("\nSo gehst du vor:")[0].split("\n")
    return ausgabe


def test_die_schnittstelle_steht_ganz_da(zeige):
    zeilen = zeige(handabnahme.SCHNITTSTELLE_ZEILEN)
    assert zeilen[:60] == [f"  - Zusage {i}" for i in range(1, 61)] and not any("Zeilen mehr" in z for z in zeilen)


def test_was_nicht_passt_sagt_das_kit(zeige):
    zeilen = zeige(handabnahme.SCHNITTSTELLE_ZEILEN + 7)
    assert zeilen[59:61] == ["  - Zusage 60", "  … und 7 Zeilen mehr: Lies sie in plans/team-kaskade-1-a/auftrag.md, "
                             "ehe du die Schritte schreibst."]


def test_der_abschnitt_kommt_ganz():
    text = f"## Schnittstelle\n\n{_punkte(45)}## Danach\n\n- nicht das\n"
    assert handabnahme.abschnitt(text, "Schnittstelle") == [f"- Zusage {i}" for i in range(1, 46)]
    assert handabnahme.abschnitt(text, "Schnittstelle", 12) == [f"- Zusage {i}" for i in range(1, 13)]
    assert handabnahme.abschnitt(text, "Fehlt") == []
