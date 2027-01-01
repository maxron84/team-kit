#!/usr/bin/env python3
"""BL-440 und BL-441 (Skizze H, Welle S23): Das Howto bekommt eine Übersicht, der Berater eine Form für seine Antworten.

WAS DER OWNER SAGTE (2026-12-13)
    „Außerdem brauche ich das Howto erweitert, ich blicke so langsam nicht mehr ganz durch. Verstehst du mich?“
    „Und der Consultant soll formatierte und klar strukturierte, leserliche Antworten und Vorschläge liefern.“
    „Er soll ohne meine Anweisung einmal ausführlich und einmal "kurz und for dummies" antworten, sobald die Antworten
    komplex werden, ab einem gewissen Wert.“

DER WEG
    Das Howto beginnt mit „Auf einen Blick“: wer was macht, drei Regeln, der Kreislauf einer Kaskade mit dem Zustand
    des Beraters je Schritt und die Exit-Zahlen mit dem, was du dann tust. Das Briefing des Beraters verlangt
    gegliederte Antworten und ab einer Schwelle zwei Fassungen, ohne dass der Mensch fragt; die Schwelle ist zählbar.
    Die Tabelle der Exit-Zahlen im Howto folgt dem Kopf von architekt.sh, damit sie nicht auseinanderlaufen.
"""
import re

import pytest

from conftest import REPO_ROOT

BRIEFING = REPO_ROOT / "bootstrap" / "consultant.md"
HOWTO = REPO_ROOT / "doku" / "howto-lokal-mit-cline.md"
ARCHITEKT = REPO_ROOT / "bash" / "entry" / "architekt.sh"


def _lies(pfad):
    if not pfad.is_file():
        pytest.skip(f"{pfad.name} liegt hier nicht (eine Installation trägt die Quellen des Kits nicht)")
    return pfad.read_text(encoding="utf-8")


def _regel(text, anfang):
    """Der Punkt der Liste unter „So antwortest du“, der mit anfang beginnt, bis zum nächsten Punkt."""
    rest = text[text.index(anfang):]
    return rest[:rest.index("\n- ", 1)] if "\n- " in rest[1:] else rest


def test_das_briefing_verlangt_gegliederte_antworten():
    regel = " ".join(_regel(_lies(BRIEFING), "- Gegliedert und leserlich:").split())
    for teil in ("fette Überschriften", "Listen statt langer Absätze", "Tabelle", "jeder Befehl im Codeblock"):
        assert teil in regel, regel


def test_jede_nachricht_beginnt_mit_der_kurzen_fassung():
    regel = " ".join(_regel(_lies(BRIEFING), "- Jede Nachricht an ihn beginnt mit **TL;DR**").split())
    kurz, lang = (regel.index(t) for t in ("**TL;DR**", "**Ausführlich**"))
    assert kurz < lang, regel
    # Von Welle S101 (Kit-BL-710) bis S130 nur für Erklärungen. Seit S131 (Kit-BL-804) auch für Fragen: Viermal schrieb
    # der Owner nur „TL;DR“, jedes Mal nach einer langen Frage. Die Vorlagen des Kits gibt der Berater wörtlich weiter
    for teil in ("auch die Frage steht darin", "was ganz in fünf Zeilen passt, und eine Vorlage des Kits."):
        assert teil in regel, regel


def test_das_howto_beginnt_mit_der_uebersicht():
    text = _lies(HOWTO)
    assert text.index("## Auf einen Blick") < text.index("## 0. Einmal je Maschine")
    uebersicht = text[text.index("## Auf einen Blick"):text.index("## 0. Einmal je Maschine")]
    for teil in ("**Wer was macht**", "**Drei Regeln, die immer gelten**", "**Der Kreislauf einer Kaskade**",
                 "**Was die Exit-Zahl sagt**", "**Wie der Berater antwortet.**", "Strg+C"):
        assert teil in uebersicht, teil


def test_die_exit_zahlen_im_howto_sind_die_des_architekten():
    """Jede Zahl aus dem Kopf von architekt.sh steht in der Tabelle des Howtos, und keine andere."""
    zeilen = _lies(ARCHITEKT).splitlines()
    i = next(k for k, z in enumerate(zeilen) if z.startswith("# Exit:"))
    block = [zeilen[i]]
    for z in zeilen[i + 1:]:
        if not z.startswith("#  "):
            break
        block.append(z)
    erwartet = set(re.findall(r"\b(\d+) = ", " ".join(block)))
    assert {"0", "42", "46", "47"} <= erwartet, block
    text = _lies(HOWTO)
    tabelle = text[text.index("**Was die Exit-Zahl sagt**"):]
    tabelle = tabelle[:tabelle.index("\n\n", tabelle.index("| Exit |"))]
    assert set(re.findall(r"^\| (\d+) \|", tabelle, re.M)) == erwartet, tabelle
