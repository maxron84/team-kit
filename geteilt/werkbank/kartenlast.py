"""Last auf der Grafikkarte (K27, BL-35): das lokale Modell mit einem Auftrag über ANTEIL_AUFTRAG seines Fensters,
eine Anfrage nach der anderen. Jede Anfrage beginnt mit einer eigenen Kopfzeile, damit LM Studio den Auftrag ganz
neu einliest."""
import time

import bauauftrag
import lmrest
import lmsteuerung

ANTEIL_AUFTRAG = 0.6
ANTWORT_TOKEN = 1024  # K28: mit dem Einlesen bleibt jede Anfrage unter einer Minute (72K: rund 24 s + 26 s)
ZEILE = "Zeile {k:05d}: Die Werkbank prüft die Karte unter Last, Satz für Satz, ohne Pause.\n"
FRAGE = "\nAufgabe: Schreibe die Zahlen von 1 bis 20 als Wörter, je Zeile eine. Sonst nichts.\n"


def auftrag_text(modell, nummer):
    """Der Auftrag der Anfrage nummer: eine Kopfzeile mit nummer und Uhrzeit, so viele Zeilen ZEILE, wie in
    ANTEIL_AUFTRAG des Fensters von modell passen (geschätzt wie bauauftrag.schaetze), dann FRAGE."""
    kopf = f"Anfrage {nummer}, {time.time():.3f}\n"
    platz = (int(lmsteuerung.FENSTER[modell] * ANTEIL_AUFTRAG * bauauftrag.BYTE_JE_TOKEN_CODE)
             - len((kopf + FRAGE).encode("utf-8")))
    laenge = len(ZEILE.format(k=0).encode("utf-8"))
    return kopf + "".join(ZEILE.format(k=k) for k in range(max(0, platz // laenge))) + FRAGE


def anfragen(url, modell, sekunden, nummer=0, halt=None):
    """Schickt Aufträge an modell, solange die nächste Anfrage, so lang wie die letzte, vor dem Ende der sekunden
    fertig wäre (die erste immer) und halt, ein threading.Event, nicht gesetzt ist. Liefert je Anfrage ein dict:
    modell, von und bis (time.monotonic), prompt_token, ausgabe_token, einlesen_s und erzeugen_s (None ohne
    Ergebnis), unbrauchbar und fehler (Text oder None). Eine unbrauchbare Antwort mit Ergebnis steht unter
    unbrauchbar, eine ohne Ergebnis und ein Server, der nicht erreichbar ist, unter fehler; nach einem Fehler endet
    die Reihe."""
    ende = time.monotonic() + sekunden
    liste = []
    while not (halt is not None and halt.is_set()):
        if liste and time.monotonic() + (liste[-1]["bis"] - liste[-1]["von"]) > ende:
            break
        nummer += 1
        eintrag = {"modell": modell, "von": time.monotonic(), "unbrauchbar": None, "fehler": None}
        erg = None
        try:
            erg = lmrest.auftrag(url, modell, auftrag_text(modell, nummer), max_tokens=ANTWORT_TOKEN)
        except lmrest.AntwortUnbrauchbar as grund:
            if grund.ergebnis is None:
                eintrag["fehler"] = str(grund)
            else:
                erg = grund.ergebnis
                eintrag["unbrauchbar"] = str(grund)
        except lmrest.ServerNichtErreichbar as grund:
            eintrag["fehler"] = str(grund)
        eintrag["bis"] = time.monotonic()
        for name in ("prompt_token", "ausgabe_token", "einlesen_s", "erzeugen_s"):
            eintrag[name] = getattr(erg, name, None)
        liste.append(eintrag)
        if eintrag["fehler"]:
            break
    return liste


def karte(url, sitzung, sekunden, modelle, halt=None):
    """Die Kartenphase: die Zeit gleich auf modelle verteilt, je Modell erst sitzung.modell (die Ladezeit zählt zur
    Zeit des Modells), dann anfragen. Ein LmStudioFehler beim Laden oder ein Fehler in anfragen endet die Phase.
    Liefert (Anfragen, Ladezeiten je Modell als dict, Fehler als Liste von Text)."""
    ende = time.monotonic() + sekunden
    liste, laden, fehler = [], {}, []
    for i, modell in enumerate(modelle):
        try:
            laden[modell] = sitzung.modell(modell)
        except lmsteuerung.LmStudioFehler as grund:
            fehler.append(f"{modell}: {grund}")
            break
        liste += anfragen(url, modell, (ende - time.monotonic()) / (len(modelle) - i), len(liste), halt)
        if liste and liste[-1]["fehler"]:
            break
    return liste, laden, fehler
