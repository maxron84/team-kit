"""K5 Stufe 5 (plans/team-kaskade-5-benchmarks.md): Stichprobe, Messlauf, Auswertung — ohne Karte.
Das Modell ist die Server-Attrappe aus tests/, `lms` die Attrappe tests/attrappe_lms.py."""
import hashlib
import json
import os
from pathlib import Path

from attrappe_server import Attrappe, stueck
from k5_hilfe import ATTRAPPE_LMS, baue, jsonl, lms_gerufen, messstand, umgebung
from lmsteuerung import _sperre_geben, _sperre_nehmen
from modellwahl import MODELL_TURBO
from test_k5_quixbugs import QUIXBUGS

ALT = QUIXBUGS["quixbugs/python_programs/addiere.py"]
NEU = QUIXBUGS["quixbugs/correct_python_programs/addiere.py"]
RICHTIG = f"datei: src/python_programs/addiere.py\n<<<<<<< SEARCH\n{ALT}=======\n{NEU}>>>>>>> REPLACE\n"


def _strom(text):
    return [stueck({"content": text}), stueck({}, finish="stop"),
            stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                          "completion_tokens_details": {"reasoning_tokens": 5}}), b"data: [DONE]\n\n"]


def _aufgabe(benchmark, name, teil=""):
    return {"benchmark": benchmark, "name": name, "art": "fehler", "teil": teil}


def _stichprobe(tmp_path, *aufgaben):
    pfad = tmp_path / "stichprobe.json"
    pfad.write_text(json.dumps({"stand": "x", "zeit": "x", "sieb": "x", "anzahl": len(aufgaben),
                                "aufgaben": list(aufgaben)}), encoding="utf-8")
    return pfad


def _zeilen(pfad):
    return [json.loads(z) for z in pfad.read_text(encoding="utf-8").splitlines() if z.strip()]


def _sha(benchmark, name):
    return hashlib.sha256(f"{benchmark}/{name}".encode()).hexdigest()


def _lauf(b, n, teil, nr, code, versuche, sek):
    return {"benchmark": b, "name": n, "art": "fehler", "teil": teil, "lauf": nr, "exit": code, "sekunden": sek,
            "versuche": versuche, "laden_s": 0, "einlesen_s": 1, "erzeugen_s": 2, "prompt_token": 10,
            "ausgabe_token": 5, "denk_token": 1, "commit": None, "bericht": None, "zeit": "x"}


def _gesperrt(pfad):
    """Hält die Sperre `pfad`, wie es ein anderer Werkbank-Lauf täte."""
    pfad.parent.mkdir(parents=True, exist_ok=True)
    datei = _sperre_nehmen(pfad)
    assert datei is not None
    return datei


# --- Stichprobe -----------------------------------------------------------------------------------

def _sieb(tmp_path):
    def a(b, n, teil="", tauglich=True):
        return {"benchmark": b, "name": n, "art": "fehler", "teil": teil, "tauglich": tauglich,
                "grund": None if tauglich else "zu groß", "detail": None, "token": 10, "sekunden": 1.0}
    pfad = tmp_path / "sieb.json"
    pfad.write_text(json.dumps({"stand": "abc1234", "zeit": "x", "daten": "x", "benchmarks": {
        "quixbugs": {"aufgaben": 3, "tauglich": 2, "gruende": {"zu groß": 1}},
        "humanevalfix": {"aufgaben": 3, "tauglich": 3, "gruende": {}}}, "aufgaben": [
        a("quixbugs", "a"), a("quixbugs", "b"), a("quixbugs", "c", tauglich=False),
        a("humanevalfix", "h1", "x"), a("humanevalfix", "h2", "x"), a("humanevalfix", "h3", "y")]}),
        encoding="utf-8")
    return pfad


def test_stichprobe_reihum_nach_teil(tmp_path):
    sieb, ziel = _sieb(tmp_path), tmp_path / "stichprobe.json"
    r = messstand(tmp_path, "stichprobe", "--sieb", sieb, "--stichprobe", ziel, "--anzahl", 2)
    assert r.returncode == 0, r.stderr
    gewaehlt = [(x["benchmark"], x["name"]) for x in json.loads(ziel.read_text(encoding="utf-8"))["aufgaben"]]
    quix = sorted(["a", "b"], key=lambda n: _sha("quixbugs", n))
    x_erst = min(["h1", "h2"], key=lambda n: _sha("humanevalfix", n))
    assert gewaehlt == [("quixbugs", quix[0]), ("quixbugs", quix[1]), ("humanevalfix", x_erst),
                        ("humanevalfix", "h3")]
    assert "quixbugs: 2 von 2 tauglichen" in r.stdout and "humanevalfix: 2 von 3 tauglichen" in r.stdout
    erstes = ziel.read_text(encoding="utf-8")
    r = messstand(tmp_path, "stichprobe", "--sieb", sieb, "--stichprobe", ziel, "--anzahl", 2)
    assert json.loads(ziel.read_text(encoding="utf-8"))["aufgaben"] == json.loads(erstes)["aufgaben"]


def test_stichprobe_ohne_sieb(tmp_path):
    ziel = tmp_path / "stichprobe.json"
    r = messstand(tmp_path, "stichprobe", "--sieb", tmp_path / "fehlt.json", "--stichprobe", ziel)
    assert r.returncode == 2 and r.stderr.startswith("messstand: stichprobe: ") and not ziel.exists(), r.stderr


def test_stichprobe_nimmt_alle_wenn_es_weniger_gibt(tmp_path):
    sieb, ziel = _sieb(tmp_path), tmp_path / "stichprobe.json"
    assert messstand(tmp_path, "stichprobe", "--sieb", sieb, "--stichprobe", ziel, "--anzahl", 20).returncode == 0
    namen = [x["name"] for x in json.loads(ziel.read_text(encoding="utf-8"))["aufgaben"]]
    assert sorted(namen) == ["a", "b", "h1", "h2", "h3"] and namen[-1] != "h3"  # reihum: x, y, x


# --- Messlauf -------------------------------------------------------------------------------------

def _messen(tmp_path, antwort, zustand_vorher, *extra, laeufe=2):
    daten = baue(tmp_path, QUIXBUGS)
    stichprobe = _stichprobe(tmp_path, _aufgabe("quixbugs", "addiere"))
    zustand = tmp_path / "lms.json"
    if not zustand.exists():
        zustand.write_text(json.dumps(zustand_vorher), encoding="utf-8")
    with Attrappe("eigen", stuecke=_strom(antwort)) as a:
        env = umgebung(tmp_path, WERKBANK_URL=a.url, WERKBANK_LMS=ATTRAPPE_LMS, ATTRAPPE_LMS_ZUSTAND=zustand)
        r = messstand(tmp_path, "messen", "--stichprobe", stichprobe, "--messlauf", tmp_path / "messlauf.jsonl",
                      "--arbeit", tmp_path / "arbeit", "--daten", daten, "--laeufe", laeufe, *extra, env=env)
        anfragen = len(a.anfragen)
    return r, json.loads(zustand.read_text(encoding="utf-8")), anfragen


def test_messen_laedt_einmal_und_entlaedt(tmp_path):
    r, z, anfragen = _messen(tmp_path, RICHTIG, {"server": True, "geladen": [], "aufrufe": []})
    assert r.returncode == 0, r.stderr[-2000:]
    zeilen = _zeilen(tmp_path / "messlauf.jsonl")
    assert [(x["benchmark"], x["name"], x["lauf"], x["exit"], x["versuche"]) for x in zeilen] == [
        ("quixbugs", "addiere", 1, 0, 1), ("quixbugs", "addiere", 2, 0, 1)]
    for x in zeilen:
        assert (x["prompt_token"], x["ausgabe_token"], x["laden_s"]) == (100, 20, 0), x
        assert x["commit"] and x["bericht"] is None and x["sekunden"] > 0
    assert anfragen == 2
    assert [a[:3] for a in z["aufrufe"] if a[:1] == ["load"]] == [["load", MODELL_TURBO, "--yes"]]
    assert [a for a in z["aufrufe"] if a[:1] == ["unload"]] == []  # K26 (BL-33): bleibt geladen
    assert z["geladen"] == [MODELL_TURBO] and z["server"] is True
    assert "[messen] quixbugs/addiere Lauf 2/2: Exit 0, 1 Versuch(e)" in r.stdout
    assert lms_gerufen(tmp_path) == ""
    # nichts mehr offen: keine Anfrage, nichts geladen
    r, z2, anfragen = _messen(tmp_path, RICHTIG, None)
    assert r.returncode == 0 and anfragen == 0
    assert len(_zeilen(tmp_path / "messlauf.jsonl")) == 2
    assert not [a for a in z2["aufrufe"][len(z["aufrufe"]):] if a[:1] in (["load"], ["unload"])]


def test_messen_lehnt_ab_wenn_schon_ein_modell_geladen_ist(tmp_path):
    r, z, anfragen = _messen(tmp_path, RICHTIG, {"server": True, "geladen": ["fremdes-modell"], "aufrufe": []})
    assert r.returncode == 3 and "fremdes-modell" in r.stderr, r.stderr
    assert anfragen == 0 and z["geladen"] == ["fremdes-modell"]
    assert not [a for a in z["aufrufe"] if a[:1] in (["load"], ["unload"])]
    assert not (tmp_path / "messlauf.jsonl").exists() or _zeilen(tmp_path / "messlauf.jsonl") == []


def test_messen_haelt_die_maschinensperre(tmp_path):
    """Der ganze Messlauf ist eine Sitzung: Ist die Maschinensperre belegt, lädt messen nichts."""
    datei = _gesperrt(Path(os.environ["WERKBANK_SPERRE"]))
    try:
        r, z, anfragen = _messen(tmp_path, RICHTIG, {"server": True, "geladen": [], "aufrufe": []}, laeufe=1)
    finally:
        _sperre_geben(datei)
    assert r.returncode == 4 and "messstand: messen: " in r.stderr, r.stderr[-2000:]
    assert anfragen == 0 and not [a for a in z["aufrufe"] if a[:1] in (["load"], ["unload"])]
    assert not (tmp_path / "messlauf.jsonl").exists() or _zeilen(tmp_path / "messlauf.jsonl") == []


def test_messen_exit_4_ohne_zeile(tmp_path):
    """bau endet mit Exit 4 (hier: seine eigene Sperre ist belegt): keine Zeile, Ende mit 4; das Modell bleibt
    geladen (K26, BL-33)."""
    datei = _gesperrt(tmp_path / "arbeit" / "messen" / "bau.sperre")
    try:
        r, z, anfragen = _messen(tmp_path, RICHTIG, {"server": True, "geladen": [], "aufrufe": []})
    finally:
        _sperre_geben(datei)
    assert r.returncode == 4, r.stderr[-2000:]
    assert anfragen == 0
    assert not (tmp_path / "messlauf.jsonl").exists() or _zeilen(tmp_path / "messlauf.jsonl") == []
    assert [a[:3] for a in z["aufrufe"] if a[:1] == ["load"]] == [["load", MODELL_TURBO, "--yes"]]
    assert [a for a in z["aufrufe"] if a[:1] == ["unload"]] == []  # K26 (BL-33): bleibt geladen
    assert z["geladen"] == [MODELL_TURBO] and z["server"] is True


def test_kaputte_zeile_im_messlauf(tmp_path):
    """Eine Zeile ohne gültiges JSON: messen und auswerten enden mit Exit 2 und der Zeilennummer."""
    messlauf = tmp_path / "messlauf.jsonl"
    messlauf.write_text(jsonl([_lauf("quixbugs", "addiere", "", 1, 0, 1, 1.0)]) + '{"benchmark": "quix\n',
                        encoding="utf-8")
    vorher = messlauf.read_bytes()
    r, z, anfragen = _messen(tmp_path, RICHTIG, {"server": True, "geladen": [], "aufrufe": []})
    assert r.returncode == 2 and "Zeile 2" in r.stderr, r.stderr[-2000:]
    assert anfragen == 0 and not [a for a in z["aufrufe"] if a[:1] in (["load"], ["unload"])]
    assert messlauf.read_bytes() == vorher
    r = messstand(tmp_path, "auswerten", "--messlauf", messlauf, "--stichprobe", tmp_path / "stichprobe.json")
    assert r.returncode == 2 and "Zeile 2" in r.stderr, r.stderr


def test_messen_falsche_antwort(tmp_path):
    r, z, anfragen = _messen(tmp_path, "kein Block", {"server": True, "geladen": [], "aufrufe": []}, laeufe=1)
    assert r.returncode == 0, r.stderr[-2000:]
    (x,) = _zeilen(tmp_path / "messlauf.jsonl")
    assert (x["exit"], x["versuche"], x["commit"]) == (6, 3, None)
    assert x["bericht"] and Path(x["bericht"]).is_file()
    assert z["geladen"] == [MODELL_TURBO]  # K26 (BL-33): bleibt geladen


def test_selbsttest_ohne_karte(tmp_path):
    daten = baue(tmp_path, QUIXBUGS)
    stichprobe = _stichprobe(tmp_path, _aufgabe("quixbugs", "addiere"), _aufgabe("quixbugs", "schleife"))
    r = messstand(tmp_path, "messen", "--selbsttest", "--stichprobe", stichprobe, "--arbeit", tmp_path / "arbeit",
                  "--daten", daten, "--laeufe", 1)
    assert r.returncode == 0, r.stderr[-2000:]
    zeilen = _zeilen(tmp_path / "arbeit" / "selbsttest-messlauf.jsonl")
    assert sorted((x["name"], x["exit"]) for x in zeilen) == [("addiere", 0), ("schleife", 0)]
    assert lms_gerufen(tmp_path) == ""


def test_messen_ohne_stichprobe(tmp_path):
    r = messstand(tmp_path, "messen", "--stichprobe", tmp_path / "fehlt.json", "--messlauf", tmp_path / "m.jsonl",
                  "--arbeit", tmp_path / "arbeit")
    assert r.returncode == 2 and r.stderr.startswith("messstand: messen: "), r.stderr


# --- Auswertung -----------------------------------------------------------------------------------

def test_auswerten(tmp_path):
    stichprobe = _stichprobe(tmp_path, _aufgabe("quixbugs", "a"), _aufgabe("quixbugs", "b"),
                             _aufgabe("humanevalfix", "h1", "x"), _aufgabe("humanevalfix", "h3", "y"))
    messlauf = tmp_path / "messlauf.jsonl"
    messlauf.write_text(jsonl([
        _lauf("quixbugs", "a", "", 1, 0, 1, 10.0), _lauf("quixbugs", "a", "", 2, 0, 2, 20.0),
        _lauf("quixbugs", "b", "", 1, 6, 3, 30.0), _lauf("quixbugs", "b", "", 2, 6, 3, 40.0),
        _lauf("humanevalfix", "h1", "x", 1, 0, 1, 5.0), _lauf("humanevalfix", "h1", "x", 2, 3, 0, 1.0),
        _lauf("humanevalfix", "h3", "y", 1, 0, 1, 7.0)]), encoding="utf-8")
    r = messstand(tmp_path, "auswerten", "--messlauf", messlauf, "--stichprobe", stichprobe, "--laeufe", 2)
    assert r.returncode == 0, r.stderr
    zeilen = r.stdout.splitlines()
    assert "| Benchmark | Aufgaben | Läufe | gelöst | 5/5 | 0/5 | Versuche (gelöst) | Sekunden (Median) |" in zeilen
    assert "| quixbugs | 2 | 4 | 2 von 4 (50 %) | 1 | 1 | 1.5 | 25.0 |" in zeilen
    assert "| humanevalfix | 2 | 3 | 2 von 3 (67 %) | 0 | 0 | 1.0 | 5.0 |" in zeilen
    assert "| Benchmark | Teil | Läufe | gelöst |" in zeilen
    assert "| humanevalfix | x | 2 | 1 von 2 (50 %) |" in zeilen
    assert "| humanevalfix | y | 1 | 1 von 1 (100 %) |" in zeilen
    assert not [z for z in zeilen if z.startswith("| quixbugs |  |")]
    assert "- humanevalfix/h1 Lauf 2: Exit 3" in zeilen
    assert "Offen: 1 Läufe" in zeilen
    r = messstand(tmp_path, "auswerten", "--messlauf", tmp_path / "fehlt.jsonl", "--stichprobe", stichprobe)
    assert r.returncode == 2
