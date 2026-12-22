# REST-Dienst abfragen

## Regel

- Nur die Standardbibliothek (`urllib.request`, `json`); ein Paket wie requests nur, wenn der Auftrag es nennt.
- Die Adresse des Dienstes kommt aus `WERKZEUG_API`, gelesen beim Aufruf, sonst aus einer Konstante. Ein
  Schlüssel steht nur in der Umgebung, nie im Code und nie in einer Ausgabe.
- Jeder Abruf hat ein `timeout=`. Werte in der Adresse setzt `urllib.parse`: `urlencode` für `?name=wert`,
  `quote` für einen Teil des Pfads.
- Was schiefgeht, wird eine Ausnahme des Projekts mit dem Grund: `urllib.error.HTTPError` (Status des Dienstes,
  `fehler.code`; zuerst fangen, es ist ein `URLError`), `urllib.error.URLError` und `TimeoutError` (keine
  Verbindung), `ValueError` (kein JSON).
- Die Antwort wird geprüft, bevor sie zählt: Fehlt ein Feld, nennt die Ausnahme es; kein `KeyError` tief im Code.
- Kein Test geht ins Netz: Er ersetzt `urllib.request.urlopen` mit `monkeypatch` oder setzt `WERKZEUG_API` auf
  einen Server unter `127.0.0.1` (Karte rest-server).
- Die Attrappe antwortet wie der Dienst: dieselben Felder in derselben Schachtelung wie die echte Antwort im
  Auftrag, jeder Name genau so geschrieben; ein Feld, das dort fehlt, denkt sie sich nicht aus. Eine kaputte
  Antwort zeigt sie mit fehlenden oder falsch belegten echten Feldern, nie mit erfundenen.

## Beispiel

```python
"""wetter: fragt einen REST-Dienst nach der Temperatur eines Orts."""
import json
import os
import urllib.error
import urllib.parse
import urllib.request

VORGABE_API = "https://wetter.example.org/v1"
TIMEOUT = 10


class WetterFalsch(Exception):
    """Der Dienst ist nicht erreichbar oder antwortet nicht wie erwartet; der Text nennt den Grund."""


def abrufen(pfad, **abfrage):
    """Das JSON unter pfad (etwa /wetter), mit abfrage als ?name=wert; ein Schlüssel aus WERKZEUG_API_SCHLUESSEL."""
    url = (os.environ.get("WERKZEUG_API") or VORGABE_API).rstrip("/") + pfad
    if abfrage:
        url += "?" + urllib.parse.urlencode(abfrage)
    anfrage = urllib.request.Request(url, headers={"Accept": "application/json"})
    if os.environ.get("WERKZEUG_API_SCHLUESSEL"):
        anfrage.add_header("Authorization", "Bearer " + os.environ["WERKZEUG_API_SCHLUESSEL"])
    try:
        with urllib.request.urlopen(anfrage, timeout=TIMEOUT) as antwort:
            return json.loads(antwort.read())
    except urllib.error.HTTPError as fehler:
        fehler.close()
        raise WetterFalsch(f"{pfad}: der Dienst antwortet mit {fehler.code}") from None
    except (urllib.error.URLError, TimeoutError) as fehler:
        raise WetterFalsch(f"{pfad}: keine Verbindung ({getattr(fehler, 'reason', fehler)})") from None
    except ValueError:
        raise WetterFalsch(f"{pfad}: die Antwort ist kein JSON") from None


def temperatur(ort):
    """Die Temperatur in Grad Celsius an ort. WetterFalsch, wenn die Antwort keine nennt."""
    daten = abrufen("/wetter", ort=ort)
    if not isinstance(daten, dict) or not isinstance(daten.get("temperatur"), (int, float)):
        raise WetterFalsch(f"/wetter: keine Temperatur für {ort}")
    return float(daten["temperatur"])
```

```python
import io

import pytest

import wetter


def test_temperatur_aus_der_antwort(monkeypatch):
    gerufen = []

    def urlopen(anfrage, timeout):
        gerufen.append(anfrage.full_url)
        return io.BytesIO(b'{"temperatur": 21.5}')

    monkeypatch.setenv("WERKZEUG_API", "http://dienst.test")
    monkeypatch.setattr(wetter.urllib.request, "urlopen", urlopen)
    assert wetter.temperatur("Köln") == 21.5
    assert gerufen == ["http://dienst.test/wetter?ort=K%C3%B6ln"]


def test_ohne_temperatur_ist_wetterfalsch(monkeypatch):
    monkeypatch.setattr(wetter.urllib.request, "urlopen", lambda anfrage, timeout: io.BytesIO(b"{}"))
    with pytest.raises(wetter.WetterFalsch, match="keine Temperatur"):
        wetter.temperatur("Bonn")
```

## Nicht so

- `urlopen(url)` ohne `timeout`: Antwortet der Dienst nicht, hängt das Programm für immer.
- Werte mit `+` oder f-String in die Adresse kleben: Ein Leerzeichen oder `&` im Wert macht eine andere Abfrage.
- `except Exception:` um den Abruf: Ein Fehler im eigenen Code sieht dann aus wie ein Ausfall des Dienstes.
- Den Schlüssel in einer Meldung, im Log oder im Code: Er landet in Git und in Berichten.
- Eine Attrappe mit Feldern aus dem Gedächtnis (`"wins"`, wo der Dienst `"won"` schreibt): Der Test prüft nur die
  eigene Annahme.
