"""Welle S97 (Kit-BL-695): Die Stromkosten nennen den ganzen Rechner, nicht nur die Grafikkarte.

Der Owner am 2026-12-28: „Außerdem auch noch die lokale Kostenermittlung bitte auf das ganze System ausweiten, nicht nur
die GPU.“ Bis dahin zählte nur die Karte, und nur, solange das Modell antwortete: Prozessor, Mainboard und Netzteil
fehlten, und die Tests zwischen den Antworten auch.

Geprüft: der Prozessor, gemessen oder gerechnet, auf jedem der drei Wege; ein Befehl zählt von Anfang bis Ende, einmal,
auch wenn er einen zweiten startet; der Rest und die Aufstellung rechnen richtig; alte Zeilen bleiben, was sie sind; und
die Grundlast nach einem Messgerät an der Steckdose.
"""
import json
import os
import struct
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

import bau
import einstellungen
import kitpfade
import prozessor
import protokoll
import strom
import werkbank

WH = 3_600_000  # Millijoule


@pytest.fixture(autouse=True)
def _leer(monkeypatch):
    """Was andere Tests im selben Prozess gemessen haben, zählt nicht mit; und die Vorgaben dieses Rechners gelten."""
    for name, wert in {"wh": 0.0, "s": 0.0, "prozessor": None, "zaehlt": False, "quelle": ""}.items():
        monkeypatch.setitem(strom._OFFEN, name, wert)
    monkeypatch.delenv(strom.LAEUFT, raising=False)
    monkeypatch.setattr(einstellungen, "_GELTEND", (dict(einstellungen.VORGABE), None))


@pytest.fixture
def zaehler(tmp_path, monkeypatch):
    """Karte und Prozessor in einer Datei; zaehler(karte, prozessor) lässt sie um so viele Wh weiterlaufen."""
    datei = tmp_path / "zaehler"
    datei.write_text("1000\n2000\n", encoding="utf-8")
    monkeypatch.setenv(strom.SCHALTER, str(datei))

    def weiter(karte, kern):
        alt = [int(z) for z in datei.read_text(encoding="utf-8").split()]
        datei.write_text(f"{alt[0] + round(karte * WH)}\n{alt[1] + round(kern * WH)}\n", encoding="utf-8")
    return weiter


# --- der Prozessor ----------------------------------------------------------------------------------------------------

def _rapl(ordner, monkeypatch, stand, name="package-0"):
    ort = ordner / "intel-rapl:0"
    ort.mkdir(exist_ok=True)
    for datei, text in (("name", name), ("max_energy_range_uj", "1000000000"), ("energy_uj", str(stand))):
        (ort / datei).write_text(text + "\n", encoding="utf-8")
    monkeypatch.setattr(prozessor, "RAPL", str(ordner / "intel-rapl:*"))
    return ort / "energy_uj"


def _tabelle(watt, fassung=(2, 1)):
    return struct.pack("<HBB36xH78x", 120, *fassung, watt)


@pytest.mark.skipif(os.name == "nt", reason="den Zähler des Kernels gibt es nur unter Linux, sein Ordner heißt intel-rapl:0")
def test_der_zaehler_wenn_ihn_jeder_lesen_darf(tmp_path, monkeypatch):
    zaehlwerk = _rapl(tmp_path, monkeypatch, 5_000_000)
    quelle = prozessor._quelle()
    assert isinstance(quelle, prozessor._Rapl) and quelle.art == prozessor.GEMESSEN
    zaehlwerk.write_text("35000000\n", encoding="utf-8")
    assert quelle.joule(1.0) == 30.0
    zaehlwerk.write_text("5000000\n", encoding="utf-8")
    assert quelle.joule(1.0) == 970.0, "nach max_energy_range_uj beginnt er von vorn"


@pytest.mark.parametrize("wert, watt", [(95, 95.0), (400, 400.0), (2809, 2.809), (45000, 45.0)])
def test_der_sensor_in_der_eingebauten_grafik(tmp_path, monkeypatch, wert, watt):
    """Je Prozessor sind es Watt oder Milliwatt."""
    monkeypatch.setattr(prozessor, "RAPL", str(tmp_path / "gibt-es-nicht"))
    datei = tmp_path / "gpu_metrics"
    datei.write_bytes(_tabelle(wert))
    monkeypatch.setattr(prozessor, "AMD", str(datei))
    quelle = prozessor._quelle()
    assert isinstance(quelle, prozessor._Sensor) and quelle.art == prozessor.GEMESSEN
    assert quelle.joule(2.0) == pytest.approx(2 * watt)
    datei.write_bytes(_tabelle(wert + 10 if wert < 400 else wert))
    assert quelle.joule(1.0) == pytest.approx(watt + 5 if wert < 400 else watt), "zwischen zwei Werten das Mittel"


@pytest.mark.parametrize("roh", [_tabelle(95, (1, 3)), _tabelle(95, (2, 0)), _tabelle(95, (3, 0)), _tabelle(65535),
                                 _tabelle(0), b"\x04\x00\x02\x01"])
def test_eine_andere_tabelle_ist_kein_sensor(tmp_path, monkeypatch, roh):
    """Eine Grafikkarte von AMD hat Fassung 1, dort steht an Byte 40 etwas anderes."""
    (tmp_path / "gpu_metrics").write_bytes(roh)
    monkeypatch.setattr(prozessor, "AMD", str(tmp_path / "gpu_metrics"))
    assert prozessor._Sensor.finden() is None


def test_ohne_sensor_rechnet_er_aus_der_auslastung(tmp_path, monkeypatch):
    for name in ("RAPL", "AMD"):
        monkeypatch.setattr(prozessor, name, str(tmp_path / "gibt-es-nicht"))
    zeiten = iter([(0, 0), (0, 0), (50, 100), (50, 200), (150, 300), (150, 300)])
    monkeypatch.setattr(prozessor._Auslastung, "finden", classmethod(lambda cls: cls(lambda: next(zeiten))))
    quelle = prozessor._quelle()
    assert quelle.art == prozessor.GERECHNET
    halb = quelle.joule(1.0)
    assert prozessor.LEER_W < halb < prozessor.VOLL_W
    assert quelle.joule(1.0) == prozessor.LEER_W and quelle.joule(1.0) == prozessor.VOLL_W
    assert quelle.joule(0.001) == pytest.approx(prozessor.VOLL_W / 1000), "ohne neuen Takt gilt der Anteil davor"


@pytest.mark.skipif(sys.platform != "linux", reason="liest /proc/stat")
def test_die_auslastung_auf_linux(tmp_path, monkeypatch):
    (tmp_path / "stat").write_text("cpu  10 1 5 100 20 2 3 0 0 0\ncpu0 1 1 1 1\n", encoding="utf-8")
    monkeypatch.setattr(prozessor, "LAST", str(tmp_path / "stat"))
    assert prozessor._zeiten_linux() == (21, 141)
    assert prozessor._Auslastung.finden() is not None


def test_auf_windows_fragt_er_das_system(monkeypatch):
    class Kern:
        def GetSystemTimes(self, leer, kern, anwender):
            leer._obj.value, kern._obj.value, anwender._obj.value = 60, 90, 30
            return 1
    monkeypatch.setattr(prozessor.ctypes, "windll", SimpleNamespace(kernel32=Kern()), raising=False)
    assert prozessor._zeiten_windows() == (60, 120)


class _Quelle:
    art = prozessor.GEMESSEN

    def __init__(self):
        self.kaputt = False

    def joule(self, dauer):
        if self.kaputt:
            raise OSError("der Sensor schweigt")
        return 100.0 * dauer


def test_er_zaehlt_nur_solange_jemand_misst(monkeypatch):
    monkeypatch.setattr(prozessor, "TAKT_S", 0.01)
    monkeypatch.setattr(prozessor, "_quelle", _Quelle)
    z = prozessor.Zaehler()
    anfang = z.an()
    z.an()
    time.sleep(0.05)
    z.quelle.kaputt = True
    time.sleep(0.03)
    z.quelle.kaputt = False
    z.aus()
    faden = z.faden
    assert faden.is_alive(), "einer misst noch"
    ende = z.aus()
    assert ende - anfang > 7.5, "auch die Zeit, in der der Sensor schwieg"
    faden.join(2)
    assert not faden.is_alive()
    time.sleep(0.05)
    assert z.an() == ende, "dazwischen hat niemand gemessen"
    z.aus()


def test_ohne_einen_weg_gibt_es_keine_zahl(monkeypatch):
    monkeypatch.setattr(prozessor, "_quelle", lambda: None)
    z = prozessor.Zaehler()
    assert (z.art(), z.an(), z.aus()) == (None, None, None)


# --- ein Befehl von Anfang bis Ende -----------------------------------------------------------------------------------

def _zeile(quelle, art, karte, kern, s, **mehr):
    return {"quelle": quelle, "art": art, "modell": "lokal/m", "sekunden": s, "karte_wh": karte, "karte_s": s,
            "prozessor_wh": kern, **mehr}


def _projekt(ordner, monkeypatch, zeilen=()):
    monkeypatch.setenv("WERKBANK_NOTIZEN", "notizen")
    (ordner / "notizen").mkdir()
    (ordner / "werkbank.toml").write_text("[benchmark]\nstrompreis = 0.35\n", encoding="utf-8")
    if zeilen:
        (ordner / "notizen/protokoll.jsonl").write_text("".join(json.dumps(z) + "\n" for z in zeilen), encoding="utf-8")
    monkeypatch.chdir(ordner)
    return ordner / "notizen"


def test_ein_befehl_zaehlt_auch_zwischen_den_antworten(zaehler, tmp_path, monkeypatch):
    """Zwischen zwei Antworten laufen die Tests: Dann arbeitet der Prozessor, und die Karte wartet."""
    monkeypatch.setattr(strom, "SCHLUSS_AB_S", 0.0)
    notizen = _projekt(tmp_path, monkeypatch)
    with strom.lauf(tmp_path, "bau"):
        with strom.messen():
            zaehler(2, 0.5)
        zaehler(0.25, 1)  # die Tests
        protokoll.anhaengen(notizen, quelle="plans/team-kaskade-2-x.md#stufe-1", art="bau", ergebnis="ok", exit=0)
        zaehler(0.25, 3)  # nach der letzten Zeile
    (zeile,) = protokoll.lies(notizen)
    assert (zeile["karte_wh"], zeile["prozessor_wh"]) == (2.25, 1.5)
    (schluss,) = strom._zeilen(notizen / strom.DATEINAME)
    assert (schluss["karte_wh"], schluss["prozessor_wh"], schluss["art"]) == (0.25, 3.0, "bau")
    assert schluss["quelle"] == "plans/team-kaskade-2-x.md#stufe-1" and schluss["zeit"]
    assert strom.LAEUFT not in os.environ


def test_ein_befehl_im_befehl_zaehlt_nicht_noch_einmal(zaehler, tmp_path, monkeypatch):
    monkeypatch.setattr(strom, "SCHLUSS_AB_S", 0.0)
    notizen = _projekt(tmp_path, monkeypatch)
    with strom.lauf(tmp_path, "plan"):
        assert os.environ[strom.LAEUFT]
        with strom.lauf(tmp_path, "suite"):
            zaehler(1, 1)
    assert [z["art"] for z in strom._zeilen(notizen / strom.DATEINAME)] == ["plan"]


def test_kurz_ohne_ordner_oder_ohne_karte_bucht_er_nichts(zaehler, tmp_path, monkeypatch):
    notizen = _projekt(tmp_path, monkeypatch)
    with strom.lauf(tmp_path, "stand"):
        zaehler(1, 1)
    monkeypatch.setattr(strom, "SCHLUSS_AB_S", 0.0)
    with strom.lauf(tmp_path / "woanders", "suite"):
        zaehler(1, 1)
    monkeypatch.setenv(strom.SCHALTER, "aus")
    with strom.lauf(tmp_path, "suite"):
        assert strom.LAEUFT not in os.environ
    assert not (notizen / strom.DATEINAME).exists() and not (tmp_path / "woanders").exists()


def test_auch_ein_abbruch_wird_gebucht(zaehler, tmp_path, monkeypatch):
    monkeypatch.setattr(strom, "SCHLUSS_AB_S", 0.0)
    notizen = _projekt(tmp_path, monkeypatch)
    with pytest.raises(KeyboardInterrupt), strom.lauf(tmp_path, "harry"):
        zaehler(2, 1)
        raise KeyboardInterrupt
    assert [z["karte_wh"] for z in strom._zeilen(notizen / strom.DATEINAME)] == [2.0]


@pytest.mark.parametrize("worte, zaehlt", [
    (["suite"], True), (["bau", "plans/p.md", "1"], True), (["harry"], True), (["stand"], False), (["strom"], False),
    (["consultant"], False), (["bau", "plans/p.md", "1", "--entfernt"], False), (["absturzprobe"], False),
    (["absturzprobe", "--ganz"], True)])
def test_welcher_befehl_zaehlt(monkeypatch, worte, zaehlt):
    monkeypatch.setattr(werkbank.langlauf, "im_terminal", lambda: False)
    monkeypatch.setattr(werkbank.openrouter, "an", lambda: False)
    args = werkbank._parser().parse_args(worte)
    assert werkbank._zaehlt_strom(args) is zaehlt
    monkeypatch.setenv("WERKBANK_URL", "http://192.168.1.7:8000")
    assert werkbank._zaehlt_strom(args) is False, "das Modell läuft auf einem anderen Rechner"


def test_main_faehrt_den_befehl_im_lauf(zaehler, tmp_path, monkeypatch):
    monkeypatch.setattr(strom, "SCHLUSS_AB_S", 0.0)
    monkeypatch.setattr(werkbank.openrouter, "an", lambda: False)
    notizen = _projekt(tmp_path, monkeypatch)

    def suite(wurzel):
        zaehler(0.5, 4)
        return 1
    monkeypatch.setattr(werkbank, "_suite", suite)
    assert werkbank.main(["suite"]) == 1
    (zeile,) = strom._zeilen(notizen / strom.DATEINAME)
    assert (zeile["art"], zeile["karte_wh"], zeile["prozessor_wh"]) == ("suite", 0.5, 4.0)


# --- rechnen und zeigen -----------------------------------------------------------------------------------------------

def test_der_rest_ist_grundlast_und_netzteil():
    """Eine Stunde: 40 Wh für Mainboard, Speicher und Lüfter; von der Steckdose kommen 90 % an."""
    assert strom.rest_wh(0, 0, 3600) == pytest.approx(40 / 0.9)
    assert strom.rest_wh(270, 50, 3600) == pytest.approx(360 / 0.9 - 320)
    einzeln = strom.rest_wh(100, 10, 600) + strom.rest_wh(170, 40, 3000)
    assert einzeln == pytest.approx(strom.rest_wh(270, 50, 3600)), "in Teilen gerechnet kommt dasselbe heraus"


NEU = [_zeile("plans/team-kaskade-1-start.md#schnitt", "plan", 90.0, 12.0, 1080, zeit="2026-12-29T10:00:00+01:00"),
       _zeile("plans/team-kaskade-1-start.md#stufe-1", "bau", 9.0, 3.0, 180, zeit="2026-12-29T10:10:00+01:00"),
       _zeile("plans/team-kaskade-2-mehr.md#schnitt", "plan", 45.0, 6.0, 540, zeit="2026-12-29T11:00:00+01:00")]


def test_die_aufstellung_nennt_den_ganzen_rechner(tmp_path, monkeypatch, capsys):
    notizen = _projekt(tmp_path, monkeypatch, NEU)
    (notizen / strom.DATEINAME).write_text(json.dumps(
        {"zeit": "2026-12-29T10:20:00+01:00", "art": "suite", "quelle": "", "karte_wh": 1.0, "karte_s": 360,
         "prozessor_wh": 8.0}) + "\n", encoding="utf-8")
    assert werkbank.main(["strom"]) == 0
    assert capsys.readouterr().out == (
        "Strom dieses Projekts, der ganze Rechner; 1 kWh kostet 35 Cent.\n\n"
        "              Zeit       Strom     Kosten\n"
        "Kaskade 1   27 min    0,16 kWh   5,5 Cent\n"
        "Kaskade 2    9 min   0,063 kWh   2,2 Cent\n"
        "Zusammen    36 min    0,22 kWh   7,7 Cent\n\n"
        "Wofür: Planen 6,6 Cent, Bauen 0,5 Cent, Tests fahren 0,5 Cent.\n"
        "Woher: Grafikkarte 5,1 Cent (gemessen), Prozessor 1,0 Cent (gemessen), der Rest 1,6 Cent (gerechnet: 40 Watt "
        "für Mainboard, Speicher und Lüfter, dazu 10 % Verlust im Netzteil).\n"
        "Nicht dabei: der Bildschirm, das Einrichten und die Updates des Kits, und die Zeit, in der der Rechner auf dich "
        "wartet; dann braucht er grob 0,1 kWh je Stunde, das sind rund 3,5 Cent.\n"
        "Dein Strom kostet etwas anderes? Sag dem Berater: „Mein Strom kostet 31 Cent.“ Von Hand: "
        f"{kitpfade.PYTHON} team/werkbank/werkbank.py strom 31\n")


def test_ein_gerechneter_prozessor_heisst_so(monkeypatch):
    monkeypatch.delenv(strom.SCHALTER, raising=False)
    monkeypatch.setattr(prozessor.ZAEHLER, "art", lambda: prozessor.GERECHNET)
    (satz,) = strom._woher(NEU, 0.35)
    assert "Prozessor 0,7 Cent (aus seiner Auslastung gerechnet)" in satz


def test_alte_zeilen_bleiben_was_sie_sind(tmp_path, monkeypatch, capsys):
    """Zeilen von vor Welle S97 kennen nur die Karte: Sie zählen mit, und die Aufstellung sagt es."""
    alt = {k: v for k, v in NEU[0].items() if k != "prozessor_wh"}
    _projekt(tmp_path, monkeypatch, [alt, *NEU[1:]])
    assert strom.summe([alt]) == (90.0, 1080)
    assert strom.satz([alt], 0.35) == "0,090 kWh, rund 3,1 Cent (nur die Grafikkarte)"
    assert werkbank.main(["strom"]) == 0
    aus = capsys.readouterr().out
    assert "\nNur die Grafikkarte zählt 1 Eintrag: von vor Welle S97, oder den Prozessor zählt hier niemand.\n" in aus
    assert "Woher: " in aus


def test_der_satz_fuer_den_menschen(tmp_path, monkeypatch):
    _projekt(tmp_path, monkeypatch, NEU)
    satz = "0,063 kWh, rund 2,2 Cent für den ganzen Rechner, davon 1,6 Cent für die Grafikkarte"
    assert strom.satz_kaskade(tmp_path, 2) == satz
    assert strom.satz_kaskade(tmp_path, 3) == ""


def test_der_commit_eines_baus_nennt_den_ganzen_rechner(zaehler):
    auftrag = SimpleNamespace(stufe=3, titel="Titel", plan="plans/p.md")
    with strom.messen():
        zaehler(9, 0.9)
    letzte = bau._nachricht(auftrag, 0.0, [], ["lokal/m"]).splitlines()[-1]
    assert letzte == "Werkbank-Strom: 11.00 Wh (der ganze Rechner, die Karte davon 9.00 Wh)"


def test_das_ende_eines_befehls_steht_der_zeit_nach_dazwischen(tmp_path, monkeypatch):
    notizen = _projekt(tmp_path, monkeypatch, NEU)
    enden = (("2026-12-29T09:30:00Z", "suite"), ("2026-12-29T10:00:00+01:00", "plan"),
             ("2026-12-29T12:00:00+01:00", "bau"), ("kaputt", "harry"))
    (notizen / strom.DATEINAME).write_text("".join(
        json.dumps({"zeit": z, "art": a, "karte_wh": 1.0}) + "\n" for z, a in enden), encoding="utf-8")
    zeilen = strom.eintraege_lesen(tmp_path)
    assert [z["art"] for z in zeilen] == ["harry", "plan", "plan", "bau", "suite", "plan", "bau"]


# --- das Messgerät an der Steckdose -----------------------------------------------------------------------------------

@pytest.fixture
def ruhe(zaehler, monkeypatch, tmp_path):
    """Die Karte zieht nach einer Antwort erst 60, dann 30, dann 18 Watt und der Prozessor 27; die Einstellungen liegen
    im Testordner."""
    monkeypatch.setenv("WERKBANK_EINSTELLUNGEN", str(tmp_path / "einstellungen.toml"))
    zeit, karte = [100.0], iter([60, 30, 18, 18])

    def schlafen(sekunden):
        zeit[0] += sekunden
        zaehler(next(karte) * sekunden / 3600, 27 * sekunden / 3600)
    monkeypatch.setattr(strom.time, "sleep", schlafen)
    monkeypatch.setattr(strom.time, "monotonic", lambda: zeit[0])
    return tmp_path / "einstellungen.toml"


@pytest.mark.parametrize("worte", [["85"], ["85", "Watt"], ["85,4", "W"]])
def test_die_grundlast_nach_einem_messgeraet(ruhe, tmp_path, monkeypatch, capsys, worte):
    _projekt(tmp_path, monkeypatch)
    assert werkbank.main(["strom", "steckdose", *worte]) == 0
    assert capsys.readouterr().out == (
        "Gilt ab jetzt auf diesem Rechner: In Ruhe ziehen die Karte 18 und der Prozessor 27 Watt, für den Rest bleiben "
        "32 Watt (werkbank.py einstellen, grundlast).\n")
    assert einstellungen.lesen(ruhe) == {"grundlast": 32}


@pytest.mark.parametrize("worte, satz", [
    ([], "ist keine Leistung"), (["viel"], "ist keine Leistung"),
    (["30"], "30 Watt passen nicht: Karte und Prozessor ziehen gerade schon 45 Watt")])
def test_was_nicht_passt(ruhe, tmp_path, monkeypatch, capsys, worte, satz):
    _projekt(tmp_path, monkeypatch)
    assert werkbank.main(["strom", "steckdose", *worte]) == 3
    assert satz in capsys.readouterr().err and not ruhe.exists()


def test_die_grundlast_ist_eine_einstellung():
    assert einstellungen.wert("grundlast", "55") == 55 and einstellungen.wert("grundlast", 0) == 0
    with pytest.raises(einstellungen.EinstellungFalsch, match="zwischen 0 und 1000"):
        einstellungen.wert("grundlast", "1001")


# --- auf dieser Maschine ----------------------------------------------------------------------------------------------

@pytest.mark.skipif(sys.platform != "linux", reason="die Zähler dieser Maschine")
def test_nur_ansehen_der_echte_prozessor():
    """Ohne Root-Rechte kommt auf jedem Linux eine Zahl, die zu einem Prozessor passt."""
    code = ("import time, prozessor as p\nz = p.Zaehler()\na = z.an()\nt = time.monotonic()\ntime.sleep(1.2)\n"
            "print((z.aus() - a) / (time.monotonic() - t))")
    r = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, timeout=60,
                       cwd=Path(prozessor.__file__).parent)
    assert r.returncode == 0, r.stderr
    assert 0.5 < float(r.stdout) < 400


# --- was der Mensch und der Berater davon wissen ----------------------------------------------------------------------

def _aus_dem_kit(pfad):
    datei = Path(__file__).resolve().parents[3] / pfad
    if not datei.is_file():
        pytest.skip(f"{pfad} gibt es nur im Kit")
    return " ".join(datei.read_text(encoding="utf-8").split())


def test_howto_und_berater_kennen_den_ganzen_rechner():
    howto = _aus_dem_kit("doku/howto-lokal-mit-cline.md").split("### Was der Strom kostet", 1)[1].split("## 8. ", 1)[0]
    for wort in ("der ganze Rechner", "strom steckdose 85", "Mein Messgerät zeigt 85 Watt.", "Woher: Grafikkarte",
                 "aus seiner Auslastung", "Nur die Grafikkarte zählen 12 Einträge"):
        assert wort in howto, wort
    regel = _aus_dem_kit("bootstrap/consultant.md").split("- **Er fragt nach Kosten oder Strom:**", 1)[1].split(" - **", 1)[0]
    assert "`steckdose 85`" in regel
