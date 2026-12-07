import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

import protokoll
from attrappe_server import Attrappe
from modellwahl import BYTE_JE_TOKEN, GRENZE_TURBO_TOKEN, GRENZE_GROSS_TOKEN, MODELL_TURBO, MODELL_GROSS

WURZEL = Path(__file__).resolve().parent.parent
LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
M32 = MODELL_TURBO
M64 = MODELL_GROSS
GRENZE_32K_BYTE = int(GRENZE_TURBO_TOKEN * BYTE_JE_TOKEN)  # die Zahlen hält seit K19 test_bl8_fenster_eintraege fest
GRENZE_64K_BYTE = int(GRENZE_GROSS_TOKEN * BYTE_JE_TOKEN)
PNG = b"\x89PNG\r\n\x1a\n" + b"x" * 8


class Umgebung:
    def __init__(self, tmp_path):
        self.raw = tmp_path / "raw"
        self.notizen = tmp_path / "notizen"
        self.raw.mkdir()
        self.zustand = tmp_path / "lms.json"
        self.zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}))

    def starte(self, url, *args, **extra):
        env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
        env.update(WERKBANK_URL=url, WERKBANK_LMS=str(LMS), WERKBANK_RAW=str(self.raw),
                   WERKBANK_NOTIZEN=str(self.notizen), ATTRAPPE_LMS_ZUSTAND=str(self.zustand))
        env.update(extra)
        return subprocess.run([sys.executable, "werkbank.py", "notiz", *map(str, args)],
                              cwd=WURZEL, env=env, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")

    def lms(self):
        return json.loads(self.zustand.read_text())


@pytest.fixture
def umg(tmp_path):
    return Umgebung(tmp_path)


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def test_bild_mit_kopf_ablage_und_anfrage(umg):
    bild = umg.raw / "unter" / "bild.png"
    bild.parent.mkdir()
    bild.write_bytes(PNG)
    vorher = _sha(bild)
    with Attrappe() as a:
        r = umg.starte(a.url, bild)
    assert r.returncode == 0, r.stderr
    koerper = a.anfragen[0]["koerper"]
    assert koerper["model"] == M32
    assert koerper["reasoning_effort"] == "medium"
    assert koerper["max_tokens"] == 4096
    teile = koerper["messages"][0]["content"]
    assert teile[0]["type"] == "text" and teile[0]["text"].startswith("Du bekommst ein Bild")
    assert teile[1]["type"] == "image_url"
    assert teile[1]["image_url"]["url"].startswith("data:image/png;base64,")
    text = (umg.notizen / "unter" / "bild.png.md").read_text(encoding="utf-8")
    assert text.startswith("---\n")
    kopf, _, rest = text[4:].partition("\n---\n")
    for feld in ("quelle", "sha256", "modell", "erstellt", "sekunden",
                 "prompt_token", "ausgabe_token", "denk_token"):
        assert f"\n{feld}:" in "\n" + kopf
    assert vorher in kopf and "unter/bild.png" in kopf
    assert rest.strip() and "<think>" not in rest
    assert _sha(bild) == vorher
    (zeile,) = protokoll.lies(umg.notizen)
    assert zeile["ergebnis"] == "ok" and zeile["modell"] == M32 and zeile["art"] == "bild"


def test_text_anfrage(umg):
    t = umg.raw / "a.md"
    t.write_text("Inhalt der Datei", encoding="utf-8")
    with Attrappe() as a:
        r = umg.starte(a.url, t)
    assert r.returncode == 0, r.stderr
    koerper = a.anfragen[0]["koerper"]
    assert koerper["max_tokens"] == 8192 and koerper["reasoning_effort"] == "medium"
    (teil,) = koerper["messages"][0]["content"]
    assert teil["text"].endswith("--- TEXT ---\nInhalt der Datei")


@pytest.mark.parametrize("groesse,modell", [(GRENZE_32K_BYTE, M32), (GRENZE_32K_BYTE + 1, M64),
                                            (GRENZE_64K_BYTE, M64)])
def test_textgrenzen_ueber_den_aufruf(umg, groesse, modell):
    t = umg.raw / "a.txt"
    t.write_bytes(b"a" * groesse)
    with Attrappe() as a:
        r = umg.starte(a.url, t)
    assert r.returncode == 0, r.stderr
    assert a.anfragen[0]["koerper"]["model"] == modell


@pytest.mark.parametrize("name,inhalt", [
    ("a.wav", b"RIFF"), ("a.bmp", b"BM"), ("a.tiff", b"II*"), ("a.pdf", b"%PDF"),
    ("leer.txt", b""), ("latin.txt", "Größe".encode("latin-1")),
    ("lang.txt", b"a" * (GRENZE_64K_BYTE + 1)),
], ids=["ton", "bmp", "tiff", "pdf", "leer", "latin1", "zu-lang"])
def test_abgelehnt_ohne_anfrage(umg, name, inhalt):
    d = umg.raw / name
    d.write_bytes(inhalt)
    with Attrappe() as a:
        r = umg.starte(a.url, d)
    assert r.returncode == 3
    assert r.stderr.strip()
    assert a.anfragen == []
    assert not list(umg.notizen.glob("*.md"))
    (zeile,) = protokoll.lies(umg.notizen)
    assert zeile["ergebnis"] == "abgelehnt" and zeile["grund"]
    assert not [x for x in umg.lms()["aufrufe"] if x[0] == "load"]


def test_fehlende_datei_exit_3(umg):
    with Attrappe() as a:
        r = umg.starte(a.url, umg.raw / "gibtsnicht.png")
    assert r.returncode == 3 and a.anfragen == []


def test_pfad_mit_punktpunkt_abgelehnt(umg):
    (umg.raw / "unter").mkdir()
    (umg.raw / "bild.png").write_bytes(PNG)
    with Attrappe() as a:
        r = umg.starte(a.url, umg.raw / "unter" / ".." / "bild.png")
    assert r.returncode == 3 and a.anfragen == []
    assert not umg.notizen.exists() or not list(umg.notizen.rglob("*.md"))


def test_datei_ausserhalb_des_eingangs_trifft_keine_eingangsnotiz(umg, tmp_path):
    """HM-3: gleicher Name draussen und im Eingang darf sich nicht ueberschreiben."""
    (umg.raw / "x.png").write_bytes(PNG)
    fremd = tmp_path / "fremd"
    fremd.mkdir()
    (fremd / "x.png").write_bytes(PNG + b"anders")
    fremd2 = tmp_path / "fremd2"
    fremd2.mkdir()
    (fremd2 / "x.png").write_bytes(PNG + b"drittes")
    with Attrappe() as a:
        assert umg.starte(a.url, umg.raw / "x.png").returncode == 0
        eingang = (umg.notizen / "x.png.md").read_text(encoding="utf-8")
        r = umg.starte(a.url, fremd / "x.png")
        r2 = umg.starte(a.url, fremd2 / "x.png")
    assert r.returncode == 0 and r2.returncode == 0, r.stderr + r2.stderr
    assert (umg.notizen / "x.png.md").read_text(encoding="utf-8") == eingang
    fremde = list((umg.notizen / "extern").rglob("x.png.md"))
    assert len(fremde) == 2


@pytest.mark.parametrize("raw,notizen", [("raw", "raw/n"), ("n/raw", "n"), ("raw", "raw")])
def test_notizordner_und_eingang_ueberlappen_exit_2(umg, tmp_path, raw, notizen):
    (tmp_path / raw).mkdir(parents=True, exist_ok=True)
    (tmp_path / raw / "b.png").write_bytes(PNG)
    with Attrappe() as a:
        r = umg.starte(a.url, tmp_path / raw / "b.png",
                       WERKBANK_RAW=str(tmp_path / raw), WERKBANK_NOTIZEN=str(tmp_path / notizen))
    assert r.returncode == 2 and a.anfragen == []
    assert not (tmp_path / notizen / "protokoll.jsonl").exists()


def test_abgeschnitten_exit_5_keine_notiz(umg):
    (umg.raw / "b.png").write_bytes(PNG)
    with Attrappe(modus="length") as a:
        r = umg.starte(a.url, umg.raw / "b.png")
    assert r.returncode == 5
    # K26 (BL-34): nach der abgeschnittenen Antwort Notizen zum Strom unter strom/, nie eine Notiz zum Bild
    assert {p.parent for p in umg.notizen.rglob("*.md")} == {umg.notizen / "strom"}
    (zeile,) = protokoll.lies(umg.notizen)
    assert zeile["ergebnis"] == "fehler" and zeile["exit"] == 5


def test_mehrere_dateien_groesster_code(umg):
    (umg.raw / "b.png").write_bytes(PNG)
    (umg.raw / "c.wav").write_bytes(b"RIFF")
    with Attrappe() as a:
        r = umg.starte(a.url, umg.raw / "b.png", umg.raw / "c.wav")
    assert r.returncode == 3
    assert (umg.notizen / "b.png.md").is_file()
    assert "b.png" in r.stdout and "c.wav" in r.stderr


def test_modell_wird_ausdruecklich_geladen_und_bleibt(umg):
    (umg.raw / "b.png").write_bytes(PNG)
    with Attrappe() as a:
        r = umg.starte(a.url, umg.raw / "b.png")
    assert r.returncode == 0, r.stderr
    z = umg.lms()
    assert any(a[:3] == ["load", M32, "--yes"] for a in z["aufrufe"])  # K26: auch mit --ttl
    assert z["geladen"] == [M32]  # K26 (BL-33): bleibt geladen


def test_hilfe_nennt_verb_und_variablen():
    r = subprocess.run([sys.executable, "werkbank.py", "--hilfe"], cwd=WURZEL,
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0
    for wort in ("notiz", "WERKBANK_URL", "WERKBANK_LMS", "WERKBANK_RAW", "WERKBANK_NOTIZEN"):
        assert wort in r.stdout
    assert "notiz --alle" in r.stdout
    # jede im Code gelesene Variable steht in der Hilfe (HM-9)
    gelesen = set()
    for q in WURZEL.glob("*.py"):
        gelesen |= set(re.findall(r"WERKBANK_[A-Z]+", q.read_text(encoding="utf-8")))
    assert "WERKBANK_SPERRE" in gelesen
    for name in gelesen:
        assert name in r.stdout, name


def _alle(umg, url, **extra):
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    env.update(WERKBANK_URL=url, WERKBANK_LMS=str(LMS), WERKBANK_RAW=str(umg.raw),
               WERKBANK_NOTIZEN=str(umg.notizen), ATTRAPPE_LMS_ZUSTAND=str(umg.zustand))
    env.update(extra)
    return subprocess.run([sys.executable, "werkbank.py", "notiz", "--alle"],
                          cwd=WURZEL, env=env, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def _bestuecke(umg):
    for i in (1, 2, 3):
        (umg.raw / f"b{i}.png").write_bytes(PNG + bytes([i]))
    (umg.raw / "unter").mkdir()
    (umg.raw / "unter" / "kurz.md").write_text("kurz", encoding="utf-8")
    (umg.raw / "lang.txt").write_bytes(b"a" * (GRENZE_32K_BYTE + 6000))  # das große Modell


def test_alle_gruppiert_nach_modell_ein_wechsel_und_zusammenfassung(umg):
    _bestuecke(umg)
    (umg.raw / "x.wav").write_bytes(b"RIFF")
    with Attrappe() as a:
        r = _alle(umg, a.url)
    assert r.returncode == 3
    modelle = [x["koerper"]["model"] for x in a.anfragen]
    assert sorted(modelle) == [M32] * 4 + [M64]
    assert modelle == [M32] * 4 + [M64]
    ladungen = [x for x in umg.lms()["aufrufe"] if x[0] in ("load", "unload")]
    assert [x[:2] for x in ladungen] == [["load", M32], ["unload", M32], ["load", M64]]  # K26: M64 bleibt
    assert r.stdout.index("Zusammenfassung") < r.stdout.index(f"Summe {M32}")
    assert f"Summe {M64}" in r.stdout
    for name in ("b1.png", "kurz.md", "lang.txt", "x.wav"):
        assert name in r.stdout.split("Zusammenfassung")[1]
    # Ablehnung vor dem ersten Modellaufruf
    zeilen = protokoll.lies(umg.notizen)
    assert zeilen[0]["ergebnis"] == "abgelehnt"


def test_alle_zweiter_lauf_ohne_anfrage_und_geaenderte_datei_neu(umg):
    _bestuecke(umg)
    with Attrappe() as a:
        assert _alle(umg, a.url).returncode == 0
    with Attrappe() as a:
        r = _alle(umg, a.url)
    assert r.returncode == 0 and a.anfragen == []
    (umg.raw / "b2.png").write_bytes(PNG + b"neu")
    with Attrappe() as a:
        r = _alle(umg, a.url)
    assert r.returncode == 0, r.stderr
    assert len(a.anfragen) == 1


def test_alle_uebergeht_versteckte_dateien_und_ordner(umg):
    (umg.raw / ".obsidian").mkdir()
    (umg.raw / ".obsidian" / "app.json").write_text("{}", encoding="utf-8")
    (umg.raw / ".versteckt.png").write_bytes(PNG)
    (umg.raw / "b.png").write_bytes(PNG)
    with Attrappe() as a:
        r = _alle(umg, a.url)
    assert r.returncode == 0, r.stderr
    assert len(a.anfragen) == 1
    assert not (umg.notizen / ".obsidian").exists()


def test_alle_mit_dateien_oder_ohne_angabe_exit_2(umg):
    (umg.raw / "b.png").write_bytes(PNG)
    with Attrappe() as a:
        assert umg.starte(a.url).returncode == 2
        env = dict(os.environ, WERKBANK_URL=a.url, WERKBANK_RAW=str(umg.raw),
                   WERKBANK_NOTIZEN=str(umg.notizen))
        r = subprocess.run([sys.executable, "werkbank.py", "notiz", "--alle", "x.png"],
                           cwd=WURZEL, env=env, capture_output=True, text=True)
    assert r.returncode == 2 and a.anfragen == []


class _Sitzung:
    def modell(self, name):
        return 0.0


def _erzeuge_mit(umg, auftrag_fn, monkeypatch):
    import lmrest
    import notiz
    (umg.raw / "b.png").write_bytes(PNG)
    monkeypatch.setattr(lmrest, "auftrag", auftrag_fn)
    return notiz, lambda: notiz.erzeuge(umg.raw / "b.png", umg.raw, umg.notizen,
                                        "http://127.0.0.1:1", _Sitzung)


def test_hm1_strg_c_schreibt_protokollzeile(umg, monkeypatch):
    def abbruch(*a, **k):
        raise KeyboardInterrupt
    _, lauf = _erzeuge_mit(umg, abbruch, monkeypatch)
    with pytest.raises(KeyboardInterrupt):
        lauf()
    (zeile,) = protokoll.lies(umg.notizen)
    assert zeile["ergebnis"] == "fehler" and zeile["exit"] == 130


def test_hm1_schreibfehler_der_notiz_schreibt_protokollzeile(umg, monkeypatch):
    from types import SimpleNamespace
    ok = SimpleNamespace(text="t", prompt_token=1, ausgabe_token=1, denk_token=0,
                         einlesen_s=0.1, erzeugen_s=0.1)
    _, lauf = _erzeuge_mit(umg, lambda *a, **k: ok, monkeypatch)
    umg.notizen.mkdir()
    (umg.notizen / "b.png.md").mkdir()
    with pytest.raises(OSError):
        lauf()
    (zeile,) = protokoll.lies(umg.notizen)
    assert zeile["ergebnis"] == "fehler" and zeile["exit"] == 1


def test_hm6_gescheiterter_serverstart_wird_nur_einmal_versucht(umg, monkeypatch, capsys):
    import lmsteuerung
    import werkbank
    for i in (1, 2, 3):
        (umg.raw / f"c{i}.png").write_bytes(PNG + bytes([i]))
    eintritte = []

    class Kaputt:
        def __init__(self, **kw):
            pass

        def __enter__(self):
            eintritte.append(1)
            raise lmsteuerung.LmStudioFehler("Server kommt nicht hoch")

        def __exit__(self, *a):
            return False

    monkeypatch.setattr(lmsteuerung, "Sitzung", Kaputt)
    monkeypatch.setenv("WERKBANK_RAW", str(umg.raw))
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(umg.notizen))
    monkeypatch.setenv("WERKBANK_URL", "http://127.0.0.1:1")
    assert werkbank.main(["notiz", "--alle"]) == 4
    assert len(eintritte) == 1
    assert capsys.readouterr().err.count("Server kommt nicht hoch") >= 3


def test_hm6_gescheitertes_laden_wird_je_modell_nur_einmal_versucht(umg, monkeypatch):
    import lmsteuerung
    import werkbank
    for i in (1, 2, 3):
        (umg.raw / f"c{i}.png").write_bytes(PNG + bytes([i]))
    ladungen = []

    class Laedt:
        def __init__(self, **kw):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def modell(self, name):
            ladungen.append(name)
            raise lmsteuerung.LmStudioFehler("Laden scheitert")

    monkeypatch.setattr(lmsteuerung, "Sitzung", Laedt)
    monkeypatch.setenv("WERKBANK_RAW", str(umg.raw))
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(umg.notizen))
    monkeypatch.setenv("WERKBANK_URL", "http://127.0.0.1:1")
    assert werkbank.main(["notiz", "--alle"]) == 4
    assert len(ladungen) == 1


def test_hm10_gescheitertes_modell_sperrt_das_andere_nicht(umg, monkeypatch):
    import lmsteuerung
    import werkbank
    (umg.raw / "bild.png").write_bytes(PNG)
    (umg.raw / "lang.txt").write_bytes(b"a" * (GRENZE_32K_BYTE + 6000))  # das große Modell
    ladungen = []

    class Laedt:
        def __init__(self, **kw):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def modell(self, name):
            ladungen.append(name)
            if name == M32:
                raise lmsteuerung.LmStudioFehler("Laden scheitert")
            return 0.0

    monkeypatch.setattr(lmsteuerung, "Sitzung", Laedt)
    monkeypatch.setenv("WERKBANK_RAW", str(umg.raw))
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(umg.notizen))
    monkeypatch.setenv("WERKBANK_URL", "http://127.0.0.1:1")
    assert werkbank.main(["notiz", "--alle"]) == 4
    assert ladungen == [M32, M64]
    zeilen = {z["modell"]: z for z in protokoll.lies(umg.notizen)}
    assert zeilen[M32]["ergebnis"] == "fehler" and "Laden scheitert" in zeilen[M32]["grund"]
    assert "Laden scheitert" not in str(zeilen[M64].get("grund", ""))


def test_zu_kleines_fenster_endet_mit_exit_4_ohne_anfrage(umg):
    (umg.raw / "bild.png").write_bytes(PNG)
    z = umg.lms()
    z["fenster"] = {M32: 4096}
    umg.zustand.write_text(json.dumps(z))
    with Attrappe() as a:
        r = umg.starte(a.url, umg.raw / "bild.png")
        assert a.anfragen == []
    assert r.returncode == 4
    assert "Fenster" in r.stderr
    zeilen = [json.loads(l) for l in (umg.notizen / "protokoll.jsonl").read_text(encoding="utf-8").splitlines()]
    assert [x["ergebnis"] for x in zeilen] == ["fehler"]
    assert "Fenster" in str(zeilen[0])
