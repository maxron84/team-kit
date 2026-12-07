"""Abnahme K12, Stufe 4 (BL-19): `werkbank.py abschluss` schreibt erst die Fragen-Datei (Exit 7), mit
allen Antworten das Abschluss-Doc (Exit 0) und überschreibt nie (Exit 3). Am echten Repo (K10);
geschrieben wird nur unter tmp_path."""
import os
import subprocess
import sys
from pathlib import Path

import abschluss

WURZEL = Path(__file__).resolve().parent.parent
K10 = "plans/team-kaskade-10-verdichten-bilder.md"
FRAGEN = """# Fragen zum Abschluss von Kaskade <N>

Die Antwort kommt unter die Zeile „Antwort:“. Leer heißt offen.

## 1. Abnahme und Qualitäts-Gates

Auftrag: <Auftrag>

Je Punkt erfüllt oder nicht, mit Beleg; ohne Beleg ist es die Frage an den Menschen. Dazu die letzte volle Suite.

Antwort:

## 2. Bewertung des Bauwegs

War der Weg das richtige Werkzeug? Was kostete mehr als erwartet?

Antwort:

## 3. Closeout-Funde

Pflicht: Welche offenen Punkte hat dieser Lauf nebenbei eingelöst, und wer zitiert sie?

Antwort:

## 4. Release-Strategie

Antwort:

## 5. Offene operative Schritte

Antwort:

## 6. Für Menschen

Zehn Sätze ohne Fachkürzel: Frage, gebaut, Überraschung, Kosten, offen.

Antwort:
"""
ANTWORTEN = ["A1", "Zeile eins\n\nZeile zwei", "A3", "A4", "A5", "A6"]


def _lauf(*args):
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    return subprocess.run([sys.executable, str(WURZEL / "werkbank.py"), "abschluss", *args],
                          cwd=WURZEL, env=env, capture_output=True, text=True, encoding="utf-8",
                          errors="replace")


def _kopf():
    return abschluss.kopf((WURZEL / K10).read_text(encoding="utf-8"))


def _beantworte(pfad, antworten):
    teile = pfad.read_text(encoding="utf-8").split("Antwort:\n")
    assert len(teile) == len(antworten) + 1
    text = teile[0]
    for antwort, rest in zip(antworten, teile[1:]):
        text += "Antwort:\n" + (antwort + "\n" if antwort else "") + rest
    pfad.write_text(text, encoding="utf-8")


def _doc_erwartet():
    werte = _kopf()
    return (
        "# Kaskade 10 — Abschluss-Protokoll\n\n"
        "**Thema:** Testausgabe verdichten (BL-16), Bildmessung (BL-5)\n"
        f"**Plan:** `{K10}`, Stufen 1, `RALPH_CAP=1`, `BUDGET_EMPFEHLUNG_USD=10`. **Typ:** {werte['Typ']}\n"
        "**Lauf:** Stufen-Commits 2026-10-31 16:26 bis 2026-10-31 16:26.\n"
        "**Erzeugt** mit `werkbank.py abschluss`: Tabellen aus Trailern, Beutebuch und Ledger; "
        "Text aus `k10-fragen.md`.\n\n"
        "## 0. Für Menschen\n\nA6\n\n"
        "## 1. Ist-Stand\n\n" + abschluss.tabelle_stufen(abschluss.stufen(WURZEL, K10)) + "\n\n"
        "### Abnahme und Qualitäts-Gates\n\nA1\n\n"
        "## 2. Bewertung des Bauwegs\n\nZeile eins\n\nZeile zwei\n\n"
        "## 3. Funde des Red Teams\n\n" + abschluss.tabelle_funde(abschluss.funde(WURZEL, K10)) + "\n\n"
        "## 4. Closeout-Funde\n\nA3\n\n"
        "## 5. Echte Lauf-Kosten\n\n" + abschluss.tabelle_kosten(abschluss.kosten(WURZEL, 10)) + "\n\n"
        "## 6. Release-Strategie\n\nA4\n\n"
        "## 7. Offene operative Schritte\n\nA5\n")


def test_nie_ueberschreiben(tmp_path):
    ziel = tmp_path / "k10.md"
    ziel.write_text("alt", encoding="utf-8")
    r = _lauf(K10, "--ziel", str(ziel))
    assert r.returncode == 3 and "werkbank: abschluss:" in r.stderr
    assert ziel.read_text(encoding="utf-8") == "alt"
    assert not (tmp_path / "k10-fragen.md").exists()


def test_ohne_ziel_gibt_es_das_doc_schon():
    # Vorgabe ist plans/kaskade-10-abschluss.md; die gibt es, also Exit 3 und nichts geschrieben
    r = _lauf(K10)
    assert r.returncode == 3 and "werkbank: abschluss:" in r.stderr
    assert not (WURZEL / "plans" / "kaskade-10-abschluss-fragen.md").exists()


def test_kein_plan_einer_kaskade(tmp_path):
    for plan in ("plans/backlog.md", "plans/team-kaskade-99-gibt-es-nicht.md"):
        r = _lauf(plan, "--ziel", str(tmp_path / "x.md"))
        assert r.returncode == 3 and "werkbank: abschluss:" in r.stderr, plan
    assert list(tmp_path.iterdir()) == []
