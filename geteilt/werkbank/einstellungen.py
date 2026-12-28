# Bahn: beide | Gegenstueck: keines (Teil der Werkbank)
"""Einstellungen der Werkbank auf diesem Rechner (Skizze H, Welle S30, Kit-BL-455): welcher Hoster unter welcher
Adresse mit welchem Schlüssel, welches Modell und welcher Turbo mit welchem Fenster.

WARUM
    Der Owner am 2026-12-13, mitten in Kaskade 3: „Ich brauche noch ein Feature, per Befehl die Werkbank zu
    konfigurieren, jederzeit, oder die Credentials wie URI, Key, Modell usw passen sich automatisch an derer in Cline
    an.“ Bis dahin kam die Adresse aus WERKBANK_URL, Modelle und Fenster standen fest im Code, und einen Schlüssel
    für den lokalen Server gab es nicht. Cline zeigt auf den Vermittler des Beraters, nicht auf das Modell: Aus Cline
    übernimmt `werkbank.py einstellen --aus-cline` darum nur Modell und Fenster, und nur auf Befehl, denn kein Weg
    wechselt von selbst. OpenRouter bleibt, wie es ist (Schlüssel aus OPENROUTER_API_KEY, Modell aus werkbank.toml).

WIE
    Eine Datei je Rechner, nie im Repo: <WERKBANK_HEIM>/einstellungen.toml (Vorgabe ~/.werkbank/), oder die Datei aus
    WERKBANK_EINSTELLUNGEN. Sie trägt nur, was gesetzt ist; alles andere ist die Vorgabe. Geschrieben wird sie nur
    von `werkbank.py einstellen`, in einem Zug und nur für den Besitzer lesbar, denn der Schlüssel steht darin; er
    steht in keiner Ausgabe und nie auf der Kommandozeile. Gelesen wird sie einmal je Aufruf der Werkbank (geltend);
    WERKBANK_URL geht der Adresse vor. Ohne eigenen Turbo ist der Turbo das Modell. Mit LM Studio als Hoster lädt
    die Werkbank über lms auf diesem Rechner, die Adresse liegt dann hier; mit vLLM lädt sie nichts, der Server hält
    das Modell bereit. Ist die Datei nicht in Ordnung, gelten die Vorgaben, und jedes Verb außer einstellen endet mit
    Exit 3 und dem Grund (werkbank.py).
"""

import json
import os
import tomllib
import urllib.parse
from pathlib import Path

DATEI = "einstellungen.toml"
VORGABE = {
    "hoster": "lmstudio",
    "adresse": "http://127.0.0.1:1234",
    "schluessel": "",
    "modell": "lokal/qwen3.8-27b-gsq-rco-72k",
    "fenster": 73728,
    "turbo": "lokal/qwen3.8-27b-gsq-rco-44k-turbo",
    "turbo_fenster": 45056,
    "grundlast": 40,  # Welle S97 (Kit-BL-695): Watt für Mainboard, Speicher, Platten und Lüfter, für die Stromkosten
}
NAMEN = tuple(VORGABE)
ZAHLEN = ("fenster", "turbo_fenster", "grundlast")
HOSTER = {"lmstudio": "LM Studio", "vllm": "vLLM"}
FENSTER_MIN = 4096
FENSTER_MAX = 1048576
GRUNDLAST_MAX = 1000
HIER = {"127.0.0.1", "localhost", "::1"}
KOPF = ("# Werkbank auf diesem Rechner (Kit-BL-455). Zeigen und ändern: werkbank.py einstellen; der Schlüssel steht\n"
        "# hier, darum nur für dich lesbar und nie im Repo.\n")
_GELTEND = None


class EinstellungFalsch(Exception):
    """Die Datei oder ein Wert passt nicht (Exit 3); der Text nennt den Grund."""


def pfad():
    """Die Datei: WERKBANK_EINSTELLUNGEN, sonst <WERKBANK_HEIM oder ~/.werkbank>/einstellungen.toml."""
    gesetzt = os.environ.get("WERKBANK_EINSTELLUNGEN")
    if gesetzt:
        return Path(gesetzt)
    heim = os.environ.get("WERKBANK_HEIM")
    return (Path(heim) if heim else Path.home() / ".werkbank") / DATEI


def _adresse(text):
    """http(s)://Rechner[:Port], ein /v1 oder / am Ende fällt weg; sonst EinstellungFalsch."""
    try:
        ort = urllib.parse.urlsplit(text.strip())
        port = ort.port
    except ValueError:
        port, ort = None, None
    if (ort is None or ort.scheme not in ("http", "https") or not ort.hostname or ort.query or ort.fragment
            or ort.username or ort.password or ort.path.rstrip("/") not in ("", "/v1")):
        raise EinstellungFalsch(f"adresse {text.strip()!r}: erwartet etwa http://127.0.0.1:1234")
    rechner = f"[{ort.hostname}]" if ":" in ort.hostname else ort.hostname
    return f"{ort.scheme}://{rechner}" + (f":{port}" if port else "")


def wert(name, roh):
    """Prüft einen Wert und bringt ihn in Form; wirft EinstellungFalsch mit dem Grund."""
    if name not in VORGABE:
        raise EinstellungFalsch(f"unbekannte Einstellung {name}; es gibt {', '.join(NAMEN)}")
    if name in ZAHLEN:
        if isinstance(roh, bool):
            raise EinstellungFalsch(f"{name}: eine ganze Zahl, etwa {VORGABE[name]}")
        try:
            zahl = int(str(roh).strip())
        except ValueError:
            raise EinstellungFalsch(f"{name} {roh!r}: eine ganze Zahl, etwa {VORGABE[name]}") from None
        von, bis = (0, GRUNDLAST_MAX) if name == "grundlast" else (FENSTER_MIN, FENSTER_MAX)
        if not von <= zahl <= bis:
            raise EinstellungFalsch(f"{name} {zahl}: zwischen {von} und {bis}")
        return zahl
    if not isinstance(roh, str):
        raise EinstellungFalsch(f"{name}: ein Text, etwa {VORGABE[name] or 'ohne'}")
    text = roh.strip()
    if name == "hoster":
        if text not in HOSTER:
            raise EinstellungFalsch(f"hoster {text!r}: {' oder '.join(HOSTER)}")
        return text
    if name == "adresse":
        return _adresse(text)
    if not text or any(z.isspace() or ord(z) < 32 for z in text):
        raise EinstellungFalsch(f"{name}: ohne Leerzeichen und nicht leer" if name != "schluessel"
                                else "schluessel: ohne Leerzeichen und nicht leer")
    return text


def wirksam(gesetzt):
    """Die Werte, die gelten: die Vorgabe, darüber die gesetzten; ohne eigenen Turbo ist der Turbo das Modell. Prüft,
    was nur zusammen gilt: Mit LM Studio liegt die Adresse auf diesem Rechner (lms steuert nur das LM Studio hier),
    und ist der Turbo das Modell, ist es auch sein Fenster. Wirft EinstellungFalsch."""
    werte = dict(VORGABE, **gesetzt)
    if "modell" in gesetzt and "turbo" not in gesetzt:
        werte["turbo"] = werte["modell"]
    if werte["turbo"] == werte["modell"] and "turbo_fenster" not in gesetzt:
        werte["turbo_fenster"] = werte["fenster"]
    if werte["hoster"] == "lmstudio" and urllib.parse.urlsplit(werte["adresse"]).hostname not in HIER:
        raise EinstellungFalsch(f"adresse {werte['adresse']}: Mit LM Studio als Hoster liegt die Adresse auf diesem "
                                "Rechner (127.0.0.1 oder localhost), denn die Werkbank lädt über lms hier; ein "
                                "Server anderswo: hoster=vllm")
    if werte["turbo"] == werte["modell"] and werte["turbo_fenster"] != werte["fenster"]:
        raise EinstellungFalsch(f"turbo ist dasselbe Modell wie modell ({werte['modell']}), also auch dasselbe "
                                f"Fenster: turbo_fenster {werte['turbo_fenster']}, fenster {werte['fenster']}")
    return werte


def lesen(datei=None):
    """Die gesetzten Werte der Datei, geprüft; ohne Datei {}. Wirft EinstellungFalsch."""
    p = Path(datei) if datei else pfad()
    try:
        roh = p.read_bytes()
    except FileNotFoundError:
        return {}
    except OSError as fehler:
        raise EinstellungFalsch(f"{p} nicht lesbar: {fehler.strerror or fehler}") from None
    try:
        daten = tomllib.loads(roh.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as fehler:
        raise EinstellungFalsch(f"{p} ist kein TOML: {fehler}") from None
    gesetzt = {}
    for name, roh_wert in daten.items():
        if name not in VORGABE:
            raise EinstellungFalsch(f"{p}: unbekannte Einstellung {name}; es gibt {', '.join(NAMEN)}")
        if name in ZAHLEN and (not isinstance(roh_wert, int) or isinstance(roh_wert, bool)):
            raise EinstellungFalsch(f"{p}: {name} ist keine ganze Zahl")
        gesetzt[name] = wert(name, roh_wert)
    return gesetzt


def geltend():
    """(Werte, Grund) dieses Aufrufs, einmal gelesen: die Werte, die gelten, und None; ist die Datei nicht in Ordnung,
    die Vorgabe und der Grund. Wirft nie: modellwahl und lmsteuerung lesen so beim Import, werkbank.py nennt den
    Grund (Exit 3)."""
    global _GELTEND
    if _GELTEND is None:
        try:
            _GELTEND = (wirksam(lesen()), None)
        except EinstellungFalsch as fehler:
            _GELTEND = (dict(VORGABE), f"Einstellungen der Werkbank nicht in Ordnung: {fehler}")
    return _GELTEND


def schreiben(gesetzt, datei=None):
    """Schreibt die gesetzten Werte in einem Zug, nur für den Besitzer lesbar; ohne Werte fällt die Datei weg."""
    p = Path(datei) if datei else pfad()
    if not gesetzt:
        p.unlink(missing_ok=True)
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    zeilen = [f"{n} = {gesetzt[n] if isinstance(gesetzt[n], int) else json.dumps(gesetzt[n], ensure_ascii=False)}"
              for n in NAMEN if n in gesetzt]
    neu = p.with_name(p.name + ".neu")
    deskriptor = os.open(neu, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(deskriptor, "w", encoding="utf-8", newline="\n") as strom:
        strom.write(KOPF + "\n".join(zeilen) + "\n")
    os.chmod(neu, 0o600)
    os.replace(neu, p)


def setzen(zuweisungen, schluessel_lesen=None, datei=None):
    """Wendet die Zuweisungen an und schreibt: name=wert setzt, name= nimmt die Vorgabe, schluessel ohne = liest den
    Schlüssel mit schluessel_lesen (nie von der Kommandozeile). Prüft das Ganze vor dem Schreiben. Liefert die
    gesetzten Werte; wirft EinstellungFalsch, dann bleibt die Datei, wie sie war."""
    gesetzt = lesen(datei)
    for zuweisung in zuweisungen:
        name, gleich, roh = zuweisung.partition("=")
        name = name.strip().replace("-", "_")
        if name not in VORGABE:
            raise EinstellungFalsch(f"unbekannte Einstellung {name or zuweisung!r}; es gibt {', '.join(NAMEN)}")
        if name == "schluessel" and gleich and roh.strip():
            raise EinstellungFalsch("den Schlüssel nie auf der Kommandozeile (er stünde im Verlauf der Shell): "
                                    "werkbank.py einstellen schluessel fragt ihn ab und zeigt ihn nicht")
        if not gleich:
            if name != "schluessel" or schluessel_lesen is None:
                raise EinstellungFalsch(f"{name}: als {name}=<Wert>; {name}= nimmt die Vorgabe")
            roh = schluessel_lesen()
            if not roh.strip():
                raise EinstellungFalsch("kein Schlüssel eingegeben; nichts geändert")
        if roh.strip():
            gesetzt[name] = wert(name, roh)
        else:
            gesetzt.pop(name, None)
    wirksam(gesetzt)
    schreiben(gesetzt, datei)
    return gesetzt


def anzeige(gesetzt, datei=None, umgebung=None):
    """Die Zeilen für werkbank.py einstellen: je Einstellung der Wert, der gilt, und woher; den Schlüssel nie."""
    umgebung = os.environ if umgebung is None else umgebung
    werte = wirksam(gesetzt)
    zeilen = [f"Werkbank auf diesem Rechner ({Path(datei) if datei else pfad()}):"]
    for name in NAMEN:
        text, woher = str(werte[name]), "Vorgabe"
        if name == "schluessel":
            text, woher = ("gesetzt (wird nie gezeigt)" if werte[name] else "keiner"), ""
        elif name == "adresse" and umgebung.get("WERKBANK_URL"):
            text, woher = umgebung["WERKBANK_URL"], "aus WERKBANK_URL, geht vor"
        elif name in gesetzt:
            woher = "gesetzt"
        elif name == "turbo" and "modell" in gesetzt:
            woher = "wie modell"
        elif name == "turbo_fenster" and werte["turbo"] == werte["modell"]:
            woher = "wie fenster"
        zeilen.append(f"  {name:<14} {text}" + (f"  ({woher})" if woher else ""))
    return zeilen
