"""Welle S52 (Kit-BL-518 bis Kit-BL-520): was die Handabnahme von Kaskade 12 in `Feld K` zeigte und was danach kam.
Der Owner am 2026-12-18: „Leider hat er K12 ziemlich verkackt, ich habe es ihm berichtet und er läuft gerade.“

Nach 30 Minuten ohne Anfrage endete der Berater um 19:42 von selbst und stoppte den Server von LM Studio (Kit-BL-514).
Am Abend probierte der Owner das Programm aus: Zweimal kam kein Aufruf an LM Studio durch. Seine Nachricht startete den
Berater um 22:22; die erste Anfrage trug den Hinweis, dass LM Studio bis eben nicht lief (Kit-BL-507), die nächste
schon nicht mehr. Der Berater sah selbst nach, fand LM Studio an, riet, das Laden dauere zu lange, und schnitt darauf
Kaskade 13. Um 17:46 hatte er dem Owner Strg+C und die Zeile zum Abtippen gegeben, weil das Briefing nach einem Update
die Befehle für den Neustart verlangte. Um 23:36 verdichtete Cline den Verlauf; das A des Owners rückte von Stelle 69
auf 19, und das Kit fuhr den Plan von Kaskade 13, der eben angehalten hatte, ohne seine neue Antwort noch einmal.
(1) Kit-BL-518: Wie LM Studio vor dem Start war, sagt jede Anfrage bis zum nächsten Lauf, mit der Zeit des Starts.
(2) Kit-BL-519: Nach einem Update fährt der Berater den Lauf neu wie jeden, mit der Frage aus Selbst fahren.
(3) Kit-BL-520: Eine Verdichtung durch Cline macht aus einer alten Eingabe keine neue.
"""
import json
import re
import sys
from pathlib import Path

import pytest

import aushaertung
import consultant
import stand
import lmzeiten
from modellwahl import MODELL_GROSS
from test_bl430_s19_berater import HALT, _projekt
from test_bl501_bl505_s48_was_der_bau_von_k10_zeigte import PLAN7, _anfrage, _cline, _Halter, _mensch, _werkzeug
from test_bl501_bl505_s48_was_der_bau_von_k10_zeigte import lm_studio  # noqa: F401 (eine Fixture)
from test_bl507_bl512_s50_was_die_handabnahme_von_k11_zeigte import _Sitzung, sitzung  # noqa: F401


@pytest.fixture(autouse=True)
def _programm_mit_modell(monkeypatch):
    """Welle S61 (Kit-BL-545): Die Zeiten ohne LM Studio gibt das Kit nur für ein Programm, das ein Modell anspricht;
    das Feld dieser Tests war so eins."""
    monkeypatch.setattr(lmzeiten, "programm_nutzt_modell", lambda wurzel: True)

WURZEL = Path(__file__).resolve().parents[3]
LINUX = pytest.mark.skipif(sys.platform == "win32", reason="fahren gibt es nur unter Linux (Kit-BL-387)")
BERICHT = "B:\n$ bash prog.sh probe\nprog: kein Aufruf an LM Studio kam durch"


def _lage(zeile, kaskade=12):
    return {"kaskade": kaskade, "plan": PLAN7, "schritt": "Schritt 2: …", "zeile": zeile, "text": ""}


# --- Kit-BL-518: wie LM Studio vor dem Start war, bis zum nächsten Lauf -----------------------------------------------

def test_die_erinnerung_sagt_wie_lm_studio_vor_dem_start_war():
    aus = consultant.lm_studio_noch({"server_aus": True, "ohne_modell": True}, "18.12. um 22:22")
    assert aus == ("[Hinweis des Kits, bis zum nächsten Lauf] Bis zu deinem Start am 18.12. um 22:22 lief LM Studio "
                   "nicht (Kit-BL-507, Kit-BL-518): Was der Mensch davor ausprobierte, fand keinen Server. Kein "
                   "Aufruf an LM Studio kam an, auch kein Befehl, ein Modell zu laden. Das siehst du nicht nach: Seit "
                   "deinem Start läuft LM Studio. Was er von seinem Lauf berichtet, ist die Tatsache.")
    ohne = consultant.lm_studio_noch({"server_aus": False, "ohne_modell": True}, "18.12. um 22:22")
    assert ohne.startswith("[Hinweis des Kits, bis zum nächsten Lauf] Bis zu deinem Start am 18.12. um 22:22 war in "
                           "LM Studio kein Modell geladen (Kit-BL-507, Kit-BL-518)"), ohne
    assert "fand den Server, aber kein Modell" in ohne
    assert consultant.lm_studio_noch({"server_aus": False, "ohne_modell": False}, "x") is None
    assert consultant.lm_studio_noch(None, "x") is None


@LINUX
def test_der_volle_hinweis_geht_einmal_die_erinnerung_bis_zum_naechsten_lauf(git_repo, monkeypatch):
    fahrer = consultant.Fahrer(git_repo)
    monkeypatch.setattr(fahrer, "lage", lambda: _lage("true" + aushaertung.ENDE["bash"]))
    fahrer.vorher_merken(consultant.OHNE_MODELL, "noch")
    assert fahrer.vorher_abholen() is None, "erst, wenn der volle Hinweis zugestellt ist"
    assert fahrer.hinweise_abholen() == [consultant.OHNE_MODELL]
    assert fahrer.vorher_abholen() == "noch" and fahrer.vorher_abholen() == "noch", "und dann jedes Mal"
    fahrer.eingabe_merken(_mensch("A"))
    assert fahrer.annehmen()[0] is True
    assert fahrer.vorher is None and fahrer.vorher_abholen() is None, "der nächste Lauf nimmt sie weg"


@LINUX
def test_jede_anfrage_bis_zum_naechsten_lauf_traegt_die_erinnerung(git_repo, lm_studio,  # noqa: F811
                                                                    monkeypatch):
    monkeypatch.setenv("WERKBANK_BERATER_DENKSTUFE", "aus")
    fahrer = consultant.Fahrer(git_repo)
    monkeypatch.setattr(fahrer, "lage", lambda: _lage("true" + aushaertung.ENDE["bash"]))
    noch = consultant.lm_studio_noch({"server_aus": True}, "18.12. um 22:22")
    fahrer.vorher_merken(consultant.LM_STUDIO_AUS, noch)
    server = consultant.starte(lm_studio, None, port=0, wurzel=git_repo)
    try:
        server.RequestHandlerClass.fahrer = fahrer
        port = server.server_address[1]
        bericht = [{"role": "system", "content": "s"}, {"role": "user", "content": _cline(BERICHT)}]
        erste = _anfrage(port, bericht)
        assert consultant.LM_STUDIO_AUS in erste and noch not in erste, "die erste trägt den Hinweis ganz"
        # Im Feld las der Berater danach stand, sah selbst nach und fragte den Owner, wie er es probiert hatte
        weiter = bericht + _werkzeug("s1", "Kaskade 12: …") + _werkzeug("c1", '{"models": []}')
        zweite = _anfrage(port, weiter)
        assert noch in zweite and consultant.LM_STUDIO_AUS not in zweite, zweite
        frage = weiter + [{"role": "assistant", "content": "Wie hast du es probiert? A, B oder C?"},
                          {"role": "user", "content": _cline("B")}]
        assert noch in _anfrage(port, frage), "auch nach seiner nächsten Antwort, anders als die von Kit-BL-501"
        ja = frage + [{"role": "assistant", "content": stand.FRAGE}, {"role": "user", "content": _cline("A")}]
        assert noch in _anfrage(port, ja)
        ok, text = fahrer.annehmen()
        assert ok, text
        assert fahrer.ein_lauf(_Halter(), fahrer.naechster()) == 0
        nach = ja + _werkzeug("f1", text)
        assert noch not in _anfrage(port, nach), "der nächste Lauf nimmt sie weg"
        assert noch not in _anfrage(port, nach + _werkzeug("g1", "git status"))
    finally:
        fahrer.beenden()
        server.shutdown()
        server.server_close()


@pytest.mark.parametrize("lage, voll, satz", [
    ({"server_gestartet": True, "vorher": set(), "benutzt": []}, consultant.LM_STUDIO_AUS, "lief LM Studio nicht"),
    ({"server_gestartet": False, "vorher": set(), "benutzt": []}, consultant.OHNE_MODELL,
     "war in LM Studio kein Modell geladen"),
    ({"server_gestartet": False, "vorher": {MODELL_GROSS}, "benutzt": []}, None, None),
])
def test_der_start_merkt_es_mit_seiner_zeit(tmp_path, sitzung, monkeypatch,  # noqa: F811 (eine Fixture)
                                           kaefig_attrappe, lage, voll, satz):
    monkeypatch.setattr(consultant, "PORT", 0)
    monkeypatch.setattr(consultant, "CLINE", tmp_path / "cline" / "globalState.json")
    sitzung.lage = lage
    gesehen = {}
    echt = consultant._fahrer_anbinden

    def anbinden(server, fahrer, wurzel):
        gesehen["fahrer"] = fahrer
        return echt(server, fahrer, wurzel)

    def strg_c():
        raise KeyboardInterrupt

    monkeypatch.setattr(consultant, "_fahrer_anbinden", anbinden)
    assert consultant.lauf(tmp_path, warten=strg_c)[0] == 0
    fahrer = gesehen["fahrer"]
    assert fahrer.hinweise_abholen() == [consultant.NEU_GESTARTET] + ([voll] if voll else [])
    if voll is None:
        assert fahrer.vorher is None and fahrer.vorher_abholen() is None
        return
    noch = fahrer.vorher_abholen()
    assert re.match(r"\[Hinweis des Kits, bis zum nächsten Lauf\] Bis zu deinem Start am \d\d\.\d\d\. um \d\d:\d\d "
                    + satz, noch), noch


# --- Kit-BL-519: nach einem Update fährt der Berater den Lauf neu wie jeden -------------------------------------------

def test_das_briefing_sagt_nach_einem_update_selbst_fahren():
    pfad = WURZEL / "bootstrap" / "consultant.md"
    if not pfad.is_file():
        pytest.skip("Briefing liegt hier nicht (Installation des Projekts)")
    text = " ".join(pfad.read_text(encoding="utf-8").split())
    assert ("Sagt `stand`, dass nach dem Halt ein Update des Kits kam, lief der Halt mit dem alten Kit: Den Lauf "
            "fährst du neu wie jeden, mit der Frage aus „Selbst fahren“ (Kit-BL-519); beenden muss der Mensch dich "
            "dafür nicht. Die Ursache suchst du erst, wenn es wieder hält.") in text
    assert "Befehle für den Neustart" not in text


def test_stand_sagt_es_nach_einem_update(tmp_path, monkeypatch, capsys):
    wurzel = _projekt(tmp_path, "2026-12-12T13:10:46+01:00")
    notizen = Path(wurzel) / "notizen"
    notizen.mkdir()
    (notizen / "protokoll.jsonl").write_text(json.dumps(HALT) + "\n", encoding="utf-8")
    plan = Path(wurzel) / "plans" / "team-kaskade-1-probe.md"
    plan.parent.mkdir()
    plan.write_text("# Kaskade 1 — Probe\n\n## Stufe 1 — a\n", encoding="utf-8")
    (Path(wurzel) / ".ralph-plan").write_text("plans/team-kaskade-1-probe.md\n", encoding="utf-8")
    monkeypatch.chdir(wurzel)
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(notizen))
    assert stand.stand(wurzel) == 0
    aus = capsys.readouterr().out
    assert ("Der Halt lief mit dem alten Kit. Den Lauf fährst du neu wie jeden, mit der Frage aus Selbst fahren; "
            "beenden muss der Mensch dich dafür nicht (Kit-BL-519).") in aus, aus


# --- Kit-BL-520: eine Verdichtung macht aus einer alten Eingabe keine neue --------------------------------------------

def _verlauf(davor, *nach):
    """Ein Verlauf wie von Cline: davor Nachrichten (die erste das System), dann die Frage von stand, das A des
    Menschen und danach, was der Berater aufrief. Das A steht an Stelle davor + 1."""
    alt = [{"role": "system", "content": "s"}]
    for i in range(1, davor):
        alt.append({"role": "user" if i % 2 else "assistant", "content": _cline(f"alt {i}") if i % 2 else f"alt {i}"})
    alt += [{"role": "assistant", "content": stand.FRAGE}, {"role": "user", "content": _cline("A")}]
    for nr in nach:
        alt += _werkzeug(nr, "…")
    return alt


VERDICHTUNG = [{"role": "system", "content": "s"},
               {"role": "user", "content": consultant.VERDICHTUNG + " …\n" + _cline("A") + "\n…"}]


def test_die_bitte_um_verdichtung_und_die_verdichtung_aendern_die_eingabe_nicht(tmp_path):
    fahrer = consultant.Fahrer(tmp_path)
    fahrer.eingabe_merken(_verlauf(68, "f1"))
    assert fahrer.eingabe == (69, "A")
    fahrer.eingabe_merken(VERDICHTUNG)
    assert fahrer.eingabe == (69, "A"), "die Bitte um die Verdichtung ist keine Eingabe"
    kurz = _verlauf(18, "f1", "v1")
    fahrer.eingabe_merken(kurz)
    assert fahrer.eingabe == (69, "A"), "dasselbe A, jetzt an Stelle 19"
    neu = kurz + [{"role": "assistant", "content": "Ursache und Vorschlag …"}, {"role": "user", "content": _cline("A")}]
    fahrer.eingabe_merken(neu)
    assert fahrer.eingabe == (len(neu) - 1, "A"), "ein neues A kommt als letzte Nachricht"
    anders = neu + _werkzeug("g1", "…") + [{"role": "user", "content": _cline("Was ist los?")}]
    fahrer.eingabe_merken(anders)
    assert fahrer.eingabe == (len(anders) - 1, "Was ist los?")


@LINUX
def test_nach_einer_verdichtung_faehrt_derselbe_befehl_erst_nach_einer_neuen_antwort(git_repo, monkeypatch):
    zeile = "exit 46" + aushaertung.ENDE["bash"]
    fahrer = consultant.Fahrer(git_repo)
    monkeypatch.setattr(fahrer, "lage", lambda: _lage(zeile, kaskade=13))
    fahrer.eingabe_merken(_verlauf(68))
    for _ in range(consultant.WIEDER_NACH_HALT + 1):  # Welle S72 (Kit-BL-571): mit A bis zum dritten Halt
        assert fahrer.annehmen()[0] is True
        assert fahrer.ein_lauf(_Halter(), fahrer.naechster()) == 46
    assert fahrer.letzter["halt"] is True and fahrer.letzter["eingabe"] == (69, "A")
    assert fahrer.hinweise_abholen(), "der Hinweis auf den Halt ging"
    fahrer.eingabe_merken(_verlauf(68, "f1", "s1"))
    fahrer.eingabe_merken(VERDICHTUNG)
    kurz = _verlauf(18, "f1", "s1", "v1", "e1")  # Im Feld: verworfen, den Auftrag geändert und committet
    fahrer.eingabe_merken(kurz)
    assert fahrer.erinnerung_abholen().startswith("[Hinweis des Kits] Zur Erinnerung"), "die Erinnerung bleibt"
    ok, text = fahrer.annehmen()
    assert not ok and text.startswith("Derselbe Befehl hielt eben an (Exit 46), zum 3. Mal") and "BL-479" in text
    fahrer.eingabe_merken(kurz + [{"role": "assistant", "content": "Ursache und Vorschlag …"},
                                  {"role": "user", "content": _cline("A")}])
    assert fahrer.annehmen()[0] is True, "nach seiner neuen Antwort fährt derselbe Befehl wieder"
