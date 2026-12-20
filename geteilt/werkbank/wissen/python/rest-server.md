# REST-Schnittstelle anbieten

## Regel

- Nur die Standardbibliothek (`http.server`, `json`); ein Paket wie Flask nur, wenn der Auftrag es nennt.
- Der Server hört auf `127.0.0.1`, nie auf allen Adressen; den Port nennt `WERKZEUG_PORT`, gelesen beim Start.
- Die Logik ist eine Funktion ohne HTTP, `antwort(...)` gibt `(status, objekt)` zurück. Der Handler liest nur die
  Anfrage, ruft sie und schreibt die Antwort; die Tests rufen `antwort` direkt.
- Jede Antwort ist JSON mit `Content-Type: application/json; charset=utf-8` und `Content-Length`. Ein Fehler ist
  `{"fehler": "<Text>"}` mit seinem Status: 400 bei kaputtem JSON oder fehlendem Feld, 404 bei unbekanntem Pfad.
- Ein Test mit echtem Server startet ihn auf Port 0 (ein freier) in einem Thread und beendet ihn mit `shutdown()`;
  `with` schließt ihn.

## Beispiel

```python
"""api: die Buchungen als JSON über HTTP."""
import json
import os
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

VORGABE_PORT = 8000


def antwort(buchungen, methode, pfad, rumpf=None):
    """(Status, Objekt) zu einer Anfrage: GET /buchungen listet, POST /buchungen legt eine an."""
    if pfad != "/buchungen":
        return HTTPStatus.NOT_FOUND, {"fehler": f"unbekannter Pfad {pfad}"}
    if methode == "GET":
        return HTTPStatus.OK, {"buchungen": buchungen}
    if not isinstance(rumpf, dict) or not isinstance(rumpf.get("cent"), int):
        return HTTPStatus.BAD_REQUEST, {"fehler": "cent fehlt oder ist keine ganze Zahl"}
    buchungen.append({"cent": rumpf["cent"]})
    return HTTPStatus.CREATED, buchungen[-1]


class Handler(BaseHTTPRequestHandler):
    """Liest die Anfrage, ruft antwort und schreibt das Ergebnis als JSON."""

    def do_GET(self):
        self.antworten(None)

    def do_POST(self):
        try:
            rumpf = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"null")
        except ValueError:
            self.senden(HTTPStatus.BAD_REQUEST, {"fehler": "der Rumpf ist kein JSON"})
            return
        self.antworten(rumpf)

    def antworten(self, rumpf):
        self.senden(*antwort(self.server.buchungen, self.command, urlsplit(self.path).path, rumpf))

    def senden(self, status, objekt):
        daten = json.dumps(objekt, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(daten)))
        self.end_headers()
        self.wfile.write(daten)


def starten(port=None):
    """Der Server auf 127.0.0.1; ohne port der aus WERKZEUG_PORT, 0 nimmt einen freien."""
    if port is None:
        port = int(os.environ.get("WERKZEUG_PORT") or VORGABE_PORT)
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.buchungen = []
    return server


def main(argv=None):
    """Der Einstieg: bedient Anfragen bis Strg+C. Exit 0."""
    with starten() as server:
        print(f"api: http://127.0.0.1:{server.server_port}/buchungen")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

```python
import json
import threading
import urllib.request

import pytest

import api


@pytest.fixture
def server():
    with api.starten(port=0) as s:
        threading.Thread(target=s.serve_forever, daemon=True).start()
        yield s
        s.shutdown()


def test_ohne_cent_ist_400():
    assert api.antwort([], "POST", "/buchungen", {})[0] == 400


def test_post_legt_an_und_get_listet(server):
    url = f"http://127.0.0.1:{server.server_port}/buchungen"
    with urllib.request.urlopen(urllib.request.Request(url, data=b'{"cent": 500}', method="POST"), timeout=5) as r:
        assert r.status == 201
    with urllib.request.urlopen(url, timeout=5) as r:
        assert json.loads(r.read()) == {"buchungen": [{"cent": 500}]}
```

## Nicht so

- `("", port)` oder `0.0.0.0`: Der Server ist dann im ganzen Netz erreichbar.
- Logik im Handler: Ohne Server prüft sie kein Test.
- `self.rfile.read()` ohne Länge: Es wartet, bis der Browser die Verbindung schließt.
- Ein Traceback als Antwort: Er verrät Pfade und Code; die Meldung gehört auf stderr.
- Eine Datei zum Pfad der Anfrage öffnen, ohne `..` abzuweisen: Der Browser liest jede Datei der Maschine.
