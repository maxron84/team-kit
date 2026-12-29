"""Kit-BL-425, Skizze H, Welle S16: Die Werkbank meldet auf dem Bildschirm, was sie tut.

Der Owner, 2026-12-11, beim ersten Plan in einem neuen Projekt, als der Bildschirm minutenlang nur `[sperre] erhalten`
zeigte: „Ich möchte aber in Zukunft deutlich mehr Rückmeldungen haben und nicht nur "sperre erhalten".“, dann „Ja eben
genau diesen tailen im Terminal ohne dass ich das extra machen muss“ und „Und leserlich, INFO ERROR WARNING levels
meinetwegen, und sonstiges“.

Geprüft wird: (1) jeder Eintrag des Protokolls steht als lesbare Zeile mit Uhrzeit und Stufe auf stderr; (2) die
Stufe folgt dem Ergebnis; (3) jede Anfrage ans Modell meldet Start, Lebenszeichen und Ende, eine unbrauchbare Antwort
eine Warnung; (4) WERKBANK_PULS_S=0 schaltet nur die Lebenszeichen ab; (5) eine Meldung bricht nie einen Lauf ab.
"""
import io
import json
import re

import pytest

import lmrest
import meldung
import protokoll
from attrappe_server import Attrappe

UHR = r"\d\d:\d\d:\d\d"


def _meldungen(err):
    return [z for z in err.splitlines() if re.match(UHR + r" (INFO|WARNING|ERROR) +\[", z)]


def test_ein_eintrag_steht_lesbar_auf_dem_bildschirm(tmp_path, capsys):
    protokoll.anhaengen(tmp_path, art="plan", quelle="plans/x.md#stufe-1", modell="lokal/m-72k", ergebnis="fehler",
                        grund="der Code besteht bash -n nicht:\n<code>: line 9", exit=6, sekunden=30.49,
                        prompt_token=4960, ausgabe_token=1652, denk_token=1367, versuch=1)
    err = capsys.readouterr().err
    assert re.fullmatch(UHR + r" ERROR   \[plan\] stufe-1, Versuch 1: fehler \(Exit 6\), 30 s, 1652 Token \(davon "
                        r"1367 Denken\), Prompt 4960 Token, lokal/m-72k — der Code besteht bash -n nicht: <code>: "
                        r"line 9\n", err), err
    eintrag = json.loads((tmp_path / "protokoll.jsonl").read_text(encoding="utf-8"))
    assert eintrag["grund"] == "der Code besteht bash -n nicht:\n<code>: line 9", "die Datei bleibt, wie sie war"


@pytest.mark.parametrize("ergebnis,stufe", [("ok", "INFO"), ("abgelehnt", "WARNING"), ("fehler", "ERROR")])
def test_die_stufe_folgt_dem_ergebnis(tmp_path, capsys, ergebnis, stufe):
    protokoll.anhaengen(tmp_path, art="bau", quelle="plans/x.md#stufe-2", ergebnis=ergebnis)
    zeilen = _meldungen(capsys.readouterr().err)
    assert len(zeilen) == 1 and zeilen[0].split()[1] == stufe, zeilen
    assert zeilen[0].endswith(f"[bau] stufe-2: {ergebnis}"), zeilen


def test_ohne_raute_nennt_die_zeile_den_dateinamen(tmp_path, capsys):
    protokoll.anhaengen(tmp_path, art="notiz", quelle="raw/notizen/eine-notiz.md", ergebnis="ok", sekunden=2)
    assert _meldungen(capsys.readouterr().err)[0].endswith("[notiz] eine-notiz.md: ok, 2 s")


def test_das_modell_meldet_anfrage_lebenszeichen_und_ende(monkeypatch, capsys):
    monkeypatch.setenv("WERKBANK_PULS_S", "0.000001")
    monkeypatch.setattr(lmrest.time, "monotonic", lmrest.time.perf_counter)  # tickt unter Windows nur alle 16 ms
    with Attrappe() as a:
        lmrest.auftrag(a.url, "attrappe", "Beschreibe das.")
    zeilen = _meldungen(capsys.readouterr().err)
    assert re.fullmatch(UHR + r" INFO    \[modell\] Anfrage an attrappe \(LM Studio\), 15 Zeichen", zeilen[0]), zeilen
    assert any(re.search(r"\[modell\] arbeitet seit \d+ s: rund \d+ Token, davon \d+ Denken$", z) for z in zeilen)
    assert re.search(r"\[modell\] Antwort nach \d+ s: 180 Token \(davon 92 Denken\), Prompt 53 Token$",
                     zeilen[-1]), zeilen


def test_ohne_puls_bleiben_anfrage_und_ende(monkeypatch, capsys):
    monkeypatch.setenv("WERKBANK_PULS_S", "0")
    with Attrappe() as a:
        lmrest.auftrag(a.url, "attrappe", "Beschreibe das.")
    zeilen = _meldungen(capsys.readouterr().err)
    assert len(zeilen) == 2, zeilen
    assert "Anfrage an attrappe" in zeilen[0] and "Antwort nach" in zeilen[1]


def test_eine_unbrauchbare_antwort_meldet_sich_als_warnung(monkeypatch, capsys, tmp_path):
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path))
    with Attrappe(modus="ohne_done") as a, pytest.raises(lmrest.AntwortUnbrauchbar):
        lmrest.auftrag(a.url, "attrappe", "Beschreibe das.")
    zeilen = _meldungen(capsys.readouterr().err)
    assert re.search(r" WARNING \[modell\] Antwort unbrauchbar nach \d+ s: Strom endet ohne \[DONE\] \(Notiz: ",
                     zeilen[-1]), zeilen


@pytest.mark.parametrize("wert,soll", [(None, 30.0), ("5", 5.0), ("0", 0.0), ("-1", 0.0), ("kaputt", 30.0)])
def test_der_puls_kommt_aus_der_umgebung(monkeypatch, wert, soll):
    if wert is None:
        monkeypatch.delenv("WERKBANK_PULS_S", raising=False)
    else:
        monkeypatch.setenv("WERKBANK_PULS_S", wert)
    assert meldung.puls_s() == soll


def test_eine_meldung_bricht_keinen_lauf_ab(tmp_path, monkeypatch):
    class Kaputt:
        encoding = "utf-8"

        def write(self, _):
            raise OSError("stderr ist zu")

        def flush(self):
            raise OSError("stderr ist zu")

    monkeypatch.setattr(meldung.sys, "stderr", Kaputt())
    protokoll.anhaengen(tmp_path, art="plan", quelle="p.md#schnitt", ergebnis="ok")
    assert (tmp_path / "protokoll.jsonl").is_file()


def test_eine_konsole_ohne_utf8_bekommt_ersatzzeichen(monkeypatch):
    puffer = io.BytesIO()
    konsole = io.TextIOWrapper(puffer, encoding="ascii", errors="strict", newline="\n")
    monkeypatch.setattr(meldung.sys, "stderr", konsole)
    meldung.info("plan", "grün — fertig")
    konsole.flush()
    assert puffer.getvalue().decode("ascii").endswith(" INFO    [plan] gr?n ? fertig\n")


def test_eine_unbekannte_stufe_ist_ein_fehler_im_code():
    with pytest.raises(ValueError):
        meldung.zeile("DEBUG", "plan", "x")
