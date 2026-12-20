"""Skizze H, Welle S57 (Kit-BL-534, Kit-BL-535): die Karten für sqlite und REST in Python.

DER ANLASS (2026-12-20)
    Der Owner, nachdem er das nächste Feld des local kit eingerichtet hatte (Python mit sqlite-Datenbank): „Warum
    liegt in der werkbank/wissen Ordner noch keine Wissensdateien über sqlite? Das ist doch jetzt zum ersten mal
    gefragt. Kannst du das bitte nachrüsten.“ Gleich danach: „Außerdem auch noch REST Anbindungen,
    höchstwahrscheinlich über Pythoncode realisiert.“

WAS HIER GEPRUEFT WIRD
    (1) Die drei Karten stehen im Index von Python, und ihre Stichworte treffen keine gewöhnlichen Wörter.
    (2) Ihre Beispiele laufen: Modul und Test jeder Karte fährt pytest in einem eigenen Ordner, grün; der Server der
        Karte rest-server hört dabei wirklich auf 127.0.0.1. Und sie tun, was ihre Regeln sagen: sqlite prüft
        Fremdschlüssel und nimmt Werte als Parameter; der Server antwortet mit JSON und dem richtigen Status; der
        Abruf trägt Timeout und Schlüssel und nennt jeden Fehler.
    (3) Die Karten sagen die Regeln, auf die es ankommt.
    (4) plan gibt einer Stufe zu sqlite oder REST die passende Karte zuerst mit; eine Stufe ohne diese Wörter bekommt
        keine der drei.
    Form, Größe, Syntax, ruff und die Regeln der Vorlage prüfen test_kit_s9a_wissen.py, test_kit_s9b_wissen_python.py
    und test_kit_s9c_guete.py für jede Karte.
"""
import contextlib
import datetime
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import threading
import urllib.error
import urllib.request

import pytest

import wissen

NEU = {"sqlite.md": "buchungen", "rest-server.md": "api", "rest-client.md": "wetter"}


def _karte(datei):
    return next(k for k in wissen.index("python") if k.datei == datei)


def _text(datei):
    return " ".join(wissen.lesen("python", _karte(datei)).split())


def _laden(tmp_path, datei):
    """Das Modul aus dem Beispiel einer Karte, geladen aus einer Datei unter tmp_path."""
    code = [c for zaun, c in wissen.codebloecke(wissen.lesen("python", _karte(datei))) if zaun == "python"][0]
    pfad = tmp_path / f"{NEU[datei]}.py"
    pfad.write_text(code, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(f"karte_{NEU[datei]}", pfad)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def _anfrage(url, daten=None, methode="GET"):
    """(Status, Content-Type, JSON) einer Anfrage, auch bei einem Fehlerstatus."""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=daten, method=methode), timeout=5) as r:
            return r.status, r.headers["Content-Type"], json.loads(r.read())
    except urllib.error.HTTPError as fehler:
        with fehler:
            return fehler.code, fehler.headers["Content-Type"], json.loads(fehler.read())


# --- (1) der Index --------------------------------------------------------------------------------------------------

def test_die_drei_karten_stehen_im_index():
    themen = {k.datei: k.thema for k in wissen.index("python")}
    assert {d: themen.get(d) for d in NEU} == {"sqlite.md": "Datenbank mit sqlite3",
                                               "rest-server.md": "REST-Schnittstelle anbieten",
                                               "rest-client.md": "REST-Dienst abfragen"}


@pytest.mark.parametrize("text", ["der restliche Teil", "der Rest der Zeile", "am Dienstag", "im Urlaub",
                                  "getestet", "das Postfach", "eine Portion", "die Tabelle der Ausgaben",
                                  "git commit", "Kopieren", "die Version"])
def test_die_stichworte_treffen_keine_gewoehnlichen_woerter(text):
    treffer = [(d, w) for d in NEU for w in _karte(d).stichworte if wissen.trifft(w, text)]
    assert treffer == [], text


# --- (2) die Beispiele laufen ----------------------------------------------------------------------------------------

@pytest.mark.parametrize("datei", sorted(NEU))
def test_modul_und_test_jeder_karte_laufen_gruen(tmp_path, datei):
    modul = NEU[datei]
    bloecke = [code for zaun, code in wissen.codebloecke(wissen.lesen("python", _karte(datei))) if zaun == "python"]
    assert len(bloecke) == 2, f"{datei}: das Modul und sein Test"
    for ordner, name, code in (("src", f"{modul}.py", bloecke[0]), ("tests", f"test_{modul}.py", bloecke[1])):
        (tmp_path / ordner).mkdir()
        (tmp_path / ordner / name).write_text(code, encoding="utf-8")
    umgebung = {k: v for k, v in os.environ.items() if not k.startswith(("WERKZEUG_", "TEAM_", "WERKBANK_"))}
    umgebung.update(PYTHONPATH=str(tmp_path / "src"), HOME=str(tmp_path / "heim"))
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], cwd=tmp_path,
                       capture_output=True, text=True, encoding="utf-8", errors="replace", env=umgebung, timeout=120)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-1000:]
    assert re.search(r"\b[12] passed\b", r.stdout) and "skipped" not in r.stdout, r.stdout[-500:]


def test_sqlite_prueft_fremdschluessel_und_nimmt_werte_als_parameter(tmp_path, monkeypatch):
    b = _laden(tmp_path, "sqlite.md")
    with contextlib.closing(b.verbinden(tmp_path / "neu" / "test.db")) as v:
        b.anlegen(v)
        b.anlegen(v)
        kino = b.kategorie(v, "Kino'abend")
        b.buchen(v, datetime.date(2026, 1, 2), kino, -900)
        b.buchen(v, datetime.date(2026, 1, 3), b.kategorie(v, "Arbeit"), 250000)
        with pytest.raises(b.BuchungenFalsch, match="keine Kategorie mit id 99"):
            b.buchen(v, datetime.date(2026, 1, 4), 99, 100)
        with pytest.raises(b.BuchungenFalsch, match="Kategorie Arbeit gibt es schon"):
            b.kategorie(v, "Arbeit")
        assert b.summen(v) == [("Arbeit", 250000), ("Kino'abend", -900)]
        assert [z["datum"] for z in v.execute("SELECT datum FROM buchungen ORDER BY id")] == ["2026-01-02",
                                                                                            "2026-01-03"]
    monkeypatch.setenv("WERKZEUG_DB", str(tmp_path / "aus-der-umgebung.db"))
    b.verbinden().close()
    assert (tmp_path / "aus-der-umgebung.db").is_file()


def test_der_server_hoert_auf_127_0_0_1_und_antwortet_mit_json(tmp_path, monkeypatch):
    api = _laden(tmp_path, "rest-server.md")
    monkeypatch.setenv("WERKZEUG_PORT", "0")
    with api.starten() as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            basis = f"http://{server.server_address[0]}:{server.server_port}"
            antworten = [_anfrage(basis + "/buchungen?quelle=test", b'{"cent": 7}', "POST"),
                         _anfrage(basis + "/buchungen", b"{kaputt", "POST"),
                         _anfrage(basis + "/buchungen", b'{"cent": "7"}', "POST"),
                         _anfrage(basis + "/anderes"),
                         _anfrage(basis + "/buchungen")]
        finally:
            server.shutdown()
    assert server.server_address[0] == "127.0.0.1" and server.server_port != 0
    json_typ = "application/json; charset=utf-8"
    assert antworten == [(201, json_typ, {"cent": 7}),
                         (400, json_typ, {"fehler": "der Rumpf ist kein JSON"}),
                         (400, json_typ, {"fehler": "cent fehlt oder ist keine ganze Zahl"}),
                         (404, json_typ, {"fehler": "unbekannter Pfad /anderes"}),
                         (200, json_typ, {"buchungen": [{"cent": 7}]})]


def test_der_abruf_traegt_timeout_und_schluessel_und_nennt_jeden_fehler(tmp_path, monkeypatch):
    w = _laden(tmp_path, "rest-client.md")
    gesehen = []

    def urlopen(anfrage, timeout):
        gesehen.append((anfrage.full_url, timeout, anfrage.get_header("Authorization")))
        return io.BytesIO(b'{"temperatur": 3}')

    monkeypatch.setenv("WERKZEUG_API", "http://dienst.test/v1/")
    monkeypatch.setenv("WERKZEUG_API_SCHLUESSEL", "geheim")
    monkeypatch.setattr(w.urllib.request, "urlopen", urlopen)
    assert w.temperatur("Bad Ems") == 3.0
    assert gesehen == [("http://dienst.test/v1/wetter?ort=Bad+Ems", w.TIMEOUT, "Bearer geheim")]
    for fehler, satz in ((urllib.error.HTTPError("http://dienst.test", 404, "Not Found", {}, io.BytesIO()),
                          "/wetter: der Dienst antwortet mit 404"),
                         (urllib.error.URLError("Name or service not known"), "/wetter: keine Verbindung"),
                         (TimeoutError("timed out"), "/wetter: keine Verbindung"),
                         (None, "/wetter: die Antwort ist kein JSON")):
        def kaputt(anfrage, timeout, fehler=fehler):
            if fehler is None:
                return io.BytesIO(b"<html>")
            raise fehler

        monkeypatch.setattr(w.urllib.request, "urlopen", kaputt)
        with pytest.raises(w.WetterFalsch, match=re.escape(satz)):
            w.temperatur("Bonn")


# --- (3) die Regeln -------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("datei, saetze", [
    ("sqlite.md", ("`?` im SQL und ein Tupel dazu", "`with verbindung:` committet am Ende",
                   "Die Verbindung schließt es nicht.", "`PRAGMA foreign_keys = ON`", "nie `REAL` für Beträge",
                   "steht `ORDER BY` in der Abfrage", "Jeder Test bekommt eine frische unter `tmp_path`.")),
    ("rest-server.md", ("Der Server hört auf `127.0.0.1`, nie auf allen Adressen", "die Tests rufen `antwort` direkt",
                        "startet ihn auf Port 0", "Ein Traceback als Antwort", "ohne `..` abzuweisen")),
    ("rest-client.md", ("Jeder Abruf hat ein `timeout=`.", "zuerst fangen, es ist ein `URLError`",
                        "nie im Code und nie in einer Ausgabe", "Kein Test geht ins Netz")),
])
def test_die_karten_sagen_die_regeln(datei, saetze):
    text = _text(datei)
    for satz in saetze:
        assert satz in text, f"{datei}: {satz}"
    assert "Nur die Standardbibliothek" in text or "Nur das Modul `sqlite3` der Standardbibliothek" in text


# --- (4) plan -------------------------------------------------------------------------------------------------------

AUFTRAG = "**Auftrag:** Das Programm speichert die Ergebnisse und zeigt sie an.\n"


@pytest.mark.parametrize("titel, inhalt, zuerst", [
    ("Datenbank", "legt die Tabellen mit sqlite3 an und speichert jedes Ergebnis mit INSERT.", "sqlite.md"),
    ("REST-Schnittstelle", "GET /ergebnisse liefert die Ergebnisse als JSON über HTTP an den Browser.",
     "rest-server.md"),
    ("Abruf beim Webdienst", "fragt die API des Webdienstes mit urllib ab, mit Timeout.", "rest-client.md"),
])
def test_plan_gibt_die_passende_karte_zuerst_mit(titel, inhalt, zuerst):
    karten = [k.datei for k, _ in wissen.auswahl("python", AUFTRAG, f"{titel}\n{inhalt}", titel=titel)]
    assert karten and karten[0] == zuerst, karten


def test_eine_stufe_ohne_diese_woerter_bekommt_keine_der_drei():
    stufe = "Pakete\nfehlende(namen) ruft dpkg über subprocess; die Zeile zum Kopieren mit sudo."
    karten = [k.datei for k, _ in wissen.auswahl("python", AUFTRAG, stufe, titel="Pakete")]
    assert karten and not set(karten) & set(NEU), karten
