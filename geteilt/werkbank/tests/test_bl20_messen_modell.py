"""Abnahme K11, Stufe 5 (BL-20): Die Stichprobe merkt sich je Aufgabe das Modell aus der Token-Zahl
des Siebs; der Messlauf lädt je Modell einmal, erst das Turbo, dann das 64K-Modell. Ohne Karte:
Server und `lms` sind die Attrappen aus tests/."""
import json
import sys
from pathlib import Path

import bauauftrag
from attrappe_server import Attrappe, stueck
from k5_hilfe import ATTRAPPE_LMS, baue, messstand, umgebung
from modellwahl import MODELL_TURBO, MODELL_GROSS
from test_k5_quixbugs import QUIXBUGS

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "messstand"))
import messen  # noqa: E402

G32 = bauauftrag.GRENZE[MODELL_TURBO]  # die Zahl hält seit K19 tests/test_bl8_fenster_grenzen.py fest
ALT = QUIXBUGS["quixbugs/python_programs/addiere.py"]
NEU = QUIXBUGS["quixbugs/correct_python_programs/addiere.py"]
RICHTIG = f"datei: src/python_programs/addiere.py\n<<<<<<< SEARCH\n{ALT}=======\n{NEU}>>>>>>> REPLACE\n"


def _strom(text):
    return [stueck({"content": text}), stueck({}, finish="stop"),
            stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                          "completion_tokens_details": {"reasoning_tokens": 5}}), b"data: [DONE]\n\n"]


def _sieb(tmp_path):
    def a(name, token, tauglich=True):
        return {"benchmark": "quixbugs", "name": name, "art": "fehler", "teil": "", "tauglich": tauglich,
                "grund": None if tauglich else "zu groß", "detail": None, "token": token, "sekunden": 1.0}
    pfad = tmp_path / "sieb.json"
    pfad.write_text(json.dumps({"stand": "abc1234", "zeit": "x", "daten": "x", "benchmarks": {
        "quixbugs": {"aufgaben": 5, "tauglich": 4, "gruende": {"zu groß": 1}}}, "aufgaben": [
        a("klein", G32), a("mittel", G32 + 1), a("rand", bauauftrag.GRENZE[MODELL_GROSS]), a("ohne", None),
        a("gross", 60000, tauglich=False)]}), encoding="utf-8")
    return pfad


def test_stichprobe_merkt_das_modell_aus_der_token_zahl(tmp_path):
    ziel = tmp_path / "stichprobe.json"
    r = messstand(tmp_path, "stichprobe", "--sieb", _sieb(tmp_path), "--stichprobe", ziel, "--anzahl", 20)
    assert r.returncode == 0, r.stderr
    je_name = {x["name"]: x for x in json.loads(ziel.read_text(encoding="utf-8"))["aufgaben"]}
    assert set(je_name) == {"klein", "mittel", "rand", "ohne"}
    assert je_name["klein"]["modell"] == MODELL_TURBO
    assert je_name["mittel"]["modell"] == MODELL_GROSS
    assert je_name["rand"]["modell"] == MODELL_GROSS
    assert "modell" not in je_name["ohne"]


def test_messlauf_laedt_je_modell_erst_turbo_dann_64k(tmp_path):
    daten = baue(tmp_path, QUIXBUGS)
    stichprobe = tmp_path / "stichprobe.json"
    stichprobe.write_text(json.dumps({"stand": "x", "zeit": "x", "sieb": "x", "anzahl": 2, "aufgaben": [
        {"benchmark": "quixbugs", "name": "addiere", "art": "fehler", "teil": "", "modell": MODELL_GROSS},
        {"benchmark": "quixbugs", "name": "gleich", "art": "fehler", "teil": ""}]}), encoding="utf-8")
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}), encoding="utf-8")
    messlauf = tmp_path / "messlauf.jsonl"
    with Attrappe("eigen", stuecke=_strom(RICHTIG)) as a:
        env = umgebung(tmp_path, WERKBANK_URL=a.url, WERKBANK_LMS=ATTRAPPE_LMS, ATTRAPPE_LMS_ZUSTAND=zustand)
        r = messstand(tmp_path, "messen", "--stichprobe", stichprobe, "--messlauf", messlauf,
                      "--arbeit", tmp_path / "arbeit", "--daten", daten, "--laeufe", 1, env=env)
    assert r.returncode == 0, r.stderr[-2000:]
    sitzungen = [z for z in r.stderr.splitlines() if z.startswith("[messen] sitzung ")]
    assert sitzungen == [f"[messen] sitzung modell={MODELL_TURBO} offen=1 selbsttest=0",
                         f"[messen] sitzung modell={MODELL_GROSS} offen=1 selbsttest=0"]
    z = json.loads(zustand.read_text(encoding="utf-8"))
    assert [x[1] for x in z["aufrufe"] if x[:1] == ["load"]][:2] == [MODELL_TURBO, MODELL_GROSS]
    # K26 (BL-33): Ein Modell bleibt geladen; welches, wählt das innere bau (für addiere das Turbo).
    assert len(z["geladen"]) == 1
    zeilen = [json.loads(x) for x in messlauf.read_text(encoding="utf-8").splitlines() if x.strip()]
    assert [x["name"] for x in zeilen] == ["gleich", "addiere"]
    assert all("modell" in x for x in zeilen)


def _stichprobe_mit(tmp_path, modell):
    pfad = tmp_path / "stichprobe.json"
    pfad.write_text(json.dumps({"stand": "x", "zeit": "x", "sieb": "x", "anzahl": 2, "aufgaben": [
        {"benchmark": "quixbugs", "name": "gleich", "art": "fehler", "teil": ""},
        {"benchmark": "quixbugs", "name": "addiere", "art": "fehler", "teil": "", "modell": modell}]}),
        encoding="utf-8")
    return pfad


def test_hm55_unbekanntes_modell_in_der_stichprobe_ist_exit_2(tmp_path):
    """HM-55: ein `modell` außerhalb der zwei Modelle (Tippfehler, Liste) lehnt der Messlauf beim Lesen ab."""
    for wert in ("lokal/anderes", ["x"], 5):
        stichprobe = _stichprobe_mit(tmp_path, wert)
        r = messstand(tmp_path, "messen", "--stichprobe", stichprobe, "--messlauf", tmp_path / "m.jsonl",
                      "--arbeit", tmp_path / "arbeit", "--daten", tmp_path / "daten", "--laeufe", 1)
        assert r.returncode == 2, (wert, r.stderr[-1500:])
        assert "Eintrag 2" in r.stderr and "modell" in r.stderr and "stichprobe.json" in r.stderr
    for gut in (None, MODELL_TURBO, MODELL_GROSS):
        assert len(messen.lies_stichprobe(_stichprobe_mit(tmp_path, gut))) == 2
