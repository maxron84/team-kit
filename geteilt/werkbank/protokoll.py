"""Protokoll der Werkbank: eine JSON-Zeile je Auftrag in <notizen>/protokoll.jsonl."""

import json
from datetime import datetime
from pathlib import Path

import meldung
import strom

DATEINAME = "protokoll.jsonl"

FELDER = (
    "zeit", "quelle", "art", "modell", "ergebnis", "grund", "exit", "sekunden",
    "laden_s", "einlesen_s", "erzeugen_s", "prompt_token", "ausgabe_token", "denk_token",
    "versuch", "commit", "karte_wh", "karte_s", "prozessor_wh",
)
ERGEBNISSE = ("ok", "abgelehnt", "fehler")
# Kit-BL-425: die Stufe der Zeile auf dem Bildschirm. Ein gescheiterter Versuch heißt ERROR, auch wenn ein
# weiterer folgt; die Zeile nennt den Versuch.
STUFE_NACH_ERGEBNIS = {"ok": "INFO", "abgelehnt": "WARNING", "fehler": "ERROR"}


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
    if "karte_wh" not in werte:  # Welle S91 (Kit-BL-422): der Strom seit der letzten Zeile dieses Laufs
        werte.update(strom.abholen(werte.get("quelle"))._asdict())
    eintrag = zeile(**werte)
    ordner = Path(notizordner)
    ordner.mkdir(parents=True, exist_ok=True)
    with open(ordner / DATEINAME, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(eintrag, ensure_ascii=False) + "\n")
    meldung.melde(STUFE_NACH_ERGEBNIS[eintrag["ergebnis"]], eintrag.get("art") or "werkbank", lesbar(eintrag))
    return eintrag


def lesbar(eintrag):
    """Ein Eintrag als Zeile für den Bildschirm (Kit-BL-425): Schritt (was in der Quelle hinter # steht, sonst der
    Dateiname), Versuch, Ergebnis, Exit, Sekunden, Token, Modell, Commit, zuletzt der Grund."""
    quelle = str(eintrag.get("quelle") or "")
    schritt = quelle.rsplit("#", 1)[1] if "#" in quelle else (Path(quelle).name or quelle or "-")
    if eintrag.get("versuch"):
        schritt += f", Versuch {eintrag['versuch']}"
    text = f"{schritt}: {eintrag.get('ergebnis')}"
    if eintrag.get("exit") not in (None, 0):
        text += f" (Exit {eintrag['exit']})"
    zahlen = []
    if isinstance(eintrag.get("sekunden"), (int, float)):
        zahlen.append(f"{eintrag['sekunden']:.0f} s")
    if eintrag.get("ausgabe_token"):
        token = f"{eintrag['ausgabe_token']} Token"
        if eintrag.get("denk_token"):
            token += f" (davon {eintrag['denk_token']} Denken)"
        zahlen.append(token)
    if eintrag.get("prompt_token"):
        zahlen.append(f"Prompt {eintrag['prompt_token']} Token")
    if eintrag.get("modell"):
        zahlen.append(str(eintrag["modell"]))
    if eintrag.get("commit"):
        zahlen.append(f"Commit {eintrag['commit']}")
    if zahlen:
        text += ", " + ", ".join(zahlen)
    if eintrag.get("grund"):
        text += f" — {eintrag['grund']}"
    return text


def lies(notizordner):
    pfad = Path(notizordner) / DATEINAME
    if not pfad.exists():
        return []
    return [json.loads(z) for z in pfad.read_text(encoding="utf-8").split("\n") if z.strip()]
