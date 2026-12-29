"""BL-455 (Skizze H, Welle S30): Die Werkbank per Befehl einstellen, jederzeit, je Rechner: Hoster, Adresse und
Schlüssel des lokalen Servers, Modell und Turbo samt Fenster.

WAS DER OWNER SAGTE (2026-12-13, mitten in Kaskade 3)
    „Ich brauche noch ein Feature, per Befehl die Werkbank zu konfigurieren, jederzeit, oder die Credentials wie URI,
    Key, Modell usw passen sich automatisch an derer in Cline an.“

GEPRÜFT
    werkbank.py einstellen als Prozess mit eigener Datei (WERKBANK_EINSTELLUNGEN): zeigen, setzen, zurück auf die
    Vorgabe, den Schlüssel nur abgefragt und nie gezeigt, die Datei nur für den Besitzer lesbar, falsche Werte ändern
    nichts. Die Werte kommen an: in einem neuen Prozess in den Konstanten jeder Rolle, der Schlüssel im Kopf jeder
    Anfrage, beim Berater auch Modell und Schlüssel zum Server; mit vLLM ohne lms. Aus Cline nur Modell und Fenster,
    nur auf Befehl.
"""
import http.client
import http.server
import json
import os
import stat
import subprocess
import sys
import threading
from pathlib import Path

import pytest

import consultant
import einstellungen
import lmrest
import lmsteuerung

WERKBANK = Path(einstellungen.__file__).resolve().parent
WURZEL = WERKBANK.parents[1]


def _werkbank(tmp_path, *args, eingabe="", **umgebung):
    env = dict(os.environ, WERKBANK_EINSTELLUNGEN=str(tmp_path / "heim" / "einstellungen.toml"),
               WERKBANK_CLINE=str(tmp_path / "kein-cline" / "globalState.json"))
    env.pop("WERKBANK_URL", None)  # die conftest setzt sie; hier zählt die Adresse aus den Einstellungen
    env.update(umgebung)
    return subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), *args], cwd=tmp_path, env=env,
                          input=eingabe, capture_output=True, text=True, encoding="utf-8", timeout=120)


def _datei(tmp_path):
    return tmp_path / "heim" / "einstellungen.toml"


def test_ohne_datei_gilt_die_vorgabe(tmp_path):
    r = _werkbank(tmp_path, "einstellen")
    assert r.returncode == 0, r.stderr
    assert "  modell         lokal/qwen3.8-27b-gsq-rco-72k  (Vorgabe)" in r.stdout
    assert "  adresse        http://127.0.0.1:1234  (Vorgabe)" in r.stdout and "  schluessel     keiner" in r.stdout
    assert not _datei(tmp_path).exists()


def _nur_fuer_mich(pfad):
    """Unter Windows gibt es keine Rechte 0600: Dort schützt der Ordner des Benutzers, in dem die Datei liegt."""
    return os.name == "nt" or stat.S_IMODE(pfad.stat().st_mode) == 0o600


def test_setzen_zeigen_und_zurueck(tmp_path):
    r = _werkbank(tmp_path, "einstellen", "modell=lokal/anders-65k", "fenster=65536")
    assert r.returncode == 0, r.stderr
    assert "  modell         lokal/anders-65k  (gesetzt)" in r.stdout
    assert "  turbo          lokal/anders-65k  (wie modell)" in r.stdout and "Gilt ab dem naechsten Aufruf" in r.stdout
    assert _nur_fuer_mich(_datei(tmp_path))
    assert einstellungen.lesen(_datei(tmp_path)) == {"modell": "lokal/anders-65k", "fenster": 65536}
    r = _werkbank(tmp_path, "einstellen", "modell=", "fenster=")
    assert r.returncode == 0 and not _datei(tmp_path).exists(), r.stderr


def test_der_schluessel_wird_abgefragt_und_nie_gezeigt(tmp_path):
    r = _werkbank(tmp_path, "einstellen", "schluessel=sk-geheim")
    assert r.returncode == 3 and "nie auf der Kommandozeile" in r.stderr and not _datei(tmp_path).exists()
    r = _werkbank(tmp_path, "einstellen", "schluessel", eingabe="sk-geheim\n")
    assert r.returncode == 0, r.stderr
    assert "sk-geheim" not in r.stdout + r.stderr and "  schluessel     gesetzt (wird nie gezeigt)" in r.stdout
    assert einstellungen.lesen(_datei(tmp_path)) == {"schluessel": "sk-geheim"}
    assert _nur_fuer_mich(_datei(tmp_path))


@pytest.mark.parametrize("zuweisung", ["fenster=12", "fenster=viel", "hoster=ollama", "adresse=ftp://x",
                                       "adresse=http://192.168.1.5:1234", "unsinn=1", "modell"])
def test_ein_falscher_wert_aendert_nichts(tmp_path, zuweisung):
    _werkbank(tmp_path, "einstellen", "modell=lokal/vorher")
    vorher = _datei(tmp_path).read_bytes()
    r = _werkbank(tmp_path, "einstellen", "turbo=lokal/t", zuweisung)
    assert r.returncode == 3 and r.stderr.startswith("werkbank: einstellen: "), (r.stdout, r.stderr)
    assert _datei(tmp_path).read_bytes() == vorher


def test_ein_server_anderswo_mit_vllm(tmp_path):
    r = _werkbank(tmp_path, "einstellen", "hoster=vllm", "adresse=http://192.168.1.5:8000/v1/")
    assert r.returncode == 0, r.stderr
    assert einstellungen.lesen(_datei(tmp_path)) == {"hoster": "vllm", "adresse": "http://192.168.1.5:8000"}


def test_die_werte_kommen_in_jeder_rolle_an(tmp_path):
    datei = tmp_path / "e.toml"
    einstellungen.setzen(["modell=lokal/gross", "fenster=65536", "turbo=lokal/klein", "turbo_fenster=32768",
                          "adresse=http://localhost:1240/"], datei=datei)
    zeigen = ("import json, bauauftrag, consultant, lmsteuerung, modellwahl, planer\n"
              "print(json.dumps([modellwahl.MODELL_GROSS, modellwahl.MODELL_TURBO, modellwahl.GRENZE_GROSS_TOKEN,\n"
              "    modellwahl.GRENZE_TURBO_TOKEN, lmsteuerung.FENSTER, lmsteuerung.VORGABE_URL, planer.MODELL,\n"
              "    consultant.CLINE_FENSTER, bauauftrag.GRENZE]))\n")
    r = subprocess.run([sys.executable, "-c", zeigen], cwd=WERKBANK, capture_output=True, text=True,
                       env=dict(os.environ, WERKBANK_EINSTELLUNGEN=str(datei)), timeout=60)
    assert r.returncode == 0, r.stderr
    gross, turbo, g_gross, g_turbo, fenster, url, plan, cline, grenze = json.loads(r.stdout)
    assert (gross, turbo, plan, url, cline) == ("lokal/gross", "lokal/klein", "lokal/gross", "http://localhost:1240",
                                                65536)
    assert fenster["lokal/gross"] == 65536 and fenster["lokal/klein"] == 32768
    assert (g_gross, g_turbo) == (65536 - 9728, 32768 - 9056) and set(grenze) == {"lokal/gross", "lokal/klein"}


def test_eine_kaputte_datei_haelt_jedes_verb_an_ausser_einstellen(tmp_path):
    _datei(tmp_path).parent.mkdir()
    _datei(tmp_path).write_text("modell = [\n", encoding="utf-8")
    r = _werkbank(tmp_path, "stand")
    assert r.returncode == 3 and "Einstellungen der Werkbank nicht in Ordnung" in r.stderr, r.stderr
    r = _werkbank(tmp_path, "einstellen")
    assert r.returncode == 3 and "--vorgabe" in r.stderr
    r = _werkbank(tmp_path, "einstellen", "--vorgabe")
    assert r.returncode == 0 and not _datei(tmp_path).exists(), r.stderr


def test_aus_cline_nur_modell_und_fenster_und_nur_auf_befehl(tmp_path):
    cline = tmp_path / "globalState.json"
    info = {"contextWindow": 32768}
    cline.write_text(json.dumps({"actModeApiProvider": "openai", "planModeApiProvider": "openai",
                                 "openAiBaseUrl": "http://127.0.0.1:1235/v1", "actModeOpenAiModelId": "lokal/aus-cline",
                                 "planModeOpenAiModelId": "lokal/aus-cline", "actModeOpenAiModelInfo": info,
                                 "planModeOpenAiModelInfo": info}), encoding="utf-8")
    assert _werkbank(tmp_path, "einstellen", WERKBANK_CLINE=str(cline)).returncode == 0
    assert not _datei(tmp_path).exists()  # ohne Befehl übernimmt nichts
    r = _werkbank(tmp_path, "einstellen", "--aus-cline", WERKBANK_CLINE=str(cline))
    assert r.returncode == 0, r.stderr
    assert einstellungen.lesen(_datei(tmp_path)) == {"modell": "lokal/aus-cline", "fenster": 32768}
    daten = json.loads(cline.read_text(encoding="utf-8"))
    daten["planModeOpenAiModelId"] = "lokal/anders"
    cline.write_text(json.dumps(daten), encoding="utf-8")
    r = _werkbank(tmp_path, "einstellen", "--aus-cline", WERKBANK_CLINE=str(cline))
    assert r.returncode == 3 and "Act und Plan" in r.stderr


class _Ziel(http.server.BaseHTTPRequestHandler):
    erhalten = []
    modelle = {"data": [{"id": "lokal/v", "max_model_len": 65536}]}

    def log_message(self, *a):
        pass

    def do_GET(self):
        _Ziel.erhalten.append(("GET", self.path, self.headers.get("Authorization"), b""))
        self._antwort(json.dumps(_Ziel.modelle).encode("utf-8"))

    def do_POST(self):
        koerper = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        _Ziel.erhalten.append(("POST", self.path, self.headers.get("Authorization"), koerper))
        self._antwort(b'{"ok": true}')

    def _antwort(self, daten):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(daten)))
        self.end_headers()
        self.wfile.write(daten)


@pytest.fixture
def ziel():
    _Ziel.erhalten = []
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Ziel)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()


@pytest.fixture
def vllm_mit_schluessel(monkeypatch):
    werte = dict(einstellungen.VORGABE, hoster="vllm", schluessel="sk-lokal")
    monkeypatch.setattr(einstellungen, "_GELTEND", (werte, None))
    monkeypatch.setattr(lmsteuerung, "HOSTER", "vllm")
    monkeypatch.setattr(lmsteuerung, "HOSTER_NAME", "vLLM")
    monkeypatch.setattr(lmsteuerung, "SCHLUESSEL", "sk-lokal")


def test_vllm_laedt_nichts_und_prueft_das_angebot(ziel, vllm_mit_schluessel, monkeypatch):
    """WERKBANK_LMS zeigt ins Leere (conftest): Riefe die Sitzung lms, endete sie mit „lms nicht gefunden“."""
    monkeypatch.setitem(lmsteuerung.FENSTER, "lokal/v", 32768)
    with lmsteuerung.Sitzung(url=ziel) as sitzung:
        assert sitzung.modell("lokal/v") == 0.0
        with pytest.raises(lmsteuerung.LmStudioFehler, match="bietet lokal/fehlt nicht an, nur lokal/v"):
            sitzung.modell("lokal/fehlt")
        monkeypatch.setitem(lmsteuerung.FENSTER, "lokal/v", 73728)
        with pytest.raises(lmsteuerung.LmStudioFehler, match="Fenster von lokal/v zu klein: vLLM nennt 65536"):
            sitzung.modell("lokal/v")
    assert lmsteuerung.schluss() == ([], [])
    assert {e[2] for e in _Ziel.erhalten} == {"Bearer sk-lokal"}


def test_der_schluessel_geht_mit_jeder_anfrage(ziel, vllm_mit_schluessel):
    with pytest.raises(lmrest.LmRestFehler):  # die Attrappe antwortet ohne Strom
        lmrest.auftrag(ziel, "lokal/v", "hallo", max_tokens=10)
    assert _Ziel.erhalten[-1][:3] == ("POST", "/v1/chat/completions", "Bearer sk-lokal")


def test_der_vermittler_nimmt_modell_und_schluessel_der_werkbank(ziel, monkeypatch):
    monkeypatch.setenv("WERKBANK_BERATER_DENKSTUFE", "aus")
    vermittler = consultant.starte(ziel, None, port=0, modell="lokal/werkbank", anmeldung="sk-lokal")
    try:
        verbindung = http.client.HTTPConnection("127.0.0.1", vermittler.server_address[1], timeout=10)
        verbindung.request("POST", "/v1/chat/completions",
                           body=json.dumps({"model": "lokal/in-cline", "messages": [{"role": "user", "content": "x"}]}),
                           headers={"Content-Type": "application/json", "Authorization": "Bearer lokal"})
        assert verbindung.getresponse().status == 200
        verbindung.close()
    finally:
        vermittler.shutdown()
        vermittler.server_close()
    _, pfad, authorization, koerper = _Ziel.erhalten[-1]
    assert authorization == "Bearer sk-lokal" and json.loads(koerper)["model"] == "lokal/werkbank"


def test_kein_test_liest_die_einstellungen_der_maschine():
    assert "keine-einstellungen-im-test" in os.environ["WERKBANK_EINSTELLUNGEN"]
    assert einstellungen.geltend() == (einstellungen.wirksam({}), None)


def test_howto_und_briefing_nennen_es():
    howto = WURZEL / "doku" / "howto-lokal-mit-cline.md"
    if not howto.is_file():
        pytest.skip("Howto liegt hier nicht (Installation des Projekts)")
    assert "werkbank.py einstellen" in howto.read_text(encoding="utf-8")
    assert "werkbank.py einstellen" in (WURZEL / "bootstrap" / "consultant.md").read_text(encoding="utf-8")
