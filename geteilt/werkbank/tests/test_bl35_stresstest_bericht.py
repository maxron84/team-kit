"""Abnahme K27, Stufe 15 (BL-35): Der Verlauf der Maschine (WERKBANK_VERLAUF, Vorgabe ~/.werkbank/stresstest.jsonl)
nimmt je Lauf eine Zeile JSON und überliest kaputte Zeilen; der Bericht nennt GRÜN oder ROT, Komponenten, Minuten und
Maßstab, Lage, Urteil mit den roten zuerst, Kennzahlen, Karte, Strom nur der Karte und HWiNFO, wenn vorhanden."""
from pathlib import Path

import stresstest

KOPF = {"zeit": "2026-11-07T13:00:00+01:00", "komponenten": ["karte", "platte"], "minuten": 20, "erster": None,
        "lage": [("Werkbank-Lauf", "keiner", "")]}
KARTEN = [("karte", {"anzahl": 9, "auslastung_mittel": 97.0, "temperatur_spitze": 71.0, "leistung_mittel": 280.0,
                     "leistung_spitze": 330.0, "takt_mittel": 2700.0})]


def test_verlauf_schreiben_und_lesen(tmp_path, monkeypatch):
    pfad = tmp_path / "neu" / "v.jsonl"
    monkeypatch.setenv("WERKBANK_VERLAUF", str(pfad))
    assert stresstest.verlauf_pfad() == pfad and stresstest.verlauf_lesen() == []
    stresstest.verlauf_schreiben({"zeit": "a", "kennzahlen": {"x": 1.0}, "text": "grün"})
    with open(pfad, "a", encoding="utf-8") as f:
        f.write("kaputt\n[1, 2]\n\n")
    stresstest.verlauf_schreiben({"zeit": "b"})
    assert stresstest.verlauf_lesen() == [{"zeit": "a", "kennzahlen": {"x": 1.0}, "text": "grün"}, {"zeit": "b"}]
    assert pfad.read_text(encoding="utf-8").startswith('{"zeit": "a", "kennzahlen": {"x": 1.0}, "text": "grün"}\n')


def test_vorgabe_im_heimordner(monkeypatch, tmp_path):
    monkeypatch.delenv("WERKBANK_VERLAUF", raising=False)
    monkeypatch.delenv("WERKBANK_HEIM", raising=False)
    assert stresstest.verlauf_pfad() == Path.home() / ".werkbank" / "stresstest.jsonl"
    # Im Kit (Welle S5d): unter WERKBANK_HEIM, wenn gesetzt
    monkeypatch.setenv("WERKBANK_HEIM", str(tmp_path / "heim"))
    assert stresstest.verlauf_pfad() == tmp_path / "heim" / "stresstest.jsonl"


def test_bericht_rot():
    pruefungen = [("karte", "Hitze", False, "0 von 9 Proben"), ("karte", "Leistungsgrenze", True, "3 von 9 Proben"),
                  ("lauf", "HWiNFO", None, "nicht eingerichtet")]
    vergleiche = [("karte.schreiben.Turbo", 70.0, None, None, None)]
    zeilen = stresstest.bericht(KOPF, pruefungen, vergleiche, KARTEN, None).split("\n")
    assert zeilen[0] == "# Stresstest 2026-11-07T13:00:00+01:00: ROT"
    assert "Komponenten: karte, platte; 20 Minuten; Maßstab: dieser Lauf ist der erste" in zeilen
    assert "| Werkbank-Lauf | keiner |  |" in zeilen
    urteil = zeilen.index("| Phase | Prüfung | Urteil | Grund |")
    assert zeilen[urteil + 2:urteil + 5] == ["| karte | Leistungsgrenze | rot | 3 von 9 Proben |",
                                             "| karte | Hitze | grün | 0 von 9 Proben |",
                                             "| lauf | HWiNFO | nicht gemessen | nicht eingerichtet |"]
    assert "| karte.schreiben.Turbo | 70.0 | - | - | kein Vergleich |" in zeilen
    assert "| karte | 9 | 97.0 | 71.0 | 280.0 / 330.0 | 2700.0 |" in zeilen
    assert "Strom: nur die Karte gemessen, der Rest der Maschine nicht." in zeilen
    assert "## HWiNFO" not in zeilen


def test_bericht_gruen_mit_massstab_und_hwinfo():
    kopf = dict(KOPF, erster="2026-11-01T10:00:00+01:00")
    text = stresstest.bericht(kopf, [("karte", "Hitze", False, "0 von 9 Proben")],
                              [("karte.schreiben.Turbo", 70.0, 72.0, 71.0, False)], KARTEN,
                              {"temperaturen": [("Prozessor", 81.5), ("Platte", None)]})
    zeilen = text.split("\n")
    assert zeilen[0] == "# Stresstest 2026-11-07T13:00:00+01:00: GRÜN"
    assert "Komponenten: karte, platte; 20 Minuten; Maßstab: erster Lauf 2026-11-01T10:00:00+01:00" in zeilen
    assert "| karte.schreiben.Turbo | 70.0 | 72.0 | 71.0 | grün |" in zeilen
    assert "## HWiNFO" in zeilen and "| Prozessor | 81.5 |" in zeilen and "| Platte | - |" in zeilen
    rot = stresstest.bericht(kopf, [], [("x", 1.0, 2.0, 2.0, True)], [], None)
    assert rot.startswith("# Stresstest 2026-11-07T13:00:00+01:00: ROT\n")
