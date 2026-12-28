"""Welle S96 (Kit-BL-694, Kit-BL-696): die Werkbank lädt ihr Modell ohne den Teil für Bilder und mit so vielen Plätzen,
wie die Karte hat, erkennt, was wirklich geladen ist, und nutzt ein größeres Fenster. Der Owner am 2026-12-28: „das
lokale Teamkit soll erkennen welches Modell gerade läuft und wieviel Kontextfenster es zur Verfügung hat.“ „Und
entsprechend ausreizen können.“ LM Studio ist hier eine Attrappe mit einer Karte (attrappe_karte.py)."""
import json
import os
import threading
import urllib.request
from pathlib import Path

import pytest
from attrappe_server import Attrappe

import bauauftrag
import consultant
import einstellungen
import ladung
import lmsteuerung
import notiz
import stand
import werkbank
import zugleich
from modellwahl import MODELL_GROSS, MODELL_TURBO

LMS = Path(__file__).resolve().parent / "attrappe_karte.py"
TURBO_TEXT = "werkbank/" + MODELL_TURBO.split("/")[1] + "-text"
GROSS_TEXT = "werkbank/" + MODELL_GROSS.split("/")[1] + "-text"
EINTRAG = """# Angelegt 2026-11-03 von Hand
model: {name}
base:
  - key: haus/modell-27b-gguf
    sources:
      - type: huggingface
        user: Haus
        repo: Modell-27B-GGUF
metadataOverrides:
  domain: llm
  vision: true
  reasoning: true
config:
  load:
    fields:
      - key: llm.load.contextLength
        value: {fenster}
      - key: llm.load.speculativeDecoding.draftMtp
        value: {turbo}
"""


class Karte:
    """Ein Ordner von LM Studio mit zwei Einträgen für dieselbe Modelldatei und die Karte dazu."""

    def __init__(self, ort, bild=True):
        self.heim, self.datei = ort / "lmstudio", ort / "karte.json"
        for name, fenster, turbo in ((MODELL_TURBO, 45056, "true"), (MODELL_GROSS, 73728, "false")):
            self.yaml(name).parent.mkdir(parents=True)
            self.yaml(name).write_text(EINTRAG.format(name=name, fenster=fenster, turbo=turbo), encoding="utf-8")
        self.gewichte = self.heim / "models" / "Haus" / "Modell-27B-GGUF" / "Modell-27B-mtp.gguf"
        self.gewichte.parent.mkdir(parents=True)
        self.gewichte.write_bytes(b"gewichte")
        if bild:
            self.gewichte.with_name("mmproj-Modell-27B.gguf").write_bytes(b"bilder")
        self.setze()

    def yaml(self, name):
        return self.heim / "hub" / "models" / Path(*name.split("/")) / "model.yaml"

    def setze(self, **werte):
        self.datei.write_text(json.dumps({"heim": str(self.heim), "geladen": [], "aufrufe": [], **werte}),
                              encoding="utf-8")

    def stand(self):
        return json.loads(self.datei.read_text(encoding="utf-8"))

    def geladen(self):
        return [(e["identifier"], e["modelKey"], e["parallel"], e["contextLength"]) for e in self.stand()["geladen"]]

    def versuche(self):
        return [a for a in self.stand()["aufrufe"] if a[0] == "load"]


@pytest.fixture
def karte(tmp_path, monkeypatch):
    k = Karte(tmp_path)
    monkeypatch.setenv("ATTRAPPE_KARTE", str(k.datei))
    monkeypatch.setenv("WERKBANK_ZUGLEICH", "3")
    monkeypatch.setenv("WERKBANK_EINSTELLUNGEN", str(tmp_path / "einstellungen.toml"))
    monkeypatch.setattr(ladung, "heim", lambda lms: k.heim)
    for name in (MODELL_TURBO, MODELL_GROSS):  # wächst ein Fenster, wächst es nur in diesem Test
        monkeypatch.setitem(lmsteuerung.FENSTER, name, lmsteuerung.FENSTER[name])
    return k


def sitzung():
    return lmsteuerung.Sitzung(url=lmsteuerung.VORGABE_URL, lms=str(LMS), erreichbar_fn=lambda u: True)


# --- der Zwilling ohne den Teil für Bilder ---------------------------------------------------------------------------

def test_der_zwilling_ist_dieselbe_datei_unter_einem_zweiten_namen(karte, capsys):
    vorher = karte.yaml(MODELL_TURBO).read_text(encoding="utf-8")
    assert ladung.zwilling(str(LMS), MODELL_TURBO) == TURBO_TEXT
    zweite = karte.heim / "models" / "werkbank-text" / "Modell-27B-Text" / "Modell-27B-mtp.gguf"
    assert os.path.samefile(zweite, karte.gewichte)  # ein harter Link: kein Platz auf der Platte
    assert [d.name for d in zweite.parent.iterdir()] == [zweite.name]  # kein mmproj daneben
    neu = karte.yaml(TURBO_TEXT).read_text(encoding="utf-8")
    assert f"model: {TURBO_TEXT}\nbase:\n  - key: werkbank-text/modell-27b-text\n    sources: []\n" in neu
    assert "  vision: false\n" in neu and "vision: true" not in neu
    assert neu.endswith(vorher[vorher.index("  reasoning: true"):])  # alles andere steht da wie im Eintrag des Menschen
    assert karte.yaml(MODELL_TURBO).read_text(encoding="utf-8") == vorher
    assert "0,9 GB" in capsys.readouterr().err


def test_ein_zweites_mal_schreibt_er_nichts_und_folgt_einer_aenderung(karte, capsys):
    ladung.zwilling(str(LMS), MODELL_TURBO)
    capsys.readouterr()
    stand = karte.yaml(TURBO_TEXT).stat().st_mtime_ns
    assert ladung.zwilling(str(LMS), MODELL_TURBO) == TURBO_TEXT
    assert karte.yaml(TURBO_TEXT).stat().st_mtime_ns == stand and capsys.readouterr().err == ""
    datei = karte.yaml(MODELL_TURBO)
    datei.write_text(datei.read_text(encoding="utf-8").replace("45056", "40960"), encoding="utf-8")
    ladung.zwilling(str(LMS), MODELL_TURBO)
    assert "value: 40960" in karte.yaml(TURBO_TEXT).read_text(encoding="utf-8")


def test_ohne_teil_fuer_bilder_gibt_es_nichts_zu_sparen(tmp_path, monkeypatch):
    k = Karte(tmp_path, bild=False)
    monkeypatch.setattr(ladung, "heim", lambda lms: k.heim)
    assert ladung.zwilling(str(LMS), MODELL_TURBO) is None
    assert not (k.heim / "models" / "werkbank-text").exists()


@pytest.mark.parametrize("was", ["base:", "model:", "        repo: Modell-27B-GGUF\n"])
def test_eine_andere_form_des_eintrags_bleibt_wie_sie_ist(karte, was):
    datei = karte.yaml(MODELL_TURBO)
    datei.write_text(datei.read_text(encoding="utf-8").replace(was, "x" + was.strip()), encoding="utf-8")
    assert ladung.zwilling(str(LMS), MODELL_TURBO) is None
    assert not karte.yaml(TURBO_TEXT).exists()


def test_geht_das_anlegen_nicht_laeuft_es_wie_bisher(karte, monkeypatch, capsys):
    def voll(*a):
        raise OSError("kein Platz")
    monkeypatch.setattr(os, "link", voll)
    with sitzung() as s:
        s.modell(MODELL_TURBO)
        assert karte.geladen() == [(MODELL_TURBO, MODELL_TURBO, 1, 45056)]
    assert "es geht wie bisher weiter: kein Platz" in capsys.readouterr().err


def test_heim_nennt_nur_den_ordner_von_lm_studio(tmp_path):
    lms = tmp_path / "lmstudio" / "bin" / "lms"
    lms.parent.mkdir(parents=True)
    lms.write_text("", encoding="utf-8")
    assert ladung.heim(lms) is None  # noch kein hub/models
    (tmp_path / "lmstudio" / "hub" / "models").mkdir(parents=True)
    assert ladung.heim(lms) == (tmp_path / "lmstudio").resolve()
    assert ladung.heim(LMS) is None and ladung.heim(tmp_path / "fehlt") is None


# --- laden, so viel auf die Karte passt ------------------------------------------------------------------------------

def test_der_turbo_laedt_ohne_bilder_mit_drei_plaetzen_unter_seinem_namen(karte, capsys):
    with sitzung() as s:
        s.modell(MODELL_TURBO)
        assert karte.geladen() == [(MODELL_TURBO, TURBO_TEXT, 3, 45056)]
        assert s.plaetze(MODELL_TURBO) == 3
        assert lmsteuerung.geladene_modelle(str(LMS)) == [MODELL_TURBO]
        s.modell(MODELL_TURBO)  # schon da: nicht noch einmal
    lmsteuerung.schluss(str(LMS))
    assert len(karte.versuche()) == 1 and karte.geladen() == []
    befehl = karte.versuche()[0]
    assert befehl[1:3] == [TURBO_TEXT, "--yes"] and "--speculative-draft-mtp" in befehl and "--ttl" in befehl
    assert ("geladen: " + TURBO_TEXT + f" ({MODELL_TURBO}): 45.056 Token Fenster, bis zu 3 Anfragen zugleich, ohne den "
            "Teil für Bilder") in capsys.readouterr().err


def test_das_grosse_fenster_laedt_mit_einem_platz_und_dem_turbo_derselben_datei(karte):
    with sitzung() as s:
        s.modell(MODELL_GROSS)
        assert karte.geladen() == [(MODELL_GROSS, GROSS_TEXT, 1, 73728)]
    assert "--speculative-draft-mtp" in karte.versuche()[0]


def test_ohne_zugleich_ein_platz(karte, monkeypatch):
    monkeypatch.setenv("WERKBANK_ZUGLEICH", "1")
    with sitzung() as s:
        s.modell(MODELL_TURBO)
        assert karte.geladen() == [(MODELL_TURBO, TURBO_TEXT, 1, 45056)]


def test_was_nicht_auf_die_karte_passt_kommt_kleiner_und_gemerkt(karte, monkeypatch):
    karte.setze(hoechstens={TURBO_TEXT: 2})
    for versuche in (2, 1):  # beim zweiten Mal beginnt es gleich mit zwei Plätzen
        karte.setze(hoechstens={TURBO_TEXT: 2})
        with sitzung() as s:
            s.modell(MODELL_TURBO)
            assert s.plaetze(MODELL_TURBO) == 2 and len(karte.versuche()) == versuche
    uhr = ladung.time.time
    monkeypatch.setattr(ladung.time, "time", lambda: uhr() + ladung.GEMERKT_S + 1)  # am nächsten Tag: noch einmal alles
    karte.setze()
    with sitzung() as s:
        s.modell(MODELL_TURBO)
        assert s.plaetze(MODELL_TURBO) == 3


def test_geht_nur_der_eintrag_des_menschen_dann_der(karte):
    karte.setze(hoechstens={TURBO_TEXT: 0})
    with sitzung() as s:
        s.modell(MODELL_TURBO)
        assert karte.geladen() == [(MODELL_TURBO, MODELL_TURBO, 1, 45056)] and s.plaetze(MODELL_TURBO) == 1


def test_faellt_das_modell_mitten_in_einer_anfrage_aus_laedt_es_kleiner(karte, capsys):
    with sitzung() as s:
        s.modell(MODELL_TURBO)
        assert not s.abgestuerzt(MODELL_TURBO)  # es ist noch da: Die Anfrage scheiterte an etwas anderem
        z = karte.stand()
        karte.datei.write_text(json.dumps(dict(z, geladen=[])), encoding="utf-8")
        assert s.abgestuerzt(MODELL_TURBO)
        s.modell(MODELL_TURBO)
        assert s.plaetze(MODELL_TURBO) == 2
    assert "die Karte war voll" in capsys.readouterr().err


# --- was schon geladen ist -------------------------------------------------------------------------------------------

def test_von_hand_geladen_kommt_nach_dem_lauf_zurueck(karte):
    karte.setze(geladen=[{"identifier": MODELL_TURBO, "modelKey": MODELL_TURBO, "vision": True, "parallel": 1,
                          "contextLength": 45056}])
    with sitzung() as s:
        s.modell(MODELL_TURBO)
        assert karte.geladen() == [(MODELL_TURBO, TURBO_TEXT, 3, 45056)]
    lmsteuerung.schluss(str(LMS))
    assert karte.geladen() == [(MODELL_TURBO, MODELL_TURBO, 1, 45056)]


def test_mit_einem_bild_der_eintrag_der_bilder_sieht(karte):
    with sitzung() as s:
        s.modell(MODELL_GROSS)
        s.bild = True
        s.modell(MODELL_GROSS)
        assert karte.geladen() == [(MODELL_GROSS, MODELL_GROSS, 1, 73728)]
        s.bild = False
        s.modell(MODELL_GROSS)
        assert karte.geladen() == [(MODELL_GROSS, GROSS_TEXT, 1, 73728)]


def test_ein_groesseres_fenster_nutzt_die_werkbank_ganz(karte):
    vorher = bauauftrag.GRENZE[MODELL_TURBO]
    karte.setze(melden={TURBO_TEXT: 65536})
    with sitzung() as s:
        s.modell(MODELL_TURBO)
    assert lmsteuerung.FENSTER[MODELL_TURBO] == 65536
    assert bauauftrag.GRENZE[MODELL_TURBO] == vorher + 65536 - 45056
    assert bauauftrag.max_tokens("a" * 86016) == 65536 - 28672  # die Antwort bekommt den ganzen Rest


def test_ein_fremdes_modell_auf_der_karte_steht_in_der_meldung(karte):
    karte.setze(fremde=["haus/grosses-modell"], geladen=[
        {"identifier": "haus/grosses-modell", "modelKey": "haus/grosses-modell", "displayName": "Großes Modell",
         "contextLength": 32768, "parallel": 4}])
    with sitzung() as s, pytest.raises(lmsteuerung.LmStudioFehler) as e:
        s.modell(MODELL_TURBO)
    assert "In LM Studio ist Großes Modell (haus/grosses-modell): 32.768 Token Fenster, bis zu 4 A" in str(e.value)
    assert "werkbank.py einstellen --laufendes" in str(e.value)
    assert karte.geladen()[0][0] == "haus/grosses-modell"  # es bleibt geladen


def test_vllm_mit_groesserem_fenster(monkeypatch):
    monkeypatch.setattr(lmsteuerung, "HOSTER", "vllm")
    monkeypatch.setitem(lmsteuerung.FENSTER, MODELL_TURBO, lmsteuerung.FENSTER[MODELL_TURBO])
    monkeypatch.setattr(lmsteuerung, "angebotene_modelle", lambda url: {MODELL_TURBO: 98304})
    monkeypatch.setenv("WERKBANK_ZUGLEICH", "3")
    with sitzung() as s:
        s.modell(MODELL_TURBO)
        assert s.plaetze(MODELL_TURBO) == 3
    assert lmsteuerung.FENSTER[MODELL_TURBO] == 98304


def test_das_groesste_fenster_das_passt(karte):
    """Zuerst mit allen Plätzen, dann mit einem."""
    def suche(**werte):
        karte.setze(**werte)
        return ladung.groesstes_fenster(str(LMS), MODELL_GROSS, lmsteuerung.laden, lmsteuerung.entladen)

    assert suche(fenster_bis=57344) == 57344 and karte.geladen() == []
    assert [b[b.index("--parallel") + 1] for b in karte.versuche()] == ["3"] * 4
    assert suche(fenster_bis=32768) == 32768  # kleiner als GENUG: lieber das Fenster als die Plätze
    assert karte.versuche()[-1][karte.versuche()[-1].index("--parallel") + 1] == "1"
    assert suche(voll=True) is None


# --- der Berater -----------------------------------------------------------------------------------------------------

BILD = [{"role": "user", "content": [{"type": "text", "text": "so sieht es aus"},
                                     {"type": "image_url", "image_url": {"url": "data:image/png;base64,AA=="}}]}]


@pytest.fixture
def halter(karte, monkeypatch):
    monkeypatch.setenv("WERKBANK_LMS", str(LMS))
    monkeypatch.setattr(lmsteuerung, "erreichbar", lambda url: True)
    monkeypatch.setattr(lmsteuerung.Sitzung, "__init__", _mit_erreichbar(lmsteuerung.Sitzung.__init__))
    with consultant._Halter(lmsteuerung.VORGABE_URL, MODELL_GROSS) as h:
        yield h


def _mit_erreichbar(echt):
    return lambda self, **werte: echt(self, **dict(werte, erreichbar_fn=lambda u: True))


def test_der_berater_schreibt_ohne_den_teil_fuer_bilder_bis_ein_bild_kommt(halter, karte):
    assert karte.geladen() == [(MODELL_GROSS, GROSS_TEXT, 1, 73728)]
    for bild, modell in ((False, GROSS_TEXT), (True, MODELL_GROSS), (True, MODELL_GROSS), (False, GROSS_TEXT)):
        halter.rein(bild)
        assert karte.geladen() == [(MODELL_GROSS, modell, 1, 73728)]
        halter.raus()
    assert len(karte.versuche()) == 3
    halter.rein(True)
    halter.raus()
    halter.frei()  # ein Lauf auf Freigabe
    halter.wieder()
    assert karte.geladen() == [(MODELL_GROSS, MODELL_GROSS, 1, 73728)]  # das Gespräch trägt das Bild noch


def test_nach_einer_pause_laedt_er_nach_was_lm_studio_entladen_hat(halter, karte, monkeypatch):
    karte.datei.write_text(json.dumps(dict(karte.stand(), geladen=[])), encoding="utf-8")
    halter.rein()
    halter.raus()
    assert karte.geladen() == []  # eben erst benutzt: Er fragt LM Studio nicht vor jeder Anfrage
    monkeypatch.setattr(zugleich, "NEU_PRUEFEN_S", -1)
    halter.rein()
    halter.raus()
    assert karte.geladen() == [(MODELL_GROSS, GROSS_TEXT, 1, 73728)]


def test_waehrend_eine_antwort_laeuft_wechselt_das_modell_nicht(halter, karte):
    halter.rein(False)
    faden = threading.Thread(target=halter.rein, args=(True,), daemon=True)
    faden.start()
    faden.join(0.2)
    assert faden.is_alive() and karte.geladen()[0][1] == GROSS_TEXT
    halter.raus()
    faden.join(5)
    assert not faden.is_alive() and karte.geladen()[0][1] == MODELL_GROSS


def test_geht_das_laden_nicht_geht_die_anfrage_trotzdem_weiter(halter, karte, capsys):
    karte.datei.write_text(json.dumps(dict(karte.stand(), voll=True)), encoding="utf-8")
    halter.rein(True)
    halter.raus()
    assert "[consultant] Modell nicht geladen: lms load" in capsys.readouterr().err


@pytest.mark.parametrize("inhalt,mit", [(BILD[0]["content"], True), ("nur Text", False),
                                        ([{"type": "text", "text": "image"}], False)])
def test_ob_ein_gespraech_ein_bild_traegt(inhalt, mit):
    assert consultant.hat_bild([{"role": "user", "content": inhalt}]) is mit


def test_jede_anfrage_geht_durch_den_halter(tmp_path):
    gerufen = []

    class Halter:
        def rein(self, bild):
            gerufen.append(("rein", bild))

        def raus(self):
            gerufen.append(("raus",))
    with Attrappe() as lm:
        server = consultant.starte(lm.url, None, 0, modell="m")
        server.RequestHandlerClass.halter = Halter()
        try:
            for koerper in ({"messages": [{"role": "user", "content": "Hallo"}]}, {"messages": BILD}):
                anfrage = urllib.request.Request(f"http://127.0.0.1:{server.server_address[1]}/v1/chat/completions",
                                                 data=json.dumps(koerper).encode(), method="POST")
                urllib.request.urlopen(anfrage, timeout=10).read()
            urllib.request.urlopen(f"http://127.0.0.1:{server.server_address[1]}/v1/models", timeout=10).read()
        finally:
            server.shutdown()
            server.server_close()
    assert gerufen == [("rein", False), ("raus",), ("rein", True), ("raus",)]


def test_eine_notiz_zu_einem_bild_verlangt_den_teil_fuer_bilder(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "a.txt").write_text("Text", encoding="utf-8")
    (raw / "b.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"0" * 32)
    gesehen = []

    class S:
        def modell(self, name):
            gesehen.append(self.bild)
            raise lmsteuerung.LmStudioFehler("genug gesehen")
    for datei in ("a.txt", "b.png"):
        with pytest.raises(lmsteuerung.LmStudioFehler):
            notiz.erzeuge(raw / datei, raw, tmp_path / "notizen", "http://lm", S)
    assert gesehen == [False, True]


# --- einstellen und stand: welches Modell läuft ----------------------------------------------------------------------

FREMD = {"identifier": "haus/neues-modell", "modelKey": "haus/neues-modell", "displayName": "Neues Modell",
         "contextLength": 98304, "parallel": 2, "type": "llm"}


@pytest.fixture
def rechner(karte, monkeypatch, tmp_path):
    """Die Karte als LM Studio dieses Rechners, die Einstellungen in einer eigenen Datei, Cline ohne Einstellungen."""
    monkeypatch.setenv("WERKBANK_LMS", str(LMS))
    monkeypatch.setenv("WERKBANK_CLINE", str(tmp_path / "kein-cline.json"))
    monkeypatch.setattr(lmsteuerung, "erreichbar", lambda url: True)
    monkeypatch.setattr(lmsteuerung.Sitzung, "__init__", _mit_erreichbar(lmsteuerung.Sitzung.__init__))
    return karte


def test_einstellen_zeigt_was_geladen_ist(rechner, capsys):
    rechner.setze(geladen=[FREMD, {"identifier": "nomic", "modelKey": "nomic", "type": "embedding"}])
    assert werkbank.main(["einstellen"]) == 0
    aus = capsys.readouterr().out
    assert "In LM Studio geladen: Neues Modell (haus/neues-modell): 98.304 Token Fenster, bis zu 2 Anfragen" in aus
    assert "nomic" not in aus
    rechner.setze()
    werkbank.main(["einstellen"])
    assert "In LM Studio geladen: gerade kein Modell" in capsys.readouterr().out


def test_einstellen_laufendes_nimmt_das_geladene_modell_mit_seinem_fenster(rechner, tmp_path, capsys):
    werkbank.main(["einstellen", "turbo=haus/alt", "turbo_fenster=32768"])
    rechner.setze(geladen=[FREMD])
    assert werkbank.main(["einstellen", "--laufendes"]) == 0
    assert einstellungen.wirksam(einstellungen.lesen()) == dict(
        einstellungen.VORGABE, modell="haus/neues-modell", fenster=98304, turbo="haus/neues-modell",
        turbo_fenster=98304)
    assert "modell         haus/neues-modell  (gesetzt)" in capsys.readouterr().out


@pytest.mark.parametrize("geladen,grund", [([], "kein Modell geladen. Lade dort das, mit dem"),
                                           ([FREMD, dict(FREMD, identifier="b", modelKey="b")], "mehrere Modelle")])
def test_ohne_ein_einziges_geladenes_modell_sagt_es_was_zu_tun_ist(rechner, capsys, geladen, grund):
    rechner.setze(geladen=geladen)
    assert werkbank.main(["einstellen", "--laufendes"]) == 4
    fehler = capsys.readouterr().err
    assert grund in fehler and "Nichts geaendert" in fehler and einstellungen.lesen() == {}


def test_ein_anderes_modell_ohne_fenster_bekommt_das_groesste_das_passt(rechner, capsys):
    """Der Mensch nennt nur den Namen."""
    rechner.setze(hoechstens={GROSS_TEXT: 3}, fenster_bis=57344)
    assert werkbank.main(["einstellen", f"modell={MODELL_GROSS}"]) == 0
    assert einstellungen.lesen() == {"modell": MODELL_GROSS, "fenster": 57344}
    aus = capsys.readouterr().out
    assert "Suche das groesste Fenster" in aus and "Gefunden: 57.344 Token." in aus and rechner.geladen() == []
    rechner.setze(voll=True)
    assert werkbank.main(["einstellen", "turbo_fenster=suchen"]) == 3
    assert "ganz auf die Karte passt" in capsys.readouterr().err
    assert einstellungen.lesen() == {"modell": MODELL_GROSS, "fenster": 57344}


def test_mit_fenster_sucht_es_nicht(rechner):
    assert werkbank.main(["einstellen", "modell=haus/x", "fenster=32768"]) == 0
    assert rechner.versuche() == []


def test_stand_nennt_das_geladene_modell(rechner, git_repo, monkeypatch, capsys):
    rechner.setze(geladen=[FREMD])
    (git_repo / "plans").mkdir(exist_ok=True)
    (git_repo / "plans" / "team-kaskade-1-x.md").write_text("# Plan\n\n## Stufe 1: x\n", encoding="utf-8")
    (git_repo / ".ralph-plan").write_text("plans/team-kaskade-1-x.md\n", encoding="utf-8")
    monkeypatch.chdir(git_repo)
    stand.stand(git_repo)
    assert "In LM Studio geladen: Neues Modell (haus/neues-modell)" in capsys.readouterr().out
