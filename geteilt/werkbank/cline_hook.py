#!/usr/bin/env python3
"""Hook des local kit für Cline (Skizze H, Welle S26, Kit-BL-446): Läuft der Berater nicht, hält Cline die Nachricht
an und nennt den Befehl, der ihn startet. Der Hook startet selbst nichts.

WARUM
    Vergisst der Mensch den Berater, schickt Cline seine Nachricht an 127.0.0.1:1235, und dort lauscht niemand; Cline
    meldet dann nur einen Fehler der Verbindung. Der Owner fragte am 2026-12-13: „Wenn ich den Consultant in Cline
    anschreibe, können wir den command "python3 team/werkbank/werkbank.py consultant" automatisch starten falls ich ihn
    vergesse?“ Ein Start durch den Hook hätte den Berater aus seinem Terminal geholt. Der Owner: „Negativ, das
    Terminalerlebnis soll bleiben wie es ist, nur die hook als Komfort.“ Gewählt hat er „B“: Der Hook startet
    nichts, er hält die Nachricht an und nennt den Befehl.

WIE
    Cline 4.1.28 ruft unter Linux jede ausführbare Datei .clinerules/hooks/<Ereignis> des Projekts, schreibt die Daten
    des Ereignisses als JSON auf stdin, schließt stdin und liest von stdout ein JSON-Objekt mit cancel,
    contextModification und errorMessage: cancel hält an. Den Grund in errorMessage zeigt Cline 4.1.28 nicht,
    nur „Aborted“ in der Zeile „Hook: TaskStart“ (im Feld gesehen, 2026-12-13); darum sagt das Howto, was das
    heißt (Wahl des Owners: „A“). Nach 30 Sekunden bricht Cline einen Hook ab, und ein Hook, der scheitert,
    hält nichts an. install --lokal legt diese
    Datei dreimal dorthin, als TaskStart, TaskResume und UserPromptSubmit, auch das Update. Unter Windows erwartet
    Cline <Ereignis>.ps1; die legt die pwsh-Bahn noch nicht an (die Werkbank kann dort noch kein pwsh, Kit-BL-387).

    WERKBANK_BERATER_PORT setzt einen anderen Port (für die Tests); sonst gilt 1235 wie consultant.PORT.
"""
import json
import os
import socket
import sys

PORT = 1235
BEFEHL = "python3 team/werkbank/werkbank.py consultant"
MELDUNG = f"Der Berater läuft nicht. Starte ihn mit {BEFEHL}, dann schick die Nachricht noch einmal."


def berater_laeuft(port):
    """Nimmt auf 127.0.0.1:port jemand eine Verbindung an? Wie lmsteuerung.berater_laeuft (Welle S22)."""
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.5):
            return True
    except OSError:
        return False


def antwort(laeuft):
    """Die Antwort an Cline: weiter, oder anhalten mit MELDUNG."""
    return {"cancel": not laeuft, "contextModification": "", "errorMessage": "" if laeuft else MELDUNG}


def main():
    sys.stdin.read()  # die Daten des Ereignisses: ganz lesen, Cline schließt stdin danach
    port = int(os.environ.get("WERKBANK_BERATER_PORT") or PORT)
    print(json.dumps(antwort(berater_laeuft(port)), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
