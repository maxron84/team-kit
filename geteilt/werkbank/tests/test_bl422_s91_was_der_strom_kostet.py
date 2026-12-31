"""Welle S91 (Kit-BL-422): Was das lokale Modell an Strom kostet, sagt das Kit selbst.

Der Owner am 2026-12-11: „Mir fällt gerade ein, wie wird lokal abgerechnet? kWh? Wenn ja, Grundlage?“ und „Die Kosten
pro kWh sollen pro lokalem Projekt bestimmt werden, Standard sind 35 Cent.“ Am 2026-12-27: „Außerdem brauche ich Hilfe
bei der Kostenaufstellung des lokalen Teamkits, also die Energiekosten, wo finde ich diese? Steht es im Howto?“ Bis
dahin maß nur der Benchmark, und gebucht wurde nichts.

Geprüft: Jede Anfrage an das Modell auf diesem Rechner und jedes Laden zählt, auch wenn sie scheitert, eine an
OpenRouter nicht; jede Messung steht in genau einer Zeile des Protokolls, im Commit eines Baus und in stand; der
Vermittler bucht die Gespräche; die Aufstellung rechnet richtig, sagt, was fehlt, und nimmt einen neuen Preis.
"""
import http.server
import json
import sys
import threading
import time
import urllib.request
from pathlib import Path
from types import SimpleNamespace

import pytest

import bau
import benchmark
import consultant
import kitpfade
import lmrest
import lmsteuerung
import openrouter
import protokoll
import stand
import strom
import werkbank
from attrappe_server import Attrappe
from test_bl487_s43_handabnahme import _kaskade

WURZEL = Path(__file__).resolve().parents[3]
WH = 3_600_000  # Millijoule
TOML = ('[techstack]\nstack = "python"\n\n# benchmark: der Preis\n[benchmark]\nstrompreis = 0.35\n\n'
        '[stresstest]\nhwinfo = ""\n')


@pytest.fixture
def karte(tmp_path, monkeypatch):
    """Ein Zähler in einer Datei; karte(wh) lässt ihn weiterlaufen. Was andere Tests im selben Prozess gemessen haben,
    zählt nicht mit."""
    datei = tmp_path / "zaehler"
    datei.write_text("1000", encoding="utf-8")
    monkeypatch.setenv(strom.SCHALTER, str(datei))
    monkeypatch.setitem(strom._OFFEN, "wh", 0.0)
    monkeypatch.setitem(strom._OFFEN, "s", 0.0)
    monkeypatch.setitem(strom._OFFEN, "zaehlt", False)
    monkeypatch.setitem(strom._OFFEN, "prozessor", None)
    monkeypatch.setitem(strom._OFFEN, "quelle", "")
    return lambda wh: datei.write_text(str(int(datei.read_text(encoding="utf-8")) + round(wh * WH)), encoding="utf-8")


@pytest.fixture
def verbraucht(karte, monkeypatch):
    """Der Zähler läuft mit jeder Anfrage an die Attrappe um 2 Wh weiter. Jede dauert 10 ms: Gebucht werden Sekunden
    mit zwei Stellen, und zwei Anfragen in zusammen unter 5 ms ergäben 0 (Welle S92, Kit-BL-645)."""
    echt = Attrappe._antworte

    def mit(self, handler):
        karte(2)
        time.sleep(0.01)
        return echt(self, handler)

    monkeypatch.setattr(Attrappe, "_antworte", mit)


# --- messen -----------------------------------------------------------------------------------------------------------

def test_ohne_zaehler_gibt_es_keine_zahl(tmp_path, monkeypatch):
    assert strom.zaehler() is None, "im Test ist der Zähler der Karte aus"
    with strom.messen():
        pass
    assert strom.Messung().wert()[0] is None
    monkeypatch.setenv(strom.SCHALTER, str(tmp_path / "gibt-es-nicht"))
    assert strom.zaehler() is None
    (tmp_path / "kaputt").write_text("viel", encoding="utf-8")
    monkeypatch.setenv(strom.SCHALTER, str(tmp_path / "kaputt"))
    assert strom.zaehler() is None


def test_ohne_treiber_gibt_es_keine_karte(monkeypatch):
    monkeypatch.delenv(strom.SCHALTER)
    monkeypatch.setattr(strom, "BIBLIOTHEKEN", ("gibt-es-nicht.so.1",))
    monkeypatch.setattr(strom, "_KARTEN", {"geladen": False, "nvml": None, "griffe": []})
    assert strom.zaehler() is None


class _Nvml:
    """Zwei Karten; die zweite zählt nicht (Rückgabe 3, nicht unterstützt)."""

    def nvmlInit_v2(self):
        return 0

    def nvmlDeviceGetCount_v2(self, zeiger):
        zeiger._obj.value = 2
        return 0

    def nvmlDeviceGetHandleByIndex_v2(self, i, zeiger):
        zeiger._obj.value = i + 1
        return 0

    def nvmlDeviceGetTotalEnergyConsumption(self, griff, zeiger):
        zeiger._obj.value = 5 * WH
        return 0 if griff.value == 1 else 3


def test_der_zaehler_der_karte(monkeypatch):
    monkeypatch.delenv(strom.SCHALTER)
    monkeypatch.setattr(strom, "_KARTEN", {"geladen": False, "nvml": None, "griffe": []})
    monkeypatch.setattr(strom.ctypes, "CDLL", lambda name: _Nvml())
    assert strom.zaehler() == 5 * WH
    assert len(strom._KARTEN["griffe"]) == 2
    monkeypatch.setattr(strom.ctypes, "CDLL", lambda name: pytest.fail("geladen wird einmal je Prozess"))
    assert strom.zaehler() == 5 * WH


def test_jede_messung_steht_in_genau_einer_zeile(karte):
    assert strom.abholen() == (None, None, None), "vor der ersten Messung ist es unbekannt, nicht 0"
    with strom.messen():
        karte(1.5)
    with pytest.raises(ValueError), strom.messen():
        karte(0.25)
        raise ValueError("die Antwort war leer; der Strom ist trotzdem weg")
    assert strom.offen()[0] == 1.75 and strom.offen()[0] == 1.75
    assert strom.abholen()[0] == 1.75
    assert strom.abholen() == (0.0, 0.0, None), "dieselbe Messung zählt nicht zweimal, und gemessen ist gemessen"


def test_ein_neu_gestarteter_treiber_macht_keine_falsche_zahl(karte):
    messung = strom.Messung()
    karte(-0.0001)
    assert messung.wert()[0] is None


@pytest.mark.parametrize("url, hier", [("http://127.0.0.1:1234", True), ("http://localhost:1234/v1", True),
                                       ("http://[::1]:1234", True), ("http://192.168.1.7:1234", False),
                                       (openrouter.URL, False), ("", False), ("http://[kaputt", False)])
def test_nur_diese_karte(url, hier):
    assert strom.hier(url) is hier


def test_jede_anfrage_ans_modell_zaehlt(verbraucht, tmp_path):
    with Attrappe() as lm:
        lmrest.auftrag(lm.url, "lokal/m", "Hallo")
        assert strom.offen()[0] == 2.0
        lmrest.auftrag(lm.url, "anbieter/m", "Hallo", schluessel="k")
        assert strom.offen()[0] == 2.0, "über OpenRouter rechnet nicht diese Karte"
    with Attrappe(modus="ohne_done") as lm, pytest.raises(lmrest.AntwortUnbrauchbar):
        lmrest.auftrag(lm.url, "lokal/m", "Hallo")
    protokoll.anhaengen(tmp_path, quelle="plans/p.md#stufe-1", art="bau", modell="lokal/m", ergebnis="ok", exit=0)
    protokoll.anhaengen(tmp_path, quelle="plans/p.md", art="plan", ergebnis="ok", exit=0)
    zeilen = protokoll.lies(tmp_path)
    assert [z["karte_wh"] for z in zeilen] == [4.0, 0.0], "auch die unbrauchbare Antwort hat Strom gekostet"
    assert zeilen[0]["karte_s"] > 0


def test_das_laden_zaehlt(karte, monkeypatch):
    monkeypatch.setattr(lmsteuerung, "_lms", lambda *a, **k: karte(0.5))
    lmsteuerung.laden("lms", "lokal/m")
    assert strom.offen()[0] == 0.5


# --- wo es steht ------------------------------------------------------------------------------------------------------

def test_der_commit_eines_baus_nennt_den_strom(karte):
    auftrag = SimpleNamespace(stufe=3, titel="Titel", plan="plans/p.md")
    assert "Werkbank-Strom" not in bau._nachricht(auftrag, 0.0, [], ["lokal/m"])
    with strom.messen():
        karte(3.456)
    text = bau._nachricht(auftrag, 0.0, [], ["lokal/m"])
    assert text.endswith("Werkbank-Token: prompt 0, ausgabe 0, denken 0\nWerkbank-Strom: 3.46 Wh (nur die Karte)\n")


def test_stand_nennt_die_kosten_der_fertigen_kaskade(git_repo, monkeypatch, capsys):
    plan = _kaskade(git_repo, 1)
    notizen = git_repo / "notizen"
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(notizen))
    zeile = {"quelle": f"{plan}#stufe-1", "art": "bau", "modell": "lokal/m", "ergebnis": "ok", "exit": 0}
    protokoll.anhaengen(notizen, **zeile, karte_wh=180.0, karte_s=1800)
    capsys.readouterr()
    satz = ("Strom der Kaskade 1: 0,18 kWh, rund 6,3 Cent (nur die Grafikkarte). Sag es dem Menschen in einem Satz, "
            "wenn du ihm die Kaskade vorlegst; die ganze Aufstellung zeigt werkbank.py strom (Kit-BL-422).")
    assert stand.stand(git_repo) == 0
    assert satz in capsys.readouterr().out.split("\n")
    (git_repo / "werkbank.toml").write_text("[benchmark]\nstrompreis = 99\n", encoding="utf-8")
    assert stand.stand(git_repo) == 0, "ein falscher Preis hält stand nicht auf"
    assert "Strom der Kaskade" not in capsys.readouterr().out
    (git_repo / "werkbank.toml").unlink()
    (git_repo / "plans/kaskade-1-abschluss.md").unlink()
    assert stand.stand(git_repo) == 0
    assert "Strom der Kaskade" not in capsys.readouterr().out, "erst, wenn sie fertig ist"


# --- die Gespräche ----------------------------------------------------------------------------------------------------

class _LmStudio(http.server.BaseHTTPRequestHandler):
    karte = None

    def log_message(self, *a):
        pass

    def do_GET(self):
        self._senden(b'{"data": []}')

    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        type(self).karte(3)
        self._senden(b'{"choices": [{"message": {"content": "Hallo."}}]}')

    def _senden(self, daten):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(daten)))
        self.end_headers()
        self.wfile.write(daten)


def _fragen(port, pfad="/v1/chat/completions"):
    koerper = json.dumps({"messages": [{"role": "user", "content": "Hallo"}]}).encode("utf-8")
    anfrage = urllib.request.Request(f"http://127.0.0.1:{port}{pfad}", data=koerper,
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(anfrage, timeout=10) as antwort:
        return antwort.read()


@pytest.fixture
def lm_studio(karte):
    _LmStudio.karte = staticmethod(karte)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _LmStudio)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()


@pytest.mark.parametrize("schluessel, gebucht", [(None, [3.0, 3.0]), ("k", [])])
def test_der_vermittler_bucht_die_gespraeche(lm_studio, tmp_path, monkeypatch, schluessel, gebucht):
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path / "notizen"))
    server = consultant.starte(lm_studio, None, port=0, schluessel=schluessel)
    pfad = None
    fahrer = consultant.Fahrer(tmp_path)
    try:
        pfad = consultant._fahrer_anbinden(server, fahrer, tmp_path)
        port = server.server_address[1]
        for _ in range(2):
            _fragen(port)
        urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/models", timeout=10).read()
    finally:
        consultant._fahrer_abbauen(pfad, fahrer)
        server.shutdown()
        server.server_close()
    zeilen = strom._zeilen(tmp_path / "notizen/consultant/stromverbrauch.jsonl")
    assert [z["karte_wh"] for z in zeilen] == gebucht
    assert consultant._Vermittler.gespraech is None, "nur dieser Vermittler bucht"


def test_ein_vermittler_ohne_server_bucht_auch_die_vergebliche_anfrage(karte, tmp_path, monkeypatch):
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path / "notizen"))
    server = consultant.starte("http://127.0.0.1:9", None, port=0)
    server.RequestHandlerClass.gespraech = gespraech = strom.Gespraech(tmp_path / "notizen")
    try:
        with pytest.raises(urllib.error.HTTPError):
            _fragen(server.server_address[1])
    finally:
        server.shutdown()
        server.server_close()
    assert gespraech.laufen == 0, "sonst zählte die nächste Anfrage die Zeit dazwischen mit"


def test_zwei_anfragen_zugleich_zaehlen_einmal(karte, tmp_path, capsys):
    gespraech = strom.Gespraech(tmp_path)
    gespraech.rein()
    karte(1)
    gespraech.rein()
    karte(1)
    gespraech.raus()
    assert not gespraech.datei.exists()
    karte(1)
    gespraech.raus()
    (zeile,) = strom._zeilen(gespraech.datei)
    assert zeile["karte_wh"] == 3.0 and zeile["zeit"]
    (tmp_path / "datei").write_text("", encoding="utf-8")
    kaputt = strom.Gespraech(tmp_path / "datei")
    kaputt.rein()
    kaputt.raus()
    assert "[strom] nicht gebucht" in capsys.readouterr().err, "das Gespräch geht weiter"


# --- die Aufstellung --------------------------------------------------------------------------------------------------

def _projekt(ordner, monkeypatch, eintraege, gespraeche=(), toml=TOML):
    monkeypatch.setenv("WERKBANK_NOTIZEN", "notizen")
    notizen = ordner / "notizen"
    (notizen / "consultant").mkdir(parents=True)
    (notizen / "protokoll.jsonl").write_text("".join(json.dumps(e) + "\n" for e in eintraege) + "kaputt\n",
                                             encoding="utf-8")
    if gespraeche:
        (notizen / "consultant/stromverbrauch.jsonl").write_text(
            "".join(json.dumps({"karte_wh": wh, "karte_s": s}) + "\n" for wh, s in gespraeche), encoding="utf-8")
    if toml:
        (ordner / "werkbank.toml").write_text(toml, encoding="utf-8")
    return ordner


def _zeile(quelle, art, wh, s, modell="lokal/m"):
    return {"quelle": quelle, "art": art, "modell": modell, "sekunden": s, "karte_wh": wh, "karte_s": s}


ZWEI = [_zeile("plans/team-kaskade-1-start.md#schnitt", "plan", 100.0, 1020),
        _zeile("plans/team-kaskade-1-start.md#stufe-1", "bau", 10.0, 102),
        _zeile("plans/team-kaskade-1-start.md#punkt-1", "harry", 20.0, 200),
        _zeile("plans/frank/hm-1.md#stufe-1", "bau", 5.0, 50),
        _zeile("plans/team-kaskade-2-mehr.md#schnitt", "plan", 60.0, 600),
        _zeile("plans/team-kaskade-2-mehr.md#punkt-1", "marv", 4.0, 40)]


def test_die_aufstellung(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(_projekt(tmp_path, monkeypatch, ZWEI, [(150.0, 1500), (151.0, 1510)]))
    assert werkbank.main(["strom"]) == 0
    assert capsys.readouterr().out == (
        "Strom dieses Projekts, der ganze Rechner; 1 kWh kostet 35 Cent.\n\n"
        "                  Zeit       Strom      Kosten\n"
        "Kaskade 1       23 min    0,14 kWh    4,7 Cent\n"
        "Kaskade 2       11 min   0,064 kWh    2,2 Cent\n"
        "Gespräche       50 min    0,30 kWh   10,5 Cent\n"
        "Zusammen    1 h 24 min    0,50 kWh   17,5 Cent\n\n"
        "Wofür: Gespräche 10,5 Cent, Planen 5,6 Cent, Prüfen 0,8 Cent, Bauen 0,3 Cent, Fehler beheben 0,2 Cent.\n"
        "Nur die Grafikkarte zählen 8 Einträge: von vor Welle S97, oder den Prozessor zählt hier niemand.\n"
        "Nicht dabei: der Bildschirm, das Einrichten und die Updates des Kits, und die Zeit, in der der Rechner auf dich "
        "wartet; dann braucht er grob 0,1 kWh je Stunde, das sind rund 3,5 Cent.\n"
        "Dein Strom kostet etwas anderes? Sag dem Berater: „Mein Strom kostet 31 Cent.“ Von Hand: "
        f"{kitpfade.PYTHON} team/werkbank/werkbank.py strom 31\n")


@pytest.mark.parametrize("art, wofuer", [
    ("plan", "Planen"), ("aushaertung", "Tests schreiben"), ("bau", "Bauen"), ("harry", "Prüfen"), ("marv", "Prüfen"),
    ("durchsicht", "Prüfen"), ("axel", "Ursachen suchen"), ("abschluss", "Abschluss"), ("probe", "Proben"),
    ("refactoring", "Sonstiges")])
def test_jede_arbeit_hat_einen_namen(art, wofuer):
    """An echten Zeilen gesehen: „Sonstiges 7,4 Cent“ war das Schreiben der Tests."""
    assert strom._arbeit(_zeile("plans/team-kaskade-1-start.md#stufe-1", art, 1.0, 1)) == wofuer


def test_was_nicht_gemessen_ist_steht_da(tmp_path, monkeypatch, capsys):
    ohne = [dict(_zeile("plans/team-kaskade-1-start.md#schnitt", "plan", None, 60)),
            {"quelle": "plans/team-kaskade-1-start.md", "art": "plan", "modell": None, "sekunden": 200.0},
            _zeile("plans/team-kaskade-1-start.md#stufe-1", "bau", None, 30, modell="openrouter/x")]
    monkeypatch.chdir(_projekt(tmp_path / "a", monkeypatch, ohne))
    assert werkbank.main(["strom"]) == 0
    aus = capsys.readouterr().out
    assert "Zu keinem Lauf liegt eine Messung vor.\nNicht gemessen: 1 Lauf. Er ist älter als die Messung" in aus
    monkeypatch.chdir(_projekt(tmp_path / "b", monkeypatch, ohne + ZWEI))
    assert werkbank.main(["strom"]) == 0
    aus = capsys.readouterr().out
    assert "Nicht gemessen: 1 Lauf." in aus and "Zusammen" in aus
    monkeypatch.chdir(_projekt(tmp_path / "d", monkeypatch, ohne + ohne[:1]))
    assert werkbank.main(["strom"]) == 0
    assert "Nicht gemessen: 2 Läufe. Sie sind älter als die Messung" in capsys.readouterr().out
    monkeypatch.chdir(_projekt(tmp_path / "c", monkeypatch, []))
    assert werkbank.main(["strom"]) == 0
    aus = capsys.readouterr().out
    assert "Noch ist nichts gemessen." in aus and "Nicht gemessen" not in aus


def test_eine_zeile_ohne_kaskade_gehoert_zur_letzten():
    gruppen = strom.je_kaskade([{"quelle": "src/a.py"}, *ZWEI, {"quelle": "plans/frank/hm-2.md#stufe-1"}, {}])
    assert {n: len(g) for n, g in gruppen.items()} == {0: 1, 1: 4, 2: 4}


@pytest.mark.parametrize("wh, preis, text", [(180, 0.35, "6,3 Cent"), (0, 0.35, "0,0 Cent"), (2856, 0.35, "1,00 Euro"),
                                             (2850, 0.35, "99,8 Cent"), (5000, 0.4, "2,00 Euro")])
def test_kosten_in_cent_oder_euro(wh, preis, text):
    assert strom.kosten_text(wh, preis) == text


@pytest.mark.parametrize("s, text", [(20, "20 s"), (95, "2 min"), (3540, "59 min"), (3600, "1 h 00 min"),
                                     (11000, "3 h 03 min")])
def test_die_zeit(s, text):
    assert strom.dauer_text(s) == text


# --- der Preis --------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("worte, eintrag, satz", [
    (["31"], "strompreis = 0.31", "31 Cent"), (["31,5"], "strompreis = 0.315", "31,5 Cent"),
    (["28.75", "Cent"], "strompreis = 0.2875", "28,75 Cent"), (["40ct"], "strompreis = 0.4", "40 Cent"),
    (["100"], "strompreis = 1.0", "100 Cent")])
def test_ein_neuer_preis_fuer_dieses_projekt(tmp_path, monkeypatch, capsys, worte, eintrag, satz):
    monkeypatch.chdir(_projekt(tmp_path, monkeypatch, ZWEI))
    assert werkbank.main(["strom", *worte]) == 0
    aus = capsys.readouterr().out
    assert aus.startswith(f"Gilt ab jetzt für dieses Projekt: {satz} je kWh (werkbank.toml, [benchmark] strompreis). "
                          "Committe werkbank.toml.\n\nStrom dieses Projekts, der ganze Rechner; 1 kWh kostet "
                          f"{satz}.\n")
    assert (tmp_path / "werkbank.toml").read_text(encoding="utf-8") == TOML.replace("strompreis = 0.35", eintrag)


@pytest.mark.parametrize("toml, neu", [
    ('[techstack]\nstack = "php"\n', '[techstack]\nstack = "php"\n\n[benchmark]\nstrompreis = 0.31\n'),
    ("[benchmark]  # der Preis\n\n[x]\na = 1\n", "[benchmark]  # der Preis\nstrompreis = 0.31\n\n[x]\na = 1\n"),
    ("[x]\nstrompreis = 9\n[benchmark]\n  strompreis=0.2 # alt\n",
     "[x]\nstrompreis = 9\n[benchmark]\nstrompreis = 0.31\n")])
def test_der_preis_steht_in_der_richtigen_tabelle(tmp_path, toml, neu):
    (tmp_path / "werkbank.toml").write_text(toml, encoding="utf-8")
    assert strom.preis_setzen(tmp_path, "31") == 0.31
    assert (tmp_path / "werkbank.toml").read_text(encoding="utf-8") == neu
    assert benchmark.strompreis(tmp_path) == 0.31


@pytest.mark.parametrize("angabe", ["viel", "0", "0,5", "1001", "-3", "0.31 Euro", "31,555", ""])
def test_kein_preis(tmp_path, monkeypatch, capsys, angabe):
    monkeypatch.chdir(_projekt(tmp_path, monkeypatch, ZWEI))
    assert werkbank.main(["strom", "--", angabe]) == 3
    fehler = capsys.readouterr()
    assert "ist kein Preis: erlaubt sind 1 bis 1000 Cent je kWh, etwa 31 oder 31,5" in fehler.err and not fehler.out
    assert (tmp_path / "werkbank.toml").read_text(encoding="utf-8") == TOML


def test_ohne_oder_mit_kaputter_werkbank_toml(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(_projekt(tmp_path, monkeypatch, ZWEI, toml=None))
    assert werkbank.main(["strom"]) == 0 and "1 kWh kostet 35 Cent." in capsys.readouterr().out, "die Vorgabe"
    assert werkbank.main(["strom", "31"]) == 3 and "werkbank.toml fehlt" in capsys.readouterr().err
    (tmp_path / "werkbank.toml").write_text("[benchmark]\nstrompreis = 0\n", encoding="utf-8")
    assert werkbank.main(["strom"]) == 3 and "erlaubt über 0 bis 10" in capsys.readouterr().err


def test_die_hilfe_nennt_den_befehl():
    block = werkbank.HILFE_ENDE.split("  strom [<cent>]", 1)[1].split("  datenbank ", 1)[0]
    assert "der ganze Rechner" in block and "steckdose 85" in block and "strom 31,5" in block and "0.35 Euro" in block
    assert strom.SCHALTER in werkbank.HILFE_ENDE


# --- was der Mensch und der Berater davon wissen ----------------------------------------------------------------------

def _aus_dem_kit(pfad):
    datei = WURZEL / pfad
    if not datei.is_file():
        pytest.skip(f"{pfad} gibt es nur im Kit")
    return " ".join(datei.read_text(encoding="utf-8").split())


def test_der_berater_weiss_wo_die_kosten_stehen():
    text = _aus_dem_kit("bootstrap/consultant.md")
    satz = text.split("- **Er fragt nach Kosten oder Strom:**", 1)[1].split(" - **", 1)[0]
    assert "`werkbank.py strom`" in satz and "`strom 31`" in satz and "`werkbank.toml`" in satz


def test_das_howto_hat_einen_abschnitt():
    text = _aus_dem_kit("doku/howto-lokal-mit-cline.md")
    teil = text.split("### Was der Strom kostet", 1)[1].split("### ", 1)[0]
    for wort in ("python3 team/werkbank/werkbank.py strom", "35 Cent", "strom 31", "Was hat das an Strom gekostet?",
                 "Für den Rest gibt es keinen Zähler"):
        assert wort in teil, wort


@pytest.mark.skipif(sys.platform == "win32", reason="nvidia-smi und der Zähler dieser Maschine")
def test_nur_ansehen_die_echte_karte(monkeypatch):
    """Auf einer Maschine mit NVIDIA-Karte wächst der echte Zähler; ohne sie gibt es keine Zahl."""
    monkeypatch.delenv(strom.SCHALTER)
    monkeypatch.setattr(strom, "_KARTEN", {"geladen": False, "nvml": None, "griffe": []})
    erst = strom.zaehler()
    if erst is None:
        pytest.skip("keine Karte, die ihren Strom zählt")
    assert strom.zaehler() >= erst > 0
