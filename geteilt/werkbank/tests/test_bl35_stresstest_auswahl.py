"""Abnahme K27, Stufe 11 (BL-35): Die Auswahl der Komponenten (ohne Namen alle, feste Folge, lage und fenster nur
allein), der Zeitplan nach Gewicht (20 Minuten: Karte 10, Prozessor 3, Speicher 3, Platte 1, Mischlast 3) und die
Grenzen aus werkbank.toml [stresstest] mit Vorgabe und lauter Ablehnung."""
import pytest

import stresstest


def test_auswahl():
    assert stresstest.auswahl([]) == ["karte", "prozessor", "speicher", "platte", "misch"]
    assert stresstest.auswahl(["platte", "karte", "platte"]) == ["karte", "platte"]
    assert stresstest.auswahl(["lage"]) == ["lage"] and stresstest.auswahl(["fenster"]) == ["fenster"]
    for falsch in (["gpu"], ["lage", "karte"], ["fenster", "lage"], ["karte", "--ohne"]):
        with pytest.raises(stresstest.StresstestFalsch):
            stresstest.auswahl(falsch)


def test_zeitplan():
    plan = stresstest.zeitplan(list(stresstest.KOMPONENTEN), 20)
    assert plan == [("karte", 600.0), ("prozessor", 180.0), ("speicher", 180.0), ("platte", 60.0), ("misch", 180.0)]
    assert stresstest.zeitplan(["karte"], 3) == [("karte", 180.0)]
    assert sum(s for _, s in stresstest.zeitplan(["karte", "platte"], 11)) == pytest.approx(660.0)
    assert stresstest.MINUTEN == 20


def test_grenzen_vorgabe(tmp_path):
    assert stresstest.grenzen(tmp_path) == {"abfall_prozent": 10, "geteilt_gb": 1, "hwinfo": ""}
    (tmp_path / "werkbank.toml").write_text('[wege]\nralph = "lokal"\n', encoding="utf-8")
    assert stresstest.grenzen(tmp_path) == {"abfall_prozent": 10, "geteilt_gb": 1, "hwinfo": ""}
    (tmp_path / "werkbank.toml").write_text('[stresstest]\nabfall_prozent = 7.5\nhwinfo = "C:/h.csv"\n',
                                           encoding="utf-8")
    assert stresstest.grenzen(tmp_path) == {"abfall_prozent": 7.5, "geteilt_gb": 1, "hwinfo": "C:/h.csv"}


@pytest.mark.parametrize("zeile", ["abfall_prozent = 0", "abfall_prozent = 101", "abfall_prozent = true",
                                   "abfall_prozent = nan", "geteilt_gb = -1", "geteilt_gb = inf",
                                   'geteilt_gb = "1"', "hwinfo = 3", "dauer = 20"])
def test_grenzen_falsch(tmp_path, zeile):
    (tmp_path / "werkbank.toml").write_text(f"[stresstest]\n{zeile}\n", encoding="utf-8")
    with pytest.raises(stresstest.StresstestFalsch):
        stresstest.grenzen(tmp_path)


def test_grenzen_kaputt(tmp_path):
    (tmp_path / "werkbank.toml").write_text("[stresstest\n", encoding="utf-8")
    with pytest.raises(stresstest.StresstestFalsch):
        stresstest.grenzen(tmp_path)
    (tmp_path / "werkbank.toml").write_text("stresstest = 3\n", encoding="utf-8")
    with pytest.raises(stresstest.StresstestFalsch):
        stresstest.grenzen(tmp_path)
