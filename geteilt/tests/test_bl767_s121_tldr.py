"""Welle S121 (Kit-BL-767): „TL;DR“ heißt die kurze Fassung, im local kit und im Kit mit Claude Code.

DER ANLASS
    Der Owner am 2026-12-30: „"Kurz und für Dummies" soll komplett raus aus dem Wording, ab sofort tritt "TL;DR" an
    dessen Stelle, sowohl für lokal als auch für cloud.“ Die Worte standen im Briefing des Beraters und im Howto; das
    Kit mit Claude Code hatte dafür gar keine Regel.

GRENZE
    CHANGELOG, Backlog, Archiv und Übergabe erzählen, was war, und dürfen die alten Worte nennen.
"""
import re
from pathlib import Path

import pytest

KIT = Path(__file__).resolve().parents[2]
pytestmark = pytest.mark.skipif(not (KIT / "bootstrap" / "CLAUDE.md.vorlage").is_file(), reason="nur im Kit")


def _glatt(pfad):
    return " ".join(re.sub(r"(?m)^> ?", "", pfad.read_text(encoding="utf-8", errors="replace")).split())


def test_die_alten_worte_stehen_in_nichts_was_ein_mensch_liest():
    dateien = [KIT / "README.md"]
    for ordner in ("bootstrap", "geteilt/prompts", "geteilt/werkbank", "geteilt/tools", "bash", "pwsh", "doku"):
        dateien += [p for p in (KIT / ordner).rglob("*")
                    if p.is_file() and not {"tests", "__pycache__"} & set(p.relative_to(KIT).parts)]
    assert len(dateien) > 100, "Hat das Kit andere Ordner?"
    assert not [str(p.relative_to(KIT)) for p in dateien if re.search(r"(?i)für dummies", _glatt(p))]


@pytest.mark.parametrize("pfad, satz", [
    ("bootstrap/consultant.md", "beginnt mit **TL;DR** (höchstens fünf Zeilen, auch die Frage steht darin), darunter "
                                "kommt **Ausführlich**"),
    ("bootstrap/CLAUDE.md.vorlage", "steht zuerst **TL;DR** (höchstens fünf Zeilen, ohne Fachkürzel), darunter "
                                    "**Ausführlich**"),
    ("doku/howto-lokal-mit-cline.md", "oben „TL;DR“, das Wichtigste in wenigen Zeilen, darunter „Ausführlich“")])
def test_local_kit_cloud_und_howto_sagen_dasselbe(pfad, satz):
    assert satz in _glatt(KIT / pfad), pfad
