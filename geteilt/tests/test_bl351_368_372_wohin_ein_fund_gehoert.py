#!/usr/bin/env python3
"""BL-351, BL-368, BL-372: Wohin ein Fund gehoert, wenn Frank ihn nicht
fixen kann oder nicht fixen darf.

Drei Feldfaelle, eine Bauart: Jede Rolle hielt sich an ihre Regel, und der
Schaden entstand dort, wo zwei Regeln einen Fall nicht kannten.

BL-351 (`Feld H`, 2026-10-27/28)
    Ein Fund behauptete als Erwartung — regelkonform nach BL-289, denn den
    Modellserver durfte im Loop niemand starten —, der Server kuerze einen zu
    langen Prompt still. Der Plan hatte mit Rohdaten das Gegenteil gemessen
    (HTTP 400) und darauf eine Auftragsgrenze festgelegt. Frank setzte die
    Erwartung um und halbierte die Grenze; erst die Abnahme fand den Schaden.
    Gebaut (Regeltext, Entscheid des Owners 2026-12-04): Punkt 3 des
    Beutezug-Dreisatzes verlangt bei einem gemessenen Fremdsystem die
    Planstelle; das Ausschlusskriterium schickt einen Fund, der einen Wert
    aus den Vertraegen des Plans umstellt, an den Architekten; jeder
    ausgehaertete Plan traegt einen Abschnitt `## Verträge`.

BL-368 (`Feld I`, 2026-10-29)
    Marv legte den Reproducer einer Testluecke gruen ab — der erweiterte Test
    WAR die Behebung. Franks Gegenprobe konnte ihn nie rot sehen; drei
    Rollbacks und eine Ermittlung fuer einen Fund der Schwere „klein".
    Gebaut (nur die Regel, Entscheid des Owners): Der Reproducer einer
    Testluecke ist der rote Test der fehlenden Zusicherung.

BL-372 (`Feld I`, 2026-11-19)
    „(nicht angelegt; Entscheid des Stakeholders nötig)" in der
    Reproducer-Zeile, der Status trotzdem `an Frank übergeben`: Frank fand
    den Entscheid zu Recht nicht, die Fix-Phase rollte dreimal zurueck, Axel
    ermittelte fuer 9,61 USD. Gebaut, Teil (1): Das Ausschlusskriterium kennt
    die Gattung „braucht den Menschen", und `beutebuch.py lint` fragt nach —
    als Hinweis, der nicht sperrt.

Die Regeldatei prueft dieser Test an der Vorlage; im Projekt ist sie
Projektdatei und wird sichtbar uebersprungen (Kit-BL-307).
"""
import re
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import kit_pfad, quelle

REPO_ROOT = Path(__file__).resolve().parents[2]

for _tools in (REPO_ROOT / "geteilt" / "tools", kit_pfad("tools")):
    if Path(_tools).is_dir():
        sys.path.insert(0, str(_tools))
        break
import beutebuch  # noqa: E402

BEUTEBUCH_PY = kit_pfad("tools", "beutebuch.py")
REGELDATEI = ("bootstrap/CLAUDE.md.vorlage",)
BRIEFING = {rolle: (f"geteilt/prompts/rolle-{rolle}.md",
                    f"team/prompts/rolle-{rolle}.md")
            for rolle in ("architekt", "harry", "marv")}


def _text(*kandidaten):
    """Der Text mit gefalteten Zeilenumbruechen: Der Umbruch ist Satzform."""
    return re.sub(r"\s+", " ", quelle(*kandidaten).read_text(encoding="utf-8"))


# --- BL-351: das gemessene Fremdsystem und die Vertraege des Plans ------------

def test_punkt_3_verlangt_bei_einem_gemessenen_fremdsystem_die_planstelle():
    t = _text(*REGELDATEI)
    assert "Verhalten eines Fremdsystems, das der Plan gemessen hat" in t, (
        "BL-351: Punkt 3 des Beutezug-Dreisatzes kennt nur Sprachkonstruktion "
        "und Befehl — ein Fremdsystem, das im Loop niemand starten darf, "
        "faellt durch beide Raster")
    assert re.search(r"zitiert der Fund die Planstelle und sagt, warum die "
                     r"Messung nicht trägt", t.replace("*", "")), (
        "BL-351: Punkt 3 sagt nicht, was ein Fund ueber ein gemessenes "
        "Fremdsystem nennen muss")
    assert "Kit-BL-351" in t


def test_ein_vertragswert_geht_an_den_architekten():
    t = _text(*REGELDATEI).replace("*", "")
    assert re.search(r"Ebenso nicht an Frank geht ein Fund, dessen Erwartung "
                     r"einen Wert aus den Verträgen des Plans umstellt", t), (
        "BL-351: Das Ausschlusskriterium kennt nur die Messreihe")
    assert re.search(r"Er geht an den Architekten; der entscheidet die "
                     r"Richtung", t), (
        "BL-351 (Entscheid des Owners): Ueber einen vertragsaendernden Fund "
        "entscheidet der Architekt")


def test_jeder_plan_traegt_seine_vertraege():
    """Entscheid des Owners zu BL-351: „Verträge" wird ein fester
    Planabschnitt — damit Harry und Marv ihn finden. Die Regeldatei nennt ihn
    fuer die Rollen, die er begrenzt; das Briefing des Architekten fuer den,
    der den Plan schreibt."""
    regel = _text(*REGELDATEI).replace("*", "")
    assert "Jeder ausgehärtete Plan trägt einen Abschnitt `## Verträge`" in regel
    architekt = _text(*BRIEFING["architekt"]).replace("*", "")
    assert "Jeder Plan hat einen Abschnitt `## Verträge`" in architekt
    assert "kommt zu mir, nicht zu Frank" in architekt
    assert "Kit-BL-351" in architekt


# --- BL-368: der Reproducer einer Testluecke ist rot --------------------------

def test_die_regeldatei_kennt_die_testluecke():
    t = _text(*REGELDATEI).replace("*", "")
    assert re.search(r"Ist der Fund selbst eine Testlücke, legt der Finder den "
                     r"Reproducer als roten Test der fehlenden Zusicherung ab", t)
    assert "nie als schon erweiterten, grünen Test" in t
    assert "Kit-BL-368" in t


@pytest.mark.parametrize("rolle", ["harry", "marv"])
def test_beide_angreifer_kennen_die_testluecke(rolle):
    """Harry und Marv stehen auf 45 Zeilen; der Satz kam zeilenneutral, und
    beide Briefings tragen ihn gleich (BL-368)."""
    t = _text(*BRIEFING[rolle]).replace("*", "")
    assert "bei einer Testlücke der Test der fehlenden Zusicherung, nie der grüne" in t, (
        f"rolle-{rolle}.md: Der Reproducer einer Testluecke ist nicht als "
        f"roter Test verlangt (Kit-BL-368)")
    assert "Kit-BL-368" in t
    assert "strict=True" in t, "der strict-Wert ging beim Verdichten verloren"


# --- BL-372: der Fund, der den Menschen braucht -------------------------------

def test_das_ausschlusskriterium_kennt_den_menschen():
    t = _text(*REGELDATEI).replace("*", "")
    assert re.search(r"Und nicht an Frank geht ein Fund, dessen Fix einen "
                     r"Entscheid oder einen Lauf braucht, den nur der Mensch "
                     r"liefern kann", t), (
        "BL-372: Das Ausschlusskriterium kennt die Gattung nicht")
    assert "Kit-BL-372" in t


KOPF = "# Beutebuch\n\n## Funde\n\n"

FELDFALL = """### HM-7 — Der Joblauf am Zielsystem

- **Angreifer**: Marv
- **Schweregrad**: mittel
- **Status**: an Frank übergeben
- **Reproschritte**:
  1. Den Workflow mit einer leeren Eingangsdatei starten.
- **Erwartung**: Der Job endet mit einer Fehlermeldung.
- **Realität**: Ohne Joblog nicht zu sagen.
- **Reproducer-Test**: `tests/test_hm7_leere_eingabe.py` (nicht angelegt; Entscheid des Stakeholders nötig)
"""


def _lint(tmp_path, block, *hm):
    buch = tmp_path / "beutebuch.md"
    buch.write_text(KOPF + block, encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(BEUTEBUCH_PY), "--pfad", str(buch), "lint", *hm],
        capture_output=True, text=True, encoding="utf-8", errors="replace")


@pytest.mark.parametrize("hm", [("HM-7",), ()], ids=["mit-nummer", "alle"])
def test_der_feldfall_bekommt_den_hinweis(tmp_path, hm):
    """Ueber denselben Weg wie in der Fix-Phase: `lint HM-7` vor Franks
    bezahltem Aufruf, `lint` ohne Nummer nach jedem Sweep. Vorher: Exit 0,
    kein Wort (bei der Triage nachgestellt)."""
    r = _lint(tmp_path, FELDFALL, *hm)
    assert r.returncode == 0, (
        f"ein Hinweis sperrt nicht — Exit {r.returncode}: {r.stderr}")
    assert "Kit-BL-372" in r.stderr, r.stderr
    assert "[HM-7]" in r.stderr and "Entscheid" in r.stderr, r.stderr


def test_die_stand_zeile_zaehlt_auch():
    block = FELDFALL.replace(
        " (nicht angelegt; Entscheid des Stakeholders nötig)", "").replace(
        "- **Status**: an Frank übergeben",
        "- **Status**: an Frank übergeben\n"
        "- **Stand**: 2026-11-19 — der Fix braucht eine Probe am Zielsystem")
    assert any("Kit-BL-372" in h for h in beutebuch.hinweise_text(block))


@pytest.mark.parametrize("status", ["offen", "an Mensch eskaliert",
                                    "erledigt (Frank-Fix, abc1234)"])
def test_nicht_an_frank_uebergeben_kein_hinweis(status):
    """Der Hinweis gilt der Uebergabe an Frank. Steht der Fund auf `offen`,
    hat der Finder genau das getan, was das Kriterium verlangt."""
    block = FELDFALL.replace("an Frank übergeben", status)
    assert not any("Kit-BL-372" in h for h in beutebuch.hinweise_text(block))


@pytest.mark.parametrize("zeile", [
    "`tests/test_hm7_probe_entscheidung.py`",
    "`tests/test_hm7_leere_eingabe.py` (Gegenprobe: ohne Fix rot)",
], ids=["name-in-backticks", "gegenprobe"])
def test_ein_name_und_die_gegenprobe_sind_kein_ruf_nach_dem_menschen(zeile):
    """Ein Pfad in Backticks ist ein Name, kein Wort; die Gegenprobe ist
    Franks eigene Arbeit. Beide duerfen den Hinweis nicht ausloesen — ein
    Hinweis, der regelkonforme Bloecke trifft, erzieht zum Ueberlesen
    (dieselbe Lehre wie BL-373)."""
    block = re.sub(r"(- \*\*Reproducer-Test\*\*: ).*", lambda m: m.group(1) + zeile,
                   FELDFALL)
    assert not any("Kit-BL-372" in h for h in beutebuch.hinweise_text(block))


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
