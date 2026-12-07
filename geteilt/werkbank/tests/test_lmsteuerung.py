import json
import sys
from pathlib import Path

import pytest

import lmsteuerung
from attrappe_server import Attrappe
from lmsteuerung import FENSTER, LmStudioFehler, Sitzung, VORGABE_URL
from modellwahl import MODELL_TURBO, MODELL_GROSS

LMS_ATTRAPPE = Path(__file__).resolve().parent / "attrappe_lms.py"


@pytest.fixture
def lms(tmp_path, monkeypatch):
    zustand = tmp_path / "zustand.json"
    monkeypatch.setenv("ATTRAPPE_LMS_ZUSTAND", str(zustand))

    class Lms:
        pfad = str(LMS_ATTRAPPE)

        def setze(self, server=False, geladen=()):
            zustand.write_text(json.dumps(
                {"server": server, "geladen": list(geladen), "aufrufe": []}))

        def lies(self):
            return json.loads(zustand.read_text())

        def aufrufe(self):
            return [" ".join(a) for a in self.lies()["aufrufe"]]

    l = Lms()
    l.setze()
    return l


def _sitzung(lms, url=VORGABE_URL):
    """Erreichbarkeit folgt dem Serverzustand der lms-Attrappe; die Vorgabe-URL bleibt unberuehrt."""
    return Sitzung(url=url, lms=lms.pfad, erreichbar_fn=lambda u: lms.lies()["server"],
                   frist_s=2, pause_s=0.01)


def test_server_aus_wird_gestartet_und_danach_gestoppt(lms):
    with _sitzung(lms):
        assert lms.lies()["server"] is True
    assert lms.lies()["server"] is False
    start = [a for a in lms.aufrufe() if a.startswith("server start")]
    assert start == ["server start --bind 127.0.0.1 --port 1234"]
    assert "server stop" in lms.aufrufe()


def test_server_an_wird_nie_gestoppt(lms):
    lms.setze(server=True)
    with _sitzung(lms):
        pass
    assert lms.lies()["server"] is True
    assert not [a for a in lms.aufrufe() if a.startswith("server start") or a == "server stop"]


def test_server_an_ueber_die_server_attrappe(lms):
    with Attrappe() as a:
        with Sitzung(url=a.url, lms=lms.pfad):
            pass
    assert not [x for x in lms.aufrufe() if x.startswith("server")]


def test_fremde_url_wird_nie_gestartet(lms):
    with pytest.raises(LmStudioFehler):
        with Sitzung(url="http://127.0.0.1:9", lms=lms.pfad, erreichbar_fn=lambda u: False):
            pass
    assert lms.aufrufe() == []


def test_server_startet_nicht_in_frist(lms):
    s = Sitzung(url=VORGABE_URL, lms=lms.pfad, erreichbar_fn=lambda u: False,
                frist_s=0.05, pause_s=0.01)
    with pytest.raises(LmStudioFehler):
        with s:
            pass
    assert lms.lies()["server"] is False


def test_lms_fehlt_gibt_fehler_mit_hinweis(monkeypatch, tmp_path):
    monkeypatch.setenv("WERKBANK_LMS", str(tmp_path / "gibtsnicht"))
    with pytest.raises(LmStudioFehler, match="WERKBANK_LMS"):
        lmsteuerung.finde_lms()


def test_lms_nirgends_gefunden(monkeypatch, tmp_path):
    monkeypatch.delenv("WERKBANK_LMS", raising=False)
    monkeypatch.setattr(lmsteuerung.shutil, "which", lambda n: None)
    monkeypatch.setattr(lmsteuerung.Path, "home", classmethod(lambda c: tmp_path))
    with pytest.raises(LmStudioFehler, match="WERKBANK_LMS"):
        lmsteuerung.finde_lms()


def test_py_datei_wird_mit_demselben_python_gestartet():
    assert lmsteuerung._befehl("x/lms.py", "ps")[:2] == [sys.executable, "x/lms.py"]
    assert lmsteuerung._befehl("lms", "ps") == ["lms", "ps"]


def test_nicht_geladenes_modell_wird_geladen_mit_dauer(lms):
    lms.setze(server=True)
    with _sitzung(lms) as s:
        sek = s.modell("m1")
        assert sek >= 0.0
        assert any(a.startswith("load m1 --yes") for a in lms.aufrufe())  # K26: auch mit --ttl
        assert lms.lies()["geladen"] == ["m1"]
    assert lms.lies()["geladen"] == ["m1"]  # K26 (BL-33): bleibt geladen


def test_geladenes_modell_wird_nicht_erneut_geladen(lms):
    lms.setze(server=True, geladen=["m1"])
    with _sitzung(lms) as s:
        assert s.modell("m1") == 0.0
    assert not [a for a in lms.aufrufe() if a.startswith("load")]
    assert lms.lies()["geladen"] == ["m1"]


def test_vorher_geladene_und_selbst_geladene_bleiben(lms):
    lms.setze(server=True, geladen=["alt"])
    with _sitzung(lms) as s:
        s.modell("neu")
    assert lms.lies()["geladen"] == ["alt", "neu"]  # K26 (BL-33)


def test_modellwechsel_entlaedt_das_selbst_geladene_vorige(lms):
    lms.setze(server=True)
    with _sitzung(lms) as s:
        s.modell("a")
        s.modell("b")
        assert lms.lies()["geladen"] == ["b"]
    assert lms.lies()["geladen"] == ["b"]  # K26 (BL-33)


def test_aufraeumen_nach_ausnahme(lms):
    with pytest.raises(RuntimeError):
        with _sitzung(lms) as s:
            s.modell("m1")
            raise RuntimeError("mitten drin")
    z = lms.lies()
    assert z["geladen"] == ["m1"] and z["server"] is False  # K26 (BL-33): nach einem Fehler bleibt es


def test_aufraeumen_nach_keyboardinterrupt(lms):
    with pytest.raises(KeyboardInterrupt):
        with _sitzung(lms) as s:
            s.modell("m1")
            raise KeyboardInterrupt
    z = lms.lies()
    assert z["geladen"] == [] and z["server"] is False


def _unterbrich_nach(monkeypatch, *befehl):
    """Der Befehl wirkt in der Attrappe, dann kommt Strg+C (Fenster im Aufruf, HM-5)."""
    echt = lmsteuerung._lms

    def _lms(lms, *args, **kw):
        ergebnis = echt(lms, *args, **kw)
        if args[:len(befehl)] == befehl:
            raise KeyboardInterrupt
        return ergebnis

    monkeypatch.setattr(lmsteuerung, "_lms", _lms)


def test_strg_c_im_server_start_stoppt_den_server(lms, monkeypatch):
    _unterbrich_nach(monkeypatch, "server", "start")
    with pytest.raises(KeyboardInterrupt):
        with _sitzung(lms):
            pass
    assert lms.lies()["server"] is False
    assert "server stop" in lms.aufrufe()


def test_strg_c_im_laden_entlaedt_das_modell(lms, monkeypatch):
    lms.setze(server=True)
    _unterbrich_nach(monkeypatch, "load")
    with pytest.raises(KeyboardInterrupt):
        with _sitzung(lms) as s:
            s.modell("m1")
    assert lms.lies()["geladen"] == []


def test_zweite_sitzung_wird_abgelehnt_und_erste_behaelt_server(lms, capfd):
    """HM-2: Die zweite Sitzung uebernimmt den Server nicht und stoppt ihn nicht."""
    erste = _sitzung(lms)
    with erste:
        assert lms.lies()["server"] is True
        with pytest.raises(LmStudioFehler, match="anderer Werkbank-Lauf"):
            with _sitzung(lms):
                pass
        assert lms.lies()["server"] is True
    assert lms.lies()["server"] is False
    with _sitzung(lms):  # Sperre ist wieder frei
        pass
    zeilen = [z for z in capfd.readouterr().err.splitlines() if z.startswith("[sperre]")]
    assert zeilen == ["[sperre] erhalten", "[sperre] belegt", "[sperre] erhalten"]


def test_sperre_wird_auch_nach_fehler_beim_eintritt_frei(lms):
    s = Sitzung(url=VORGABE_URL, lms=lms.pfad, erreichbar_fn=lambda u: False,
                frist_s=0.05, pause_s=0.01)
    with pytest.raises(LmStudioFehler):
        with s:
            pass
    with _sitzung(lms):
        pass


# --- Fenster des geladenen Modells (BL-3): die Regel; die Zahlen hält seit K19
# tests/test_bl8_fenster_grenzen.py fest ---

K32 = MODELL_TURBO
K64 = MODELL_GROSS


def _mit_fenster(lms, schluessel, zahl, geladen=False):
    z = lms.lies()
    z["fenster"] = {schluessel: zahl}
    z["server"] = True
    z["geladen"] = [schluessel] if geladen else []
    (lms_zustand(lms)).write_text(json.dumps(z))


def lms_zustand(lms):
    import os
    return Path(os.environ["ATTRAPPE_LMS_ZUSTAND"])


@pytest.mark.parametrize("schluessel,zahl", [(K32, FENSTER[K32]), (K64, FENSTER[K64])])
def test_fenster_genau_das_gebrauchte_geht(lms, schluessel, zahl):
    _mit_fenster(lms, schluessel, zahl)
    with _sitzung(lms) as s:
        s.modell(schluessel)


@pytest.mark.parametrize("schluessel,zahl", [(K32, FENSTER[K32] - 1), (K64, FENSTER[K64] - 1)])
def test_fenster_eins_weniger_ist_fehler(lms, schluessel, zahl):
    _mit_fenster(lms, schluessel, zahl)
    with pytest.raises(LmStudioFehler) as e:
        with _sitzung(lms) as s:
            s.modell(schluessel)
    text = str(e.value)
    assert "Fenster" in text and str(zahl) in text and "entladen" in text
    assert lms.lies()["geladen"] == []  # selbst geladen -> entladen


@pytest.mark.parametrize("schluessel,zahl", [(K32, FENSTER[K32] - 1), (K64, FENSTER[K64] - 1)])
def test_vorher_geladen_und_zu_klein_bleibt_geladen(lms, schluessel, zahl):
    _mit_fenster(lms, schluessel, zahl, geladen=True)
    with pytest.raises(LmStudioFehler, match="Fenster"):
        with _sitzung(lms) as s:
            s.modell(schluessel)
    assert lms.lies()["geladen"] == [schluessel]


def test_fenster_fehlt_ist_fehler(lms):
    _mit_fenster(lms, K32, None)
    with pytest.raises(LmStudioFehler, match="nicht gemeldet"):
        with _sitzung(lms) as s:
            s.modell(K32)


def test_modell_ausserhalb_der_tabelle_wird_nicht_geprueft(lms):
    _mit_fenster(lms, "fremd", 1)
    with _sitzung(lms) as s:
        s.modell("fremd")
