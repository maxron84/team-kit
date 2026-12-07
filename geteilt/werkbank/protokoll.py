"""Protokoll der Werkbank: eine JSON-Zeile je Auftrag in <notizen>/protokoll.jsonl."""

import json
from datetime import datetime
from pathlib import Path

DATEINAME = "protokoll.jsonl"

FELDER = (
    "zeit", "quelle", "art", "modell", "ergebnis", "grund", "exit", "sekunden",
    "laden_s", "einlesen_s", "erzeugen_s", "prompt_token", "ausgabe_token", "denk_token",
    "versuch", "commit",
)
ERGEBNISSE = ("ok", "abgelehnt", "fehler")


def zeile(**werte):
    unbekannt = set(werte) - set(FELDER)
    if unbekannt:
        raise ValueError(f"unbekannte Protokollfelder: {sorted(unbekannt)}")
    if werte.get("ergebnis") not in ERGEBNISSE:
        raise ValueError(f"ergebnis muss eines von {ERGEBNISSE} sein")
    werte.setdefault("zeit", datetime.now().astimezone().isoformat(timespec="seconds"))
    return {feld: werte.get(feld) for feld in FELDER}


def anhaengen(notizordner, **werte):
    if isinstance(werte.get("modell"), str) and not werte["modell"].startswith("openrouter/"):
        import openrouter  # erst hier: protokoll bleibt ohne Abhängigkeit beim Laden
        if openrouter.an():  # mit dem Schalter antwortet OpenRouter, nicht das lokale Modell (Owner 2026-11-20)
            werte["modell"] = openrouter.name(werte["modell"])
    eintrag = zeile(**werte)
    ordner = Path(notizordner)
    ordner.mkdir(parents=True, exist_ok=True)
    with open(ordner / DATEINAME, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(eintrag, ensure_ascii=False) + "\n")
    return eintrag


def lies(notizordner):
    pfad = Path(notizordner) / DATEINAME
    if not pfad.exists():
        return []
    return [json.loads(z) for z in pfad.read_text(encoding="utf-8").split("\n") if z.strip()]
