"""Consultant über OpenRouter (Owner 2026-11-20, BL-13: Zusatz zum lokalen Weg, nicht Ersatz, für eine Maschine ohne
GPU): werkbank.py consultant --entfernt ruft consultant.lauf_entfernt, ohne Schalter bleibt es bei consultant.lauf.
lauf_entfernt lädt kein lokales Modell, startet den Vermittler zu OpenRouter mit Schlüssel und Modell der Sitzung
und nennt nach Strg+C den Verbrauch laut Konto. Mit schluessel setzt der Vermittler Authorization neu, schreibt das
Modell und die Anbieter ohne Speichern und Training in den Körper und stellt den Pfad des Ziels voran; ohne bleibt
alles wie bisher. Ziel, Sitzung und Konto als Attrappen, kein Netz."""
import http.client
import http.server
import json
import threading

import pytest

import consultant
import lmsteuerung
import openrouter
import werkbank
from modellwahl import MODELL_GROSS

ECHTE_SITZUNG = openrouter.Sitzung


class _Ziel(http.server.BaseHTTPRequestHandler):
    erhalten = []

    def log_message(self, *a):
        pass

    def do_POST(self):
        koerper = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        _Ziel.erhalten.append((self.path, self.headers.get_all("Authorization"), koerper))
        daten = b'{"ok": true}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(daten)))
        self.end_headers()
        self.wfile.write(daten)


def _server(klasse):
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), klasse)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def _anfrage(port, koerper):
    verbindung = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    verbindung.request("POST", "/v1/chat/completions", body=koerper,
                       headers={"Content-Type": "application/json", "Authorization": "Bearer von-cline"})
    antwort = verbindung.getresponse()
    erg = antwort.status, antwort.read()
    verbindung.close()
    return erg


KOERPER = {"model": MODELL_GROSS, "stream": False,
           "messages": [{"role": "assistant", "content": "a", "reasoning_content": "gedacht"},
                        {"role": "user", "content": "weiter"}]}


def test_vermittler_zu_openrouter():
    _Ziel.erhalten = []
    ziel = _server(_Ziel)
    vermittler = consultant.starte(f"http://127.0.0.1:{ziel.server_address[1]}/api", None, port=0,
                                   schluessel="sk-probe", modell="qwen/probe")
    try:
        status, antwort = _anfrage(vermittler.server_address[1], json.dumps(KOERPER).encode("utf-8"))
    finally:
        for server in (vermittler, ziel):
            server.shutdown()
            server.server_close()
    assert status == 200 and antwort == b'{"ok": true}'
    pfad, authorization, koerper = _Ziel.erhalten[0]
    daten = json.loads(koerper)
    assert pfad == "/api/v1/chat/completions" and authorization == ["Bearer sk-probe"]
    assert daten["model"] == "qwen/probe" and daten["provider"] == {"data_collection": "deny", "zdr": True}
    assert "reasoning_content" not in daten["messages"][0] and daten["messages"][1] == KOERPER["messages"][1]


def test_vermittler_ohne_schluessel_wie_bisher(monkeypatch):
    # Kit-BL-430: ohne Denkstufe reicht er den Rumpf wie bisher weiter; die Denkstufe prüft test_bl430_s19_berater.
    monkeypatch.setenv("WERKBANK_BERATER_DENKSTUFE", "aus")
    _Ziel.erhalten = []
    ziel = _server(_Ziel)
    vermittler = consultant.starte(f"http://127.0.0.1:{ziel.server_address[1]}", None, port=0)
    koerper = json.dumps({"model": MODELL_GROSS, "messages": [{"role": "user", "content": "hallo"}]}).encode("utf-8")
    try:
        status, _ = _anfrage(vermittler.server_address[1], koerper)
    finally:
        for server in (vermittler, ziel):
            server.shutdown()
            server.server_close()
    assert status == 200 and _Ziel.erhalten == [("/v1/chat/completions", ["Bearer von-cline"], koerper)]


def test_vermittler_https_zu_openrouter_nicht_erreichbar(monkeypatch, capsys):
    gesehen = []

    class _Https:
        def __init__(self, host, port, timeout=None):
            gesehen.append((host, port))

        def request(self, *a, **k):
            raise OSError("kein Netz")

        def close(self):
            pass

    monkeypatch.setattr(http.client, "HTTPSConnection", _Https)
    vermittler = consultant.starte(openrouter.URL, None, port=0, schluessel="sk-probe", modell="qwen/probe")
    try:
        status, antwort = _anfrage(vermittler.server_address[1], json.dumps(KOERPER).encode("utf-8"))
    finally:
        vermittler.shutdown()
        vermittler.server_close()
    assert gesehen == [("openrouter.ai", 443)] and status == 502 and b"OpenRouter nicht erreichbar" in antwort
    assert "sk-probe" not in capsys.readouterr().err


class _Sitzung:
    def __init__(self, wurzel, **_):
        self.wurzel = wurzel

    def __enter__(self):
        self.schluessel, self.modell_id, self.rest_usd = "sk-probe", "qwen/probe", 10.0
        return self

    def __exit__(self, *a):
        return False


class _Server:
    server_address = ("127.0.0.1", 1235)

    def __init__(self):
        self.zu = False

    def shutdown(self):
        self.zu = True

    def server_close(self):
        pass


@pytest.fixture
def entfernt(monkeypatch, tmp_path, kaefig_attrappe):
    # alt oder neu (K42): ab K42 ruft lauf_entfernt den Käfig; kaefig_attrappe (conftest) ersetzt ihn, vorher nichts
    def kein_lokales(*a, **k):
        raise AssertionError("lauf_entfernt darf LM Studio nicht anfassen")

    gestartet = []

    def starte(ziel, datei=None, port=consultant.PORT, schluessel=None, modell=None, wurzel=None):
        gestartet.append((ziel, datei, schluessel, modell))
        gestartet.append(_Server())
        return gestartet[-1]

    monkeypatch.setattr(lmsteuerung, "Sitzung", kein_lokales)
    monkeypatch.setattr(openrouter, "Sitzung", _Sitzung)
    monkeypatch.setattr(openrouter, "konto", lambda schluessel, holen=None: (20.0, 9.5, 10.5))
    monkeypatch.setattr(consultant, "starte", starte)
    monkeypatch.setattr(consultant, "CLINE", tmp_path / "cline" / "globalState.json")
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path / "notizen"))
    (tmp_path / "werkbank.toml").write_text("[consultant]\nmitschnitt = true\n", encoding="utf-8")
    return gestartet


def _strg_c():
    raise KeyboardInterrupt


def test_lauf_entfernt_ohne_lokales_modell(tmp_path, entfernt, capsys):
    code, meldung = consultant.lauf_entfernt(tmp_path, warten=_strg_c)
    aus = capsys.readouterr().out
    ziel, datei, schluessel, modell = entfernt[0]
    assert code == 0 and ziel == openrouter.URL and (schluessel, modell) == ("sk-probe", "qwen/probe")
    assert datei.parent == tmp_path / "notizen" / "consultant" and entfernt[1].zu
    assert "Weiter zu OpenRouter, Modell qwen/probe; kein lokales Modell geladen" in aus
    assert f"Model ID {MODELL_GROSS}, Context Window Size {consultant.CLINE_FENSTER}" in aus
    assert meldung == f"consultant beendet, Mitschnitt {datei}, OpenRouter 0.5000 USD laut Konto, Rest 9.50 USD"


def test_lauf_entfernt_konto_danach_nicht_lesbar(tmp_path, entfernt, monkeypatch):
    def weg(schluessel, holen=None):
        raise openrouter.OpenRouterWeg("OpenRouter nicht erreichbar")

    monkeypatch.setattr(openrouter, "konto", weg)
    code, meldung = consultant.lauf_entfernt(tmp_path, warten=_strg_c)
    assert code == 0 and meldung.endswith(", Verbrauch bei OpenRouter unbekannt: OpenRouter nicht erreichbar")


def test_lauf_entfernt_ohne_schluessel_startet_nichts(tmp_path, entfernt, monkeypatch):
    monkeypatch.setattr(openrouter, "Sitzung", ECHTE_SITZUNG)
    monkeypatch.delenv(openrouter.SCHLUESSEL_VARIABLE, raising=False)
    with pytest.raises(openrouter.OpenRouterFalsch):
        consultant.lauf_entfernt(tmp_path, warten=_strg_c)
    assert entfernt == []


def test_verb_mit_und_ohne_entfernt(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    gesehen = []
    monkeypatch.setattr(consultant, "lauf", lambda wurzel: gesehen.append(("lokal", wurzel)) or (0, "lokal"))
    monkeypatch.setattr(consultant, "lauf_entfernt",
                        lambda wurzel: gesehen.append(("entfernt", wurzel)) or (0, "entfernt"))
    assert werkbank.main(["consultant", "--entfernt"]) == 0 and werkbank.main(["consultant"]) == 0
    assert gesehen == [("entfernt", tmp_path), ("lokal", tmp_path)]


@pytest.mark.parametrize("fehler, code", [(openrouter.OpenRouterFalsch("Schlüssel fehlt"), 3),
                                          (openrouter.OpenRouterWeg("nicht erreichbar"), 4),
                                          (consultant.ConsultantFalsch("x"), 3), (OSError("Port belegt"), 1)])
def test_verb_entfernt_fehler(monkeypatch, fehler, code):
    def lauf_entfernt(wurzel):
        raise fehler

    monkeypatch.setattr(consultant, "lauf_entfernt", lauf_entfernt)
    assert werkbank.main(["consultant", "--entfernt"]) == code
