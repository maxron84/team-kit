"""Welle S51 (Kit-BL-513 bis Kit-BL-515, dazu BL-516 und BL-517 in den Tests des Kits): was der Lauf von Kaskade 12
in `Feld K` zeigte. Der Owner am 2026-12-18: „Ich habe den Verdacht, dass der Consultant das Modell nicht nach Timeout
aus dem VRAM entlädt, wenn das der Fall ist, dann brauchen wir einen Timeout, in dem der Consultant sich selbst
STRG+C'ed und damit alles entlädt. 30 Minuten?“

Das Kit lud das Modell mit 15 Minuten Frist; nach 15 Minuten ohne Anfrage entlud LM Studio es. Die nächste Anfrage des
Beraters lud es aber nicht über das Kit nach, sondern LM Studio selbst (JIT), mit seiner eigenen Frist von 60 Minuten.
Von 13:45 bis 14:22 lag es darum 37 Minuten ohne Anfrage auf der Karte. Davor hielt plan zweimal am
Wortlaut-Abgleich an: Die Schnittstelle sagte, eine Meldung in Anführungszeichen erscheine nicht mehr, und der Abgleich
verlangte genau diese Meldung im Code.
(1) Kit-BL-513: Jede Anfrage an LM Studio trägt die Frist des Kits (ttl); lädt LM Studio nach, gilt sie.
(2) Kit-BL-514: Nach 30 Minuten ohne Anfrage und ohne Lauf endet der Berater von selbst, wie mit Strg+C.
(3) Kit-BL-515: Ein Zitat in einem Satz, der sagt, dass der Text wegfällt, verlangt der Wortlaut-Abgleich nicht.
"""
import threading
import time
from pathlib import Path

import pytest

import consultant
import lmsteuerung
import selbstpruefung
from modellwahl import MODELL_GROSS
from test_bl13_consultant_entfernt import _strg_c, entfernt  # noqa: F401 (entfernt ist eine Fixture)
from test_bl430_s19_berater import MIT_TEXT, _frage, _LmStudio, _ziel
from test_bl507_bl512_s50_was_die_handabnahme_von_k11_zeigte import _Sitzung, sitzung  # noqa: F401

WURZEL = Path(__file__).resolve().parents[3]


def _vermittler(ziel, **weiter):
    return consultant.starte(f"http://127.0.0.1:{ziel.server_address[1]}", None, port=0, **weiter)


def _zu(*server):
    for s in server:
        s.shutdown()
        s.server_close()


# --- Kit-BL-513: die Frist des Kits geht mit ----------------------------------------------------------------------

def test_zu_lm_studio_geht_die_frist_des_kits_mit(monkeypatch):
    monkeypatch.setattr(lmsteuerung, "HOSTER", "lmstudio")
    ziel, klasse = _ziel(MIT_TEXT, MIT_TEXT)
    vermittler = _vermittler(ziel, modell=MODELL_GROSS)
    try:
        assert _frage(vermittler.server_address[1], "eins") == 200
        assert _frage(vermittler.server_address[1], "zwei", ttl=60) == 200
    finally:
        _zu(vermittler, ziel)
    assert lmsteuerung.LEERLAUF_S == 900
    assert klasse.gesehen[0]["ttl"] == 900 and klasse.gesehen[0]["model"] == MODELL_GROSS
    assert klasse.gesehen[1]["ttl"] == 60, "eine eigene Frist bleibt"


@pytest.mark.parametrize("hoster, weiter", [
    ("vllm", {"modell": MODELL_GROSS}),
    ("lmstudio", {"schluessel": "sk-probe", "modell": "qwen/probe"}),
    ("lmstudio", {}),
])
def test_ohne_lm_studio_des_kits_keine_frist(monkeypatch, hoster, weiter):
    monkeypatch.setattr(lmsteuerung, "HOSTER", hoster)
    ziel, klasse = _ziel(MIT_TEXT)
    vermittler = _vermittler(ziel, **weiter)
    try:
        assert _frage(vermittler.server_address[1], "eins") == 200
    finally:
        _zu(vermittler, ziel)
    assert "ttl" not in klasse.gesehen[0]


# --- Kit-BL-514: nach 30 Minuten ohne Anfrage endet der Berater -----------------------------------------------------

def _spaeter(fahrer, auftrag, s=0.3):
    def setzen():
        time.sleep(s)
        with fahrer.bedingung:
            fahrer.auftrag = auftrag
            fahrer.bedingung.notify_all()
    threading.Thread(target=setzen, daemon=True).start()


def test_die_frist_ist_dreissig_minuten(tmp_path):
    assert consultant.LEERLAUF_ENDE_S == 30 * 60
    assert consultant.Fahrer(tmp_path).leerlauf_s == consultant.LEERLAUF_ENDE_S


def test_nach_der_frist_ohne_anfrage_und_lauf_endet_er(tmp_path):
    fahrer = consultant.Fahrer(tmp_path)
    fahrer.zuletzt = time.time() - consultant.LEERLAUF_ENDE_S - 1
    with pytest.raises(consultant.Leerlauf, match="30 Minuten ohne Anfrage"):
        fahrer.naechster()


@pytest.mark.parametrize("halt", ["offen", "laeuft", "ohne_frist", "frisch"])
def test_eine_anfrage_ein_lauf_oder_die_frist_halten_ihn(tmp_path, halt):
    fahrer = consultant.Fahrer(tmp_path)
    fahrer.zuletzt = time.time() - consultant.LEERLAUF_ENDE_S - 1
    if halt == "offen":
        fahrer.offen = 1
    elif halt == "laeuft":
        fahrer.laeuft = True
    elif halt == "ohne_frist":
        fahrer.leerlauf_s = None
    else:
        fahrer.zuletzt = time.time() - consultant.LEERLAUF_ENDE_S + 60
    _spaeter(fahrer, {"zeile": "x"})
    assert fahrer.naechster() == {"zeile": "x"}


def test_eine_anfrage_setzt_die_uhr_neu(tmp_path):
    fahrer = consultant.Fahrer(tmp_path)
    fahrer.zuletzt = 0.0
    with fahrer.anfrage():
        assert fahrer.offen == 1 and time.time() - fahrer.zuletzt < 5
        fahrer.zuletzt = 0.0
    assert fahrer.offen == 0 and time.time() - fahrer.zuletzt < 5, "das Ende der Anfrage zählt"


def test_das_ende_eines_laufs_setzt_die_uhr_neu(tmp_path, monkeypatch):
    fahrer = consultant.Fahrer(tmp_path)
    fahrer.zuletzt, fahrer.laeuft = 0.0, True
    monkeypatch.setattr(fahrer, "fahren", lambda halter, auftrag: 0)
    assert fahrer.ein_lauf(None, {"zeile": "x"}) == 0
    assert not fahrer.laeuft and time.time() - fahrer.zuletzt < 5


def test_der_vermittler_zaehlt_jede_anfrage(tmp_path):
    fahrer = consultant.Fahrer(tmp_path)
    fahrer.zuletzt = 0.0
    waehrend = []

    def do_post(self):
        waehrend.append(fahrer.offen)
        _LmStudio.do_POST(self)

    ziel, klasse = _ziel(MIT_TEXT)
    klasse.do_POST = do_post
    vermittler = _vermittler(ziel)
    vermittler.RequestHandlerClass.fahrer = fahrer
    assert vermittler.RequestHandlerClass.do_POST is consultant._Vermittler._weiter, "K31: _weiter bleibt der Einstieg"
    try:
        assert _frage(vermittler.server_address[1], "eins") == 200
    finally:
        _zu(vermittler, ziel)
    assert waehrend == [1] and fahrer.offen == 0 and time.time() - fahrer.zuletzt < 5


class _Aufraeumen(_Sitzung):
    abgebrochen = []

    def abbruch(self):
        _Aufraeumen.abgebrochen.append(True)


@pytest.fixture
def lokal(tmp_path, sitzung, monkeypatch, kaefig_attrappe):  # noqa: F811 (sitzung ist eine Fixture)
    monkeypatch.setattr(consultant, "PORT", 0)
    monkeypatch.setattr(consultant, "CLINE", tmp_path / "cline" / "globalState.json")
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Aufraeumen)
    _Aufraeumen.abgebrochen = []
    erzeugt = []

    class Fahrer(consultant.Fahrer):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            erzeugt.append(self)

    monkeypatch.setattr(consultant, "Fahrer", Fahrer)
    return erzeugt


def test_im_leerlauf_endet_er_wie_mit_strg_c_und_sagt_es(tmp_path, lokal, monkeypatch):
    monkeypatch.setenv("TMUX", "/tmp/tmux-1000/default,1,0")  # Welle S59: in tmux stimmt das Versprechen; ohne s. S59

    def leerlauf():
        raise consultant.Leerlauf("30 Minuten ohne Anfrage")

    code, text = consultant.lauf(tmp_path, warten=leerlauf)
    assert code == 0 and _Aufraeumen.abgebrochen == [True], "aufräumen wie nach Strg+C"
    assert text.startswith("consultant beendet\n")
    assert ("Nach 30 Minuten ohne Anfrage hat sich der Berater selbst beendet, wie mit Strg+C (Kit-BL-514): Die "
            "Werkbank hat sein Modell entladen und den Server von LM Studio gestoppt, wenn sie ihn gestartet hatte. "
            "Deine nächste Nachricht in Cline startet ihn wieder; hält Cline sie an, starte ihn hier mit demselben "
            "Befehl.") in text
    assert lokal[0].leerlauf_s == consultant.LEERLAUF_ENDE_S


def test_nach_strg_c_bleibt_die_meldung_wie_sie_war(tmp_path, lokal):
    code, text = consultant.lauf(tmp_path, warten=_strg_c)
    assert (code, text) == (0, "consultant beendet") and _Aufraeumen.abgebrochen == [True]


def test_mit_einem_anderen_hoster_kein_ende_im_leerlauf(tmp_path, lokal, monkeypatch):
    monkeypatch.setattr(lmsteuerung, "HOSTER", "vllm")
    consultant.lauf(tmp_path, warten=_strg_c)
    assert lokal[0].leerlauf_s is None


def test_ueber_openrouter_kein_ende_im_leerlauf(tmp_path, entfernt, monkeypatch):  # noqa: F811
    erzeugt = []

    class Fahrer(consultant.Fahrer):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            erzeugt.append(self)

    monkeypatch.setattr(consultant, "Fahrer", Fahrer)
    consultant.lauf_entfernt(tmp_path, warten=_strg_c)
    assert erzeugt and erzeugt[0].leerlauf_s is None


def test_der_hinweis_nach_dem_start_nennt_es():
    assert ("beendet der Mensch dich oder endest du nach 30 Minuten ohne Anfrage von selbst (Kit-BL-514), entlädt es "
            "das Modell und stoppt den Server wieder.") in consultant.LM_STUDIO_AUS


# --- Kit-BL-515: was wegfällt, verlangt der Wortlaut-Abgleich nicht -------------------------------------------------

AUF, ZU = "„", "“"


def test_ein_zitat_in_einem_satz_ueber_den_wegfall_zaehlt_nicht():
    rumpf = (f"## Lage\n\nDer Lauf meldete {AUF}alt: kein Wert{ZU}.\n\n## Schnittstelle\n\n"
             f"- Der Startblock fragt nicht mehr vorher; die Meldung {AUF}alt: kein Wert{ZU} erscheint nicht mehr.\n"
             f"- Er gibt {AUF}Fertig.{ZU} aus.\n"
             f"- Die Zeile {AUF}Stand: http://x.y/z.{ZU} fällt weg. Danach {AUF}Antwort:{ZU} sechsmal.\n"
             f"- Entfällt: {AUF}alte Zeile{ZU}\n\n"
             f"Er gibt keine Zeile {AUF}alt da{ZU} mehr aus. Er gibt {AUF}nicht mehr da{ZU} aus.\n\n"
             f"Die Meldung {AUF}umbrochen alt{ZU}\nerscheint nicht mehr; der Text {AUF}umbrochen neu{ZU} bleibt.\n"
             f"Statt {AUF}Fehler A{ZU} kommt nichts. Er gibt {AUF}ohne Wegfall{ZU} ohne Pause aus.\n")
    assert selbstpruefung.wortlaut(rumpf) == [
        ("zitat", "Fertig."), ("zitat", "Antwort:"), ("zitat", "nicht mehr da"), ("zitat", "umbrochen neu"),
        ("zitat", "ohne Wegfall")]


def test_der_auftrag_von_kaskade_12_haelt_den_plan_nicht_mehr_an():
    rumpf = ("## Schnittstelle\n\n"
             "- Der Startblock prüft und lädt nicht mehr vor der Frage; er stellt die Frage wie bisher. Die Funktion "
             f"pruefen bleibt so, wie sie ist, wird vom Startblock aber nicht mehr aufgerufen; die Meldung {AUF}prog: "
             f"kein Wert{ZU} erscheint nicht mehr.\n"
             f"- Sonst gibt er {AUF}prog: fertig{ZU} aus.\n")
    code = 'def lauf():\n    print("prog: fertig")\n'
    assert selbstpruefung.fehlende(selbstpruefung.wortlaut(rumpf), [code]) == []


# --- Briefing ---------------------------------------------------------------------------------------------------------

def test_das_briefing_sagt_es():
    pfad = WURZEL / "bootstrap" / "consultant.md"
    if not pfad.is_file():
        pytest.skip("Briefing liegt hier nicht (Installation des Projekts)")
    text = " ".join(pfad.read_text(encoding="utf-8").split())
    assert ("Was das Programm danach wörtlich ausgibt, steht dort in Anführungszeichen, etwa „Die Liste ist leer.“, "
            "nur der Text selbst, ohne Punkte davor oder danach (Kit-BL-647): `plan` sucht jeden solchen Text Zeichen "
            "für Zeichen im Code des Plans. Fällt ein Text weg, sagst du es im selben Satz (etwa: die Meldung „Die "
            "Liste ist leer.“ erscheint nicht mehr); den sucht `plan` nicht (Kit-BL-515).") in text
    assert ("oder endest du nach 30 Minuten ohne Anfrage von selbst (Kit-BL-514), entlädt das Kit dein Modell") in text
    assert ("Auch das Kit nicht: Eine Meldung legt `{{RUF}}kit-melden{{ENDUNG}}` dort ab. Mit dem Commit, den es dabei "
            "macht, ist sie beim Kit angekommen. Das Kit-Repo pushst du nie, und du schlägst es dem Menschen auch "
            "nicht vor: Ein Push veröffentlicht die Meldung nur, und das tut der Maintainer, wenn er sie gelesen hat "
            "(Kit-BL-517).") in text
