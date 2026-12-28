"""Welle S96 (Kit-BL-694): Anfragen zugleich und im Voraus. Im Feld wartete die CPU, weil das Modell eine Antwort nach
der anderen schrieb, und die Karte stand, während das Kit Tests fuhr. Hier antwortet kein Modell: Karte steht für die
Karte, sie hält jede Anfrage fest, bis der Test sie freigibt."""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace

import pytest

import lmrest
import lmsteuerung
import openrouter
import strom
import zugleich
from modellwahl import MODELL_GROSS, MODELL_TURBO

FRIST = 5  # Sekunden; nur ein Fehler braucht sie


def warte(bedingung):
    ende = time.monotonic() + FRIST
    while not bedingung():
        assert time.monotonic() < ende, "Frist"
        time.sleep(0.005)


class Karte:
    """Steht für lmrest.auftrag: offen sind die Texte, an denen es gerade schreibt."""

    def __init__(self):
        self.offen, self.gefragt, self.hoechstens, self.frei = [], [], 0, {}
        self.fehler, self.modelle, self.namen = {}, [], []

    def fertig(self, text):
        self.frei.setdefault(text, threading.Event()).set()

    def __call__(self, url, modell, text, begleiter=None, max_tokens=None, denkstufe="low", **werte):
        self.gefragt.append(text)
        self.modelle.append(modell)
        self.namen.append(begleiter.name)
        self.offen.append(text)
        self.hoechstens = max(self.hoechstens, len(self.offen))
        ereignis = self.frei.setdefault(text, threading.Event())
        try:
            while not ereignis.wait(0.005):
                begleiter.stuecke += 1
                begleiter.bei_stueck()
                if begleiter.abgebrochen:
                    raise lmrest.Abgebrochen(text)
            if self.fehler.get(text):
                raise self.fehler[text].pop(0)
            return SimpleNamespace(text=f"Antwort auf {text}")
        finally:
            self.offen.remove(text)


class Sitzung:
    """Steht für lmsteuerung.Sitzung: lädt nichts, merkt sich, was geladen wurde."""

    def __init__(self, plaetze=3):
        self.zahl, self.geladen, self.weg = plaetze, [], []

    def modell(self, name):
        self.geladen.append(name)
        return 0.0

    def plaetze(self, name):
        return self.zahl if name == MODELL_TURBO else 1

    def abgestuerzt(self, name):
        return bool(self.weg) and self.weg.pop()


@pytest.fixture
def karte(monkeypatch):
    k = Karte()
    monkeypatch.setattr(lmrest, "auftrag", k)
    return k


@pytest.fixture
def betrieb(karte):
    b = zugleich.Betrieb("http://lm", Sitzung(), 3)
    yield b
    b.beenden()


def frage(b, text, **werte):
    return b.auftrag(MODELL_TURBO, text, **werte).text


def kette(b, name, *texte, rang=1):
    b.voraus(name, texte[0], lambda: [frage(b, t) for t in texte], rang)


def im_faden(funktion):
    """funktion als der Lauf, in einem Faden, damit der Test daneben weiterarbeiten kann."""
    ergebnis = {}
    faden = threading.Thread(target=lambda: ergebnis.setdefault("wert", funktion()), daemon=True)
    faden.start()

    def hole():
        faden.join(FRIST)
        assert not faden.is_alive(), "Frist"
        return ergebnis["wert"]
    return hole


# --- im Voraus -------------------------------------------------------------------------------------------------------

def test_drei_zugleich_und_der_lauf_nimmt_was_schon_da_ist(betrieb, karte):
    for n in range(1, 6):
        kette(betrieb, f"Punkt {n}", f"p{n}", rang=n)
    warte(lambda: len(karte.offen) == 3)
    assert sorted(karte.offen) == ["p1", "p2", "p3"]  # der kleinste Rang zuerst
    for n in range(1, 6):
        karte.fertig(f"p{n}")
    assert [frage(betrieb, f"p{n}") for n in range(1, 6)] == [f"Antwort auf p{n}" for n in range(1, 6)]
    assert sorted(karte.gefragt) == ["p1", "p2", "p3", "p4", "p5"] and karte.hoechstens == 3
    assert set(karte.namen) == {f"im Voraus: Punkt {n}" for n in range(1, 6)}


def test_die_zweite_frage_einer_kette_gilt_auch(betrieb, karte):
    kette(betrieb, "Test 1", "schreiben", "gegenlesen")
    karte.fertig("schreiben")
    karte.fertig("gegenlesen")
    assert frage(betrieb, "schreiben") == "Antwort auf schreiben"
    assert frage(betrieb, "gegenlesen") == "Antwort auf gegenlesen"
    assert karte.gefragt == ["schreiben", "gegenlesen"]


def test_fragt_der_lauf_dasselbe_noch_einmal_fragt_er_wirklich(betrieb, karte):
    kette(betrieb, "Test 1", "a")
    karte.fertig("a")
    frage(betrieb, "a")
    frage(betrieb, "a")  # ein zweiter Versuch will eine neue Antwort
    assert karte.gefragt == ["a", "a"]


def test_mit_anderer_denkstufe_oder_grenze_ist_es_eine_andere_frage(betrieb, karte):
    kette(betrieb, "Test 1", "a")
    karte.fertig("a")
    warte(lambda: karte.gefragt == ["a"] and not karte.offen)
    frage(betrieb, "a", denkstufe="xhigh")
    with lmrest.denkgrenze(500):
        frage(betrieb, "a")
    assert karte.gefragt == ["a"] * 3


def test_eine_geaenderte_vorlage_beginnt_die_kette_neu(betrieb, karte):
    kette(betrieb, "Test 1", "alt")
    kette(betrieb, "Test 2", "bleibt")
    warte(lambda: len(karte.offen) == 2)
    kette(betrieb, "Test 1", "neu")
    kette(betrieb, "Test 2", "bleibt")
    warte(lambda: sorted(karte.offen) == ["bleibt", "neu"])
    assert karte.gefragt.count("bleibt") == 1
    for text in ("alt", "neu", "bleibt"):
        karte.fertig(text)
    assert frage(betrieb, "neu") == "Antwort auf neu"


# --- Vorrang und Platz -----------------------------------------------------------------------------------------------

def test_der_lauf_bekommt_sofort_einen_platz_und_die_juengste_kommt_spaeter_noch_einmal(betrieb, karte):
    for n in (1, 2, 3):
        kette(betrieb, f"Punkt {n}", f"p{n}", rang=n)
        warte(lambda n=n: f"p{n}" in karte.offen)
        time.sleep(0.05)
    hole = im_faden(lambda: frage(betrieb, "eilig"))
    warte(lambda: "eilig" in karte.offen)
    assert sorted(karte.offen) == ["eilig", "p1", "p2"]  # p3 schrieb am kürzesten
    karte.fertig("eilig")
    assert hole() == "Antwort auf eilig"
    warte(lambda: "p3" in karte.offen)
    karte.fertig("p3")
    assert frage(betrieb, "p3") == "Antwort auf p3" and karte.gefragt.count("p3") == 2


def test_worauf_der_lauf_wartet_das_weicht_nicht(betrieb, karte):
    for n in (1, 2, 3):
        kette(betrieb, f"Punkt {n}", f"p{n}", rang=n)
        warte(lambda n=n: f"p{n}" in karte.offen)
        time.sleep(0.03)
    hole = im_faden(lambda: frage(betrieb, "p3"))
    time.sleep(0.05)
    anderer = im_faden(lambda: frage(betrieb, "eilig"))
    warte(lambda: "eilig" in karte.offen)
    assert sorted(karte.offen) == ["eilig", "p1", "p3"]
    for text in ("p3", "eilig"):
        karte.fertig(text)
    assert (hole(), anderer()) == ("Antwort auf p3", "Antwort auf eilig")
    assert karte.gefragt.count("p3") == 1


def test_was_zusammen_nicht_ins_fenster_passt_laeuft_nacheinander(betrieb, karte):
    gross = {n: str(n) + "x" * 3 * 20000 for n in (1, 2)}  # je rund 20.000 Token, das Fenster hat 45.056
    for n, text in gross.items():
        kette(betrieb, f"Punkt {n}", text, rang=n)
    warte(lambda: karte.offen)
    time.sleep(0.1)
    assert karte.offen == [gross[1]]
    for text in gross.values():
        karte.fertig(text)
    assert frage(betrieb, gross[2]).startswith("Antwort") and karte.hoechstens == 1


def test_waechst_eine_antwort_ueber_das_fenster_weicht_die_juengere(betrieb, karte, monkeypatch):
    monkeypatch.setitem(lmsteuerung.FENSTER, MODELL_TURBO, zugleich.RAND + 2 * zugleich.ANLAUF + 200)
    kette(betrieb, "Punkt 1", "p1", rang=1)
    warte(lambda: "p1" in karte.offen)
    time.sleep(0.05)
    kette(betrieb, "Punkt 2", "p2", rang=2)
    warte(lambda: "p2" in karte.offen)
    alt = next(b for b, (a, _) in betrieb.laufend.items() if a.kette.name == "Punkt 1")
    alt.stuecke += 2 * zugleich.ANLAUF  # der erste schreibt sehr lang
    warte(lambda: karte.offen == ["p1"])


def test_eine_grosse_anfrage_laedt_das_grosse_fenster_und_der_rest_wartet(betrieb, karte):
    kette(betrieb, "Punkt 1", "p1")
    warte(lambda: karte.offen == ["p1"])
    gross = "x" * 3 * 40000  # passt nicht in das Fenster des Turbos
    hole = im_faden(lambda: frage(betrieb, gross))
    warte(lambda: karte.offen == [gross])
    assert karte.modelle[-1] == MODELL_GROSS and betrieb.sitzung.geladen == [MODELL_GROSS]
    karte.fertig(gross)
    hole()
    karte.fertig("p1")
    assert frage(betrieb, "p1") == "Antwort auf p1"
    assert betrieb.sitzung.geladen == [MODELL_GROSS, MODELL_TURBO]


# --- wenn etwas schiefgeht -------------------------------------------------------------------------------------------

def test_der_fehler_einer_antwort_kommt_beim_lauf_an(betrieb, karte):
    karte.fehler["a"] = [lmrest.AntwortUnbrauchbar("keine Zahl", ergebnis="da")]
    kette(betrieb, "Test 1", "a")
    karte.fertig("a")
    with pytest.raises(lmrest.AntwortUnbrauchbar, match="keine Zahl"):
        frage(betrieb, "a")
    assert karte.gefragt == ["a"]
    assert frage(betrieb, "a") == "Antwort auf a"


def test_faellt_das_modell_aus_fragen_alle_noch_einmal_und_es_laedt_einmal(betrieb, karte):
    betrieb.sitzung.weg = [True]
    for text in ("a", "b"):
        karte.fehler[text] = [lmrest.AntwortUnbrauchbar("Strom abgebrochen")]
        kette(betrieb, f"Test {text}", text)
    warte(lambda: len(karte.offen) == 2)
    karte.fertig("a")
    karte.fertig("b")
    assert [frage(betrieb, t) for t in ("a", "b")] == ["Antwort auf a", "Antwort auf b"]
    assert sorted(karte.gefragt) == ["a", "a", "b", "b"] and betrieb.sitzung.geladen == [MODELL_TURBO]


def test_eine_kette_mit_einem_fehler_im_kit_haelt_den_lauf_nicht_auf(betrieb, karte, capsys):
    def kaputt():
        raise KeyError("x")
    betrieb.voraus("Test 1", "a", kaputt, 1)
    warte(lambda: not betrieb.faeden[0].is_alive())
    assert "im Voraus: Test 1: KeyError" in capsys.readouterr().err
    karte.fertig("a")
    assert frage(betrieb, "a") == "Antwort auf a"


def test_am_ende_bricht_alles_ab_was_niemand_mehr_braucht(betrieb, karte):
    for n in (1, 2, 3, 4):
        kette(betrieb, f"Punkt {n}", f"p{n}", rang=n)
    warte(lambda: len(karte.offen) == 3)
    start = time.monotonic()
    betrieb.beenden()
    assert time.monotonic() - start < zugleich.ENDE_S and karte.offen == [] and "p4" not in karte.gefragt
    assert not any(f.is_alive() for f in betrieb.faeden)


# --- wann es einen Betrieb gibt --------------------------------------------------------------------------------------

@pytest.fixture
def eine_sitzung(monkeypatch):
    """lmsteuerung.Sitzung als Attrappe; liefert die Liste der Sitzungen."""
    alle = []

    class S(Sitzung):
        def __init__(self, url=None):
            super().__init__(alle_plaetze[0])
            self.zu = False
            alle.append(self)

        def __enter__(self):
            return self

        def __exit__(self, *a):
            self.zu = True
            return False

    alle_plaetze = [3]
    monkeypatch.setattr(lmsteuerung, "Sitzung", S)
    monkeypatch.setenv("WERKBANK_ZUGLEICH", "3")
    alle.append(alle_plaetze)
    return alle


def test_ein_betrieb_fuer_den_ganzen_lauf(eine_sitzung, karte):
    with zugleich.betrieb("http://lm") as b:
        assert zugleich.laeuft() is b and b.plaetze == 3
        with openrouter.sitzung("http://lm") as s:  # ein Schritt des Laufs: dieselbe Sitzung, nichts neu geladen
            assert s.modell(MODELL_GROSS) == 0.0
            karte.fertig("a")
            assert openrouter.auftrag("http://lm", MODELL_GROSS, "a").text == "Antwort auf a"
        with zugleich.betrieb("http://lm") as innen:
            assert innen is None  # ein Lauf im Lauf bekommt keinen zweiten
        assert len(eine_sitzung) == 2 and not eine_sitzung[1].zu
    assert zugleich.laeuft() is None and eine_sitzung[1].zu and karte.modelle == [MODELL_TURBO]


def test_mit_einem_platz_wie_bisher(eine_sitzung, monkeypatch):
    eine_sitzung[0][0] = 1
    with zugleich.betrieb("http://lm") as b:
        assert b is None and eine_sitzung[1].zu  # die Sperre ist wieder frei
        assert zugleich.laeuft() is None and zugleich.teil() is None
    monkeypatch.setenv("WERKBANK_ZUGLEICH", "1")
    with zugleich.betrieb("http://lm") as b:
        assert b is None and len(eine_sitzung) == 2


def test_nie_ueber_openrouter(eine_sitzung, monkeypatch):
    monkeypatch.setenv(openrouter.SCHALTER, "1")
    with zugleich.betrieb("http://lm") as b:
        assert b is None and len(eine_sitzung) == 1


def test_ohne_lm_studio_meldet_es_der_schritt_wie_bisher(monkeypatch):
    monkeypatch.setenv("WERKBANK_ZUGLEICH", "3")
    with zugleich.betrieb(lmsteuerung.VORGABE_URL) as b:
        assert b is None
        with pytest.raises(lmsteuerung.LmStudioFehler), openrouter.sitzung(lmsteuerung.VORGABE_URL) as s:
            s.modell(MODELL_TURBO)


# --- über die echte Verbindung ---------------------------------------------------------------------------------------

@pytest.fixture
def langsam():
    """Ein Server, der ohne Ende Stücke schickt, bis die Verbindung schließt."""
    zu = threading.Event()

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_POST(self):
            self.rfile.read(int(self.headers["Content-Length"]))
            self.send_response(200)
            self.end_headers()
            try:
                while True:
                    self.wfile.write(b"data: " + json.dumps(
                        {"choices": [{"index": 0, "delta": {"content": "x"}}]}).encode() + b"\n\n")
                    self.wfile.flush()
                    time.sleep(0.01)
            except OSError:
                zu.set()

    server = ThreadingHTTPServer(("127.0.0.1", 0), H)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}", zu
    server.shutdown()
    server.server_close()


def test_abbrechen_schliesst_die_verbindung_und_schreibt_keine_notiz(langsam, tmp_path, capsys):
    url, zu = langsam
    begleiter = lmrest.Begleiter("im Voraus: Test 1")
    faden = threading.Thread(target=lambda: (time.sleep(0.2), begleiter.abbrechen()), daemon=True)
    faden.start()
    with pytest.raises(lmrest.Abgebrochen):
        lmrest.auftrag(url, "m", "Hallo", begleiter=begleiter)
    assert begleiter.stuecke > 3 and zu.wait(FRIST)  # LM Studio hört auf zu schreiben
    fehler = capsys.readouterr().err
    assert "im Voraus: Test 1: Anfrage an m" in fehler and "unbrauchbar" not in fehler
    assert not list((tmp_path / "protokoll-notizen").glob("*strom*"))


# --- der Strom -------------------------------------------------------------------------------------------------------

def test_der_strom_zaehlt_anfragen_zugleich_einmal(monkeypatch):
    stand = {"wh": 0.0}

    class Messung:
        def __init__(self):
            self.von = stand["wh"]

        def wert(self):
            return stand["wh"] - self.von, 1.0, None
    monkeypatch.setattr(strom, "Messung", Messung)
    monkeypatch.setattr(strom, "_OFFEN", {"wh": 0.0, "s": 0.0, "prozessor": None, "zaehlt": False})
    with strom.messen():
        stand["wh"] += 1
        with strom.messen():
            stand["wh"] += 2
        assert strom.offen()[0] == 3  # mitten in einer Anfrage im Voraus: bis hier
        stand["wh"] += 4
    assert strom.offen()[0] == 7
    stand["wh"] += 8  # niemand fragt: zählt nicht
    assert strom.offen()[0] == 7
