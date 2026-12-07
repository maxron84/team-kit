"""Abnahme K11, Stufe 2 (BL-20): Braucht die Sitzung ein Modell der Werkbank, weicht das andere. Zwei große Modelle
passen nicht auf die 16-GB-Karte; Modelle außerhalb von FENSTER bleiben, wie sie sind. Seit K26 (BL-33) bleibt das
Modell der Werkbank nach dem Austritt geladen (mit --ttl), und das verdrängte kommt erst bei Strg+C oder beim
Schlussbefehl zurück; den Schlussbefehl prüft test_bl33_sitzung_behaelt.py."""
import json
from pathlib import Path

import pytest

import lmsteuerung
from lmsteuerung import Sitzung, VORGABE_URL
from modellwahl import MODELL_TURBO, MODELL_GROSS

LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
EMBED = "text-embedding-nomic-embed-text-v1.5"


@pytest.fixture
def lms(tmp_path, monkeypatch):
    zustand = tmp_path / "zustand.json"
    monkeypatch.setenv("ATTRAPPE_LMS_ZUSTAND", str(zustand))

    class Lms:
        def setze(self, geladen=()):
            zustand.write_text(json.dumps({"server": True, "geladen": list(geladen), "aufrufe": []}))

        def geladen(self):
            return json.loads(zustand.read_text())["geladen"]

        def wechsel(self):
            """Nur load und unload, in der Reihenfolge der Aufrufe."""
            return [" ".join(a) for a in json.loads(zustand.read_text())["aufrufe"]
                    if a[:1] in (["load"], ["unload"])]

    l = Lms()
    l.setze()
    return l


def _sitzung():
    return Sitzung(url=VORGABE_URL, lms=str(LMS), erreichbar_fn=lambda u: True)


def _laden(zeile, schluessel):
    """load mit oder ohne --ttl (K26); den Vertrag mit --ttl hält test_bl33_laden_zustand.py."""
    return zeile == f"load {schluessel} --yes" or zeile.startswith(f"load {schluessel} --yes --ttl ")


def test_turbo_weicht_dem_64k(lms, capfd):
    lms.setze([MODELL_TURBO])
    with _sitzung() as s:
        s.modell(MODELL_GROSS)
        assert lms.geladen() == [MODELL_GROSS]
    assert lms.geladen() == [MODELL_GROSS]
    w = lms.wechsel()
    assert len(w) == 2 and w[0] == f"unload {MODELL_TURBO}" and _laden(w[1], MODELL_GROSS)
    err = capfd.readouterr().err
    assert f"[lms] entladen, war vorher geladen: {MODELL_TURBO}" in err
    assert f"[lms] wieder geladen: {MODELL_TURBO}" not in err


def test_64k_weicht_dem_turbo(lms):
    lms.setze([MODELL_GROSS])
    with _sitzung() as s:
        s.modell(MODELL_TURBO)
        assert lms.geladen() == [MODELL_TURBO]
    assert lms.geladen() == [MODELL_TURBO]


def test_mehrfacher_wechsel_holt_beim_austritt_nichts_zurueck(lms):
    lms.setze([MODELL_TURBO])
    with _sitzung() as s:
        assert s.modell(MODELL_TURBO) == 0.0
        s.modell(MODELL_GROSS)
        s.modell(MODELL_TURBO)
        s.modell(MODELL_GROSS)
        assert lms.geladen() == [MODELL_GROSS]
    assert lms.geladen() == [MODELL_GROSS]
    w = lms.wechsel()
    assert w[-2] == f"unload {MODELL_TURBO}" and _laden(w[-1], MODELL_GROSS)


def test_modell_ausserhalb_der_werkbank_bleibt(lms):
    lms.setze([EMBED, MODELL_TURBO])
    with _sitzung() as s:
        s.modell(MODELL_GROSS)
        assert sorted(lms.geladen()) == sorted([EMBED, MODELL_GROSS])
    assert sorted(lms.geladen()) == sorted([EMBED, MODELL_GROSS])
    assert f"unload {EMBED}" not in lms.wechsel()


def test_selbst_geladenes_wird_nicht_zurueckgeholt(lms):
    with _sitzung() as s:
        s.modell(MODELL_TURBO)
        s.modell(MODELL_GROSS)
    assert lms.geladen() == [MODELL_GROSS]
    w = lms.wechsel()
    assert len(w) == 3 and _laden(w[0], MODELL_TURBO) and w[1] == f"unload {MODELL_TURBO}" and _laden(w[2], MODELL_GROSS)


def test_strg_c_beim_laden_holt_das_vorher_geladene_trotzdem_zurueck(lms, monkeypatch):
    lms.setze([MODELL_TURBO])
    echt = lmsteuerung.laden
    erster = []

    def laden(pfad, schluessel, *rest):
        if not erster:
            erster.append(schluessel)
            raise KeyboardInterrupt
        return echt(pfad, schluessel, *rest)

    monkeypatch.setattr(lmsteuerung, "laden", laden)
    with pytest.raises(KeyboardInterrupt):
        with _sitzung() as s:
            s.modell(MODELL_GROSS)
    assert erster == [MODELL_GROSS]
    assert f"unload {MODELL_TURBO}" in lms.wechsel()
    assert lms.geladen() == [MODELL_TURBO]


def test_austritt_laedt_das_verdraengte_nicht_zurueck(lms, monkeypatch, capfd):
    lms.setze([MODELL_TURBO])
    echt = lmsteuerung.laden

    def laden(pfad, schluessel, *rest):
        if schluessel == MODELL_TURBO:
            raise lmsteuerung.LmStudioFehler("Karte voll")
        return echt(pfad, schluessel, *rest)

    monkeypatch.setattr(lmsteuerung, "laden", laden)
    with _sitzung() as s:
        s.modell(MODELL_GROSS)
    assert lms.geladen() == [MODELL_GROSS]
    assert f"[lms] nicht wieder geladen: {MODELL_TURBO}" not in capfd.readouterr().err
