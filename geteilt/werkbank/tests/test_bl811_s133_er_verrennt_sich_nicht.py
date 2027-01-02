"""Kit-BL-811, Skizze H, Welle S133: Verrennt sich der Berater beim Denken, bricht das Kit ab und fragt gleich noch einmal.
Seit Welle S135 (Kit-BL-837) auch, wenn er zu Ende denkt und dann nichts sagt.

DER ANLASS (2027-01-01)
    In einer Probe an der Kopie eines Feldprojekts dachte das Modell 53090 Token lang, acht Minuten, bis an das Ende
    seines Fensters, und die Antwort war leer. Nach „Weiter.“ gelang ein Schritt mit Denkstufe low, und der nächste, wieder
    mit medium, verrannte sich noch einmal. Dieselben Anfragen, noch einmal gestellt, waren nach 53 und 70 Sekunden
    beantwortet. Von 4544 guten Antworten aus echten Gesprächen brauchte nur eine mehr als 4000 Token.

WAS HIER GEPRUEFT WIRD
    (1) Über DENKGRENZE bricht der Vermittler ab und stellt dieselbe Anfrage mit weniger Denken; Cline bekommt einen
        Strom mit genau einer Antwort, und LM Studio hört auf zu rechnen.
    (2) Verrennt es sich auch dann, kommt die Antwort ganz ohne Denken.
    (3) Was unter der Grenze bleibt, wer schon antwortet, eine eigene Denkstufe, high und OpenRouter bleiben unberührt.
    (4) Danach geht es mit low weiter, bis er dem Menschen antwortet; dann wieder mit medium.
    (5) Kommt der zweite Anlauf nicht zustande, steht der Fehler im Strom.
    (6) Endet die Nachricht von selbst und ist leer, geht es ebenso; am 2027-01-02 war eine von 151 Antworten so.
"""
import http.client
import http.server
import json
import threading
import time
import urllib.parse
from typing import ClassVar

import consultant
import pytest

GRENZE = 2000


def _ereignis(**delta):
    return b"data: " + json.dumps({"choices": [{"delta": delta}]}).encode("utf-8") + b"\n\n"


def _schluss(grund, denken=3):
    return (b"data: " + json.dumps({"choices": [{"delta": {}, "finish_reason": grund}]}).encode("utf-8") + b"\n\n"
            + b"data: " + json.dumps({"choices": [], "usage": {"completion_tokens": denken + 5, "completion_tokens_details": {
                "reasoning_tokens": denken}}}).encode("utf-8") + b"\n\ndata: [DONE]\n\n")


TEXT = _ereignis(reasoning_content="kurz") + _ereignis(content="Hallo") + _ereignis(content=" Mensch.") + _schluss("stop")
RUF = _ereignis(tool_calls=[{"index": 0, "function": {"name": "run_commands", "arguments": "{}"}}]) + _schluss("tool_calls")
KREIS = "kreis"  # denkt, bis jemand auflegt
STUMM = _ereignis(reasoning_content="Was sage ich ihm?") + _ereignis(content="\n\n") + _schluss("stop")
LANG = (_ereignis(reasoning_content="x" * 5 * GRENZE), TEXT)  # ein Tupel kommt Stück für Stück, mit einer Pause dazwischen


def _warten(fertig, sekunden):
    ende = time.monotonic() + sekunden
    while not fertig() and time.monotonic() < ende:
        time.sleep(0.005)
    return fertig()


class _LmStudio(http.server.BaseHTTPRequestHandler):
    antworten: ClassVar[list] = []
    gesehen: ClassVar[list] = []
    kreise: ClassVar[list] = []
    aufgelegt: ClassVar[list] = []

    def log_message(self, format, *args):
        pass

    def do_POST(self):
        self.gesehen.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
        if not _warten(lambda: len(self.aufgelegt) >= len(self.kreise), 2):
            self.aufgelegt.append("noch nicht, und schon kommt die nächste Anfrage")
        antwort = self.antworten.pop(0)
        if isinstance(antwort, int):
            self.send_error(antwort)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        if antwort != KREIS:
            for stueck in antwort if isinstance(antwort, tuple) else (antwort,):
                self.wfile.write(stueck)
                self.wfile.flush()
                time.sleep(0.05)
            return
        self.kreise.append("ja")
        ende, denken = time.monotonic() + 8, _ereignis(reasoning_content="und noch einmal von vorn, " * 4)
        try:
            self.wfile.write(denken[:30])
            while time.monotonic() < ende:  # jedes Stück endet mitten in einem Ereignis, wie es im Netz vorkommt
                self.wfile.write(denken[30:] + denken[:30])
                self.wfile.flush()
                time.sleep(0.005)
        except OSError:
            self.aufgelegt.append("ja")


@pytest.fixture
def gespraech(monkeypatch):
    """Fragt den Vermittler der Reihe nach und liefert (was LM Studio sah, was Cline bekam, wo jemand auflegte)."""
    monkeypatch.delenv("WERKBANK_BERATER_DENKSTUFE", raising=False)
    monkeypatch.setattr(consultant, "DENKGRENZE", GRENZE)
    offen = []

    def fahren(antworten, fragen=("eins",), schluessel=None, **zusatz):
        klasse = type("LmStudio", (_LmStudio,), {"antworten": list(antworten), "gesehen": [], "kreise": [], "aufgelegt": []})
        ziel = http.server.ThreadingHTTPServer(("127.0.0.1", 0), klasse)
        threading.Thread(target=ziel.serve_forever, daemon=True).start()
        vermittler = consultant.starte(f"http://127.0.0.1:{ziel.server_address[1]}", None, port=0, schluessel=schluessel,
                                       modell="qwen/probe" if schluessel else None)
        offen.extend([vermittler, ziel])
        bekommen = []
        for text in fragen:
            koerper = json.dumps({"model": "m", "stream": True, "messages": [{"role": "user", "content": text}], **zusatz})
            leitung = http.client.HTTPConnection("127.0.0.1", vermittler.server_address[1], timeout=20)
            leitung.request("POST", "/v1/chat/completions", koerper.encode("utf-8"), {"Content-Type": "application/json"})
            antwort = leitung.getresponse()
            assert antwort.status == 200
            bekommen.append(antwort.read())
            leitung.close()
        return klasse.gesehen, bekommen, klasse.aufgelegt

    yield fahren
    for server in offen:
        server.shutdown()
        server.server_close()


def test_er_bricht_ab_und_fragt_dasselbe_mit_weniger_denken(gespraech, capsys):
    gesehen, (strom,), aufgelegt = gespraech([KREIS, (_ereignis(reasoning_content="Der zweite Anlauf"), TEXT)])
    assert [g["reasoning_effort"] for g in gesehen] == ["medium", "low"]
    assert {**gesehen[0], "reasoning_effort": "low"} == gesehen[1], "sonst ist die Anfrage dieselbe"
    lage = consultant.auswertung(strom)
    assert lage["text"].endswith("Hallo Mensch.") and lage["text"].count("Hallo") == 1 and lage["grund"] == "stop"
    assert lage["denken"] == 0 and strom.count(b"data: [DONE]") == 1
    assert aufgelegt == ["ja"], "erst legt er auf, dann fragt er neu; sonst rechnet LM Studio an beidem"
    fehler = capsys.readouterr().err
    assert fehler.count("WARNING [consultant] Der Berater verrennt sich beim Denken.") == 1 and "Denkstufe low (Kit-BL-811)" in fehler
    assert "Antwort leer" not in fehler and "8 Token, davon 3 Denken, Denkstufe low" in fehler


def test_zweimal_verrannt_dann_ohne_denken(gespraech, capsys):
    gesehen, (strom,), aufgelegt = gespraech([KREIS, KREIS, RUF])
    assert [g["reasoning_effort"] for g in gesehen] == ["medium", "low", "none"] and aufgelegt == ["ja", "ja"]
    assert consultant.auswertung(strom)["aufrufe"] == [("run_commands", "{}")]
    assert capsys.readouterr().err.count("verrennt sich") == 2


@pytest.mark.parametrize("antwort", [
    (_ereignis(reasoning_content="x" * GRENZE), TEXT),
    (_ereignis(content="Ich fange an."), _ereignis(reasoning_content="x" * 5 * GRENZE), _schluss("stop")),
    (_ereignis(tool_calls=[{"index": 0, "function": {"name": "editor", "arguments": "{}"}}]),
     _ereignis(reasoning_content="x" * 5 * GRENZE), _schluss("tool_calls"))])
def test_bis_zur_grenze_und_wer_schon_antwortet_bleibt_ungestoert(gespraech, antwort, capsys):
    gesehen, (strom,), _ = gespraech([antwort])
    assert len(gesehen) == 1 and strom.endswith(b"data: [DONE]\n\n") and "verrennt" not in capsys.readouterr().err


@pytest.mark.parametrize("zusatz", [{"reasoning_effort": "medium"}, {"schluessel": "sk-probe"}])
def test_eine_eigene_denkstufe_und_openrouter_bleiben(gespraech, zusatz):
    gesehen, (strom,), _ = gespraech([LANG], **zusatz)
    assert len(gesehen) == 1 and consultant.auswertung(strom)["text"].endswith("Hallo Mensch.")


@pytest.mark.parametrize("wahl, stufe", [("aus", None), ("high", "high")])
def test_ohne_denkstufe_und_mit_high_bricht_er_nicht_ab(gespraech, monkeypatch, wahl, stufe):
    monkeypatch.setenv("WERKBANK_BERATER_DENKSTUFE", wahl)
    gesehen, _, _ = gespraech([LANG])
    assert len(gesehen) == 1 and gesehen[0].get("reasoning_effort") == stufe


def test_bis_er_dem_menschen_antwortet_geht_es_mit_low_weiter(gespraech):
    gesehen, _, _ = gespraech([KREIS, RUF, RUF, TEXT, TEXT], ["eins", "zwei", "drei", "vier"])
    assert [g["reasoning_effort"] for g in gesehen] == ["medium", "low", "low", "low", "medium"]


@pytest.mark.parametrize("zweite", [503, None])
def test_der_zweite_anlauf_kommt_nicht_zustande(gespraech, monkeypatch, zweite):
    """LM Studio lehnt ab, oder es ist nicht mehr da: Cline bekommt einen Fehler und wartet nicht."""
    if zweite is None:
        echt, rufe = consultant._verbindung, []

        def verbindung(ort, frist):
            rufe.append(ort)
            return echt(ort if len(rufe) == 1 else urllib.parse.urlsplit("http://127.0.0.1:1"), frist)
        monkeypatch.setattr(consultant, "_verbindung", verbindung)
    _, (strom,), _ = gespraech([KREIS, zweite])
    fehler = json.loads(strom.rstrip().rsplit(b"data: ", 1)[1])["error"]["message"]
    assert ("antwortete mit 503" if zweite else "nicht erreichbar") in fehler


# --- BL-837: zu Ende gedacht und nichts gesagt ------------------------------------------------------------------------

@pytest.mark.parametrize("antwort", [TEXT, RUF])
def test_sagt_er_nichts_fragt_das_kit_gleich_noch_einmal(gespraech, antwort, capsys):
    gesehen, (strom,), _ = gespraech([STUMM, antwort])
    assert [g["reasoning_effort"] for g in gesehen] == ["medium", "low"]
    assert {**gesehen[0], "reasoning_effort": "low"} == gesehen[1], "sonst ist die Anfrage dieselbe"
    lage, soll = consultant.auswertung(strom), consultant.auswertung(antwort)
    assert lage["text"].strip().endswith(soll["text"]) and (lage["aufrufe"], lage["grund"]) == (soll["aufrufe"], soll["grund"])
    assert strom.count(b"finish_reason") == strom.count(b"data: [DONE]") == 1, "Cline sieht ein Ende, nicht zwei"
    fehler = capsys.readouterr().err
    assert fehler.count("Der Berater hat zu Ende gedacht und nichts gesagt.") == 1 and "Denkstufe low (Kit-BL-837)" in fehler
    assert "verrennt sich" not in fehler and "Antwort leer" not in fehler


def test_erst_stumm_dann_verrannt_dann_ohne_denken(gespraech):
    gesehen, (strom,), aufgelegt = gespraech([STUMM, KREIS, TEXT])
    assert [g["reasoning_effort"] for g in gesehen] == ["medium", "low", "none"] and aufgelegt == ["ja"]
    assert consultant.auswertung(strom)["text"].strip().endswith("Hallo Mensch.")


def test_bleibt_er_dreimal_stumm_hoert_das_kit_auf(gespraech):
    gesehen, (strom,), _ = gespraech([STUMM, STUMM, STUMM])
    assert len(gesehen) == 3 and consultant.stumm(consultant.auswertung(strom))
    assert strom.count(b"data: [DONE]") == 1, "Cline bekommt ein Ende und wartet nicht"


@pytest.mark.parametrize("antwort, zusatz", [
    (STUMM, {"reasoning_effort": "low"}), (STUMM, {"schluessel": "sk-probe"}),
    (_ereignis(reasoning_content="x") + _schluss("length"), {}),
    (_ereignis(reasoning_content="x"), {})])
def test_wo_das_kit_nicht_nachfragt(gespraech, antwort, zusatz):
    """Eine eigene Denkstufe, OpenRouter, das Ende des Fensters (Kit-BL-430) und ein Strom, der abreißt."""
    gesehen, _, _ = gespraech([antwort], **zusatz)
    assert len(gesehen) == 1
