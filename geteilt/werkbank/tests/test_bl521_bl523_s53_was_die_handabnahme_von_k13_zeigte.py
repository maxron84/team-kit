"""Welle S53 (Kit-BL-521 bis Kit-BL-523): was die Handabnahme von Kaskade 13 in `Feld K` zeigte und was danach kam.
Der Owner am 2026-12-19 zu einer Frage des Beraters: „„Bitte antworte jeweils...“ ergibt hier keinen Sinn.“

Nach dem Abschluss legte der Berater die offenen Punkte als Tabelle mit den Spalten A, B, C vor (einer hatte kein C) und
fuhr in derselben Nachricht die Handabnahme. Für sie beendete der Owner den Berater um 12:41, damit kein Modell geladen
sei; das Kit stoppte dabei auch den Server von LM Studio, und sein Programm fand zweimal keinen. Jede Anfrage nach dem
Neustart um 12:43 trug den Hinweis von Kit-BL-518, und doch schrieb der Berater, es gehe nicht, „selbst wenn der Server
läuft“, und fragte drei Dinge auf einmal, das dritte ohne Nummer: „Bitte antworte auf 1, 2 und 3 (jeweils A, B
oder C).“ Der Owner antwortete „B“. Um 14:07, nach dem Ende im Leerlauf um 13:19, bezog der Berater den Hinweis des
neuen Starts auf die Handabnahme von 12:43.
(1) Kit-BL-521: Eine Nachricht trägt eine Frage, mit den Buchstaben, die es gibt.
(2) Kit-BL-522: Ein Versuch, während LM Studio aus war, zeigt nur, wie das Programm ohne LM Studio läuft; der Berater
    fragt dann, statt eine Kaskade darauf zu schneiden, und die Meldung nach Strg+C sagt, dass LM Studio jetzt aus ist.
(3) Kit-BL-523: Das Kit merkt sich, von wann bis wann LM Studio aus war; der Hinweis und stand nennen die Zeiten.
"""
from datetime import datetime, timedelta
from pathlib import Path

import pytest

import consultant
import handabnahme
import lmzeiten
import stand
from test_bl487_s43_handabnahme import _antworten, _kaskade, _schritt, _stand
from test_bl507_bl512_s50_was_die_handabnahme_von_k11_zeigte import _Sitzung, sitzung  # noqa: F401


@pytest.fixture(autouse=True)
def _programm_mit_modell(monkeypatch):
    """Welle S61 (Kit-BL-545): Die Zeiten ohne LM Studio gibt das Kit nur für ein Programm, das ein Modell anspricht;
    das Feld dieser Tests war so eins."""
    monkeypatch.setattr(lmzeiten, "programm_nutzt_modell", lambda wurzel: True)

WURZEL = Path(__file__).resolve().parents[3]


def _um(stunde, minute, tag=None):
    tag = tag or datetime(2026, 12, 19)
    return tag.replace(hour=stunde, minute=minute, second=0, microsecond=0)


def _briefing():
    pfad = WURZEL / "bootstrap" / "consultant.md"
    if not pfad.is_file():
        pytest.skip("Briefing liegt hier nicht (Installation des Projekts)")
    return " ".join(pfad.read_text(encoding="utf-8").split())


# --- Kit-BL-521: eine Frage je Nachricht ------------------------------------------------------------------------------

def test_das_briefing_stellt_eine_frage_je_nachricht():
    text = _briefing()
    assert ("Nur so viele Buchstaben, wie es Wege gibt (zwei reichen), je Antwort eine Zeile mit dem Buchstaben fett. "
            "Eine Nachricht trägt höchstens eine Frage, und nach ihr hörst du auf: Er antwortet mit einem Buchstaben, "
            "und der muss eindeutig sein (Kit-BL-521). Stehen mehrere Entscheidungen an, fragst du zuerst: A — alle "
            "wie empfohlen (je Punkt ein Halbsatz), B — einzeln; auf B stellst du sie nacheinander, je Nachricht eine. "
            "Eine Antwort, die nur sagt, in welcher Reihenfolge ihr fragt, ist keine Wahl.") in text
    assert "Zahlen nebeneinander als Tabelle, die Antworten einer Frage nie;" in text
    assert "je Punkt eine Frage mit A, B, C" not in text and "mehr als zwei Optionen" not in text


@pytest.mark.parametrize("gebucht", [False, True])
def test_stand_legt_die_offenen_punkte_eine_frage_je_nachricht_vor(gebucht):
    schritt = stand.naechster_schritt("plans/team-kaskade-13-x.md", {"doc": True}, 2, 2, [], False, 13,
                                      domaene="produkt", gebucht=gebucht)
    assert ("legst du dem Menschen vor, was Antwort 5 offen lässt, eine Frage je Nachricht, nur mit den Buchstaben, "
            "die es gibt, deine Empfehlung als A; sind es mehrere Punkte, fragst du zuerst: A — alle wie empfohlen, "
            "B — einzeln (Kit-BL-521). Nach der Frage wartest du auf seine Antwort;") in schritt, schritt
    assert "je Punkt eine Frage" not in schritt


# --- Kit-BL-523: wann LM Studio aus war -------------------------------------------------------------------------------

def test_die_datei_kennt_die_zeiten(tmp_path):
    lmzeiten.aus_merken(tmp_path, "beendet", jetzt=_um(12, 41))
    lmzeiten.an_merken(tmp_path, jetzt=_um(12, 43))
    lmzeiten.aus_merken(tmp_path, "leerlauf", 30, jetzt=_um(13, 19))
    lmzeiten.an_merken(tmp_path, jetzt=_um(14, 7))
    liste = lmzeiten.bis_eben(tmp_path, _um(14, 7))
    assert lmzeiten.satz(liste, _um(14, 7)) == (
        "von 12:41 bis 12:43, weil der Mensch dich beendet hatte, und von 13:19 bis zu deinem Start um 14:07, weil du "
        "dich nach 30 Minuten ohne Anfrage beendet hattest")
    assert lmzeiten.bis_eben(tmp_path, _um(14, 8)) == [], "endet die letzte nicht mit dem Start, sagt das Kit nichts"
    assert len(lmzeiten.bis_eben(tmp_path, _um(14, 7), rueckblick=timedelta(hours=1))) == 1
    assert [f["aus"] for f in lmzeiten.zwischen(tmp_path, _um(12, 36), _um(12, 48))] == [_um(12, 41)]
    assert lmzeiten.zwischen(tmp_path, _um(12, 44), _um(13, 18)) == []
    assert lmzeiten.satz(lmzeiten.zwischen(tmp_path, _um(12, 36), _um(12, 48))).startswith("von ")


def test_was_das_kit_nicht_weiss_nennt_es_nicht(tmp_path):
    assert lmzeiten.fenster(tmp_path) == [], "ohne Datei"
    lmzeiten.an_merken(tmp_path, jetzt=_um(9, 0))
    assert lmzeiten.bis_eben(tmp_path, _um(9, 0)) == [], "ein Start ohne Ende davor: seit wann, weiß das Kit nicht"
    lmzeiten.aus_merken(tmp_path, "beendet", jetzt=_um(10, 0))
    lmzeiten.aus_merken(tmp_path, "beendet", jetzt=_um(11, 0))  # dazwischen lief LM Studio, ohne dass es das Kit sah
    with open(lmzeiten.datei(tmp_path), "a", encoding="utf-8") as f:
        f.write("kein JSON\n[1, 2]\n")
    lmzeiten.an_merken(tmp_path, jetzt=_um(11, 30))
    assert [(f["aus"], f["an"]) for f in lmzeiten.fenster(tmp_path)] == [(_um(11, 0), _um(11, 30))]
    lmzeiten.aus_merken(tmp_path, "beendet", jetzt=_um(12, 0))
    assert lmzeiten.satz(lmzeiten.fenster(tmp_path)[-1:], heute=_um(12, 0).date()) == (
        "seit 12:00, weil der Mensch dich beendet hatte")


@pytest.mark.parametrize("ende, grund", [(KeyboardInterrupt, "beendet"), (consultant.Leerlauf, "leerlauf")])
def test_start_und_ende_merken_die_zeit(tmp_path, sitzung, monkeypatch,  # noqa: F811 (sitzung ist eine Fixture)
                                        kaefig_attrappe, ende, grund):
    monkeypatch.setattr(consultant, "PORT", 0)
    monkeypatch.setattr(consultant, "CLINE", tmp_path / "cline" / "globalState.json")
    sitzung.lage = {"server_gestartet": True, "vorher": set(), "benutzt": []}
    vorhin = datetime.now().replace(microsecond=0) - timedelta(minutes=2)
    lmzeiten.aus_merken(tmp_path, "beendet", jetzt=vorhin)
    gesehen = {}
    echt = consultant._fahrer_anbinden

    def anbinden(server, fahrer, wurzel):
        gesehen["fahrer"] = fahrer
        return echt(server, fahrer, wurzel)

    def warten():
        raise ende("30 Minuten ohne Anfrage")

    monkeypatch.setattr(consultant, "_fahrer_anbinden", anbinden)
    code, text = consultant.lauf(tmp_path, warten=warten)
    assert code == 0
    fahrer = gesehen["fahrer"]
    hinweise = fahrer.hinweise_abholen()
    assert hinweise[0] == consultant.NEU_GESTARTET and len(hinweise) == 2, hinweise
    assert hinweise[1].startswith(f"[Hinweis des Kits] LM Studio war aus von {vorhin:%H:%M} bis zu deinem Start um "), \
        hinweise[1]
    assert ", weil der Mensch dich beendet hatte (Kit-BL-507, Kit-BL-523): Für dich hat das Kit" in hinweise[1]
    noch = fahrer.vorher_abholen()
    assert noch.startswith(f"[Hinweis des Kits, bis zum nächsten Lauf] LM Studio war aus von {vorhin:%H:%M} bis zu "
                           "deinem Start um "), noch
    letzte = lmzeiten.fenster(tmp_path)[-1]
    assert (letzte["grund"], letzte["an"]) == (grund, None), "das Ende hat das Kit gemerkt"
    if grund == "beendet":
        assert text == ("consultant beendet\nDie Werkbank hat das Modell des Beraters entladen und den Server von LM "
                        "Studio gestoppt (Kit-BL-522): Ein Programm, das LM Studio braucht, findet jetzt keinen "
                        "Server, bis der Berater wieder läuft."), text
    else:
        assert letzte["minuten"] == 30 and "Kit-BL-522" not in text and "Nach 30 Minuten ohne Anfrage" in text


def test_fand_der_start_den_server_an_merkt_das_kit_nichts(tmp_path, sitzung, monkeypatch,  # noqa: F811
                                                         kaefig_attrappe):
    monkeypatch.setattr(consultant, "PORT", 0)
    monkeypatch.setattr(consultant, "CLINE", tmp_path / "cline" / "globalState.json")

    def strg_c():
        raise KeyboardInterrupt

    assert consultant.lauf(tmp_path, warten=strg_c) == (0, "consultant beendet"), "wie seit S51 (Kit-BL-514)"
    assert not lmzeiten.datei(tmp_path).exists()


# --- Kit-BL-522: ein Versuch ohne LM Studio ---------------------------------------------------------------------------

def test_der_hinweis_sagt_was_aus_einem_versuch_ohne_lm_studio_folgt():
    fenster = [{"aus": _um(12, 41), "an": _um(12, 43), "grund": "beendet", "minuten": None}]
    voll = consultant.lm_studio_vorher({"server_aus": True, "ohne_modell": True}, fenster, _um(12, 43))
    assert voll == (
        "[Hinweis des Kits] LM Studio war aus von 12:41 bis zu deinem Start um 12:43, weil der Mensch dich beendet "
        "hatte (Kit-BL-507, Kit-BL-523): Für dich hat das Kit den Server gestartet und dein Modell geladen; beendet "
        "der Mensch dich oder endest du nach 30 Minuten ohne Anfrage von selbst (Kit-BL-514), entlädt es das Modell "
        "und stoppt den Server wieder. Was der Mensch in dieser Zeit ausprobierte und LM Studio braucht, fand keinen "
        "Server; kein Aufruf kam an, auch kein Befehl, ein Modell zu laden. Das siehst du nicht nach: Seit deinem "
        "Start läuft LM Studio. Was er sah, ist die Tatsache; dass sein Programm mit laufendem LM Studio nicht geht, "
        "folgt daraus nicht, und darauf schneidest du keine Kaskade (Kit-BL-522). Schlug es in dieser Zeit fehl, "
        "fragst du ihn zuerst, mit einer Frage: **A** — es soll auch gehen, wenn LM Studio ganz aus ist, so wie "
        "eben; das wird der Auftrag der nächsten Kaskade. **B** — es reicht, wenn LM Studio läuft; dann probiert er "
        "es noch einmal und beendet dich dafür nicht.")
    noch = consultant.lm_studio_noch({"server_aus": True}, "19.12. um 12:43", fenster, _um(12, 43))
    assert noch.startswith("[Hinweis des Kits, bis zum nächsten Lauf] LM Studio war aus von 12:41 bis zu deinem Start "
                           "um 12:43, weil der Mensch dich beendet hatte (Kit-BL-507, Kit-BL-518, Kit-BL-523). Was der "
                           "Mensch in dieser Zeit ausprobierte"), noch
    assert noch.endswith(voll.split("Seit deinem Start läuft LM Studio.", 1)[1])
    zwei = fenster + [{"aus": _um(13, 19), "an": _um(14, 7), "grund": "leerlauf", "minuten": 30}]
    assert "Was der Mensch in diesen Zeiten ausprobierte" in consultant.lm_studio_vorher({"server_aus": True}, zwei,
                                                                                          _um(14, 7))
    # ohne Zeiten wie seit S50 und S52; mit Server, aber ohne Modell zählen die Zeiten nicht
    assert consultant.lm_studio_vorher({"server_aus": True}) == consultant.LM_STUDIO_AUS
    assert consultant.lm_studio_vorher({"server_aus": False, "ohne_modell": True}, fenster) == consultant.OHNE_MODELL


def test_das_briefing_sagt_was_ein_versuch_ohne_lm_studio_zeigt():
    text = _briefing()
    assert ("Sagt ein Hinweis des Kits, dass LM Studio in der Zeit aus war, zeigt sein Lauf nur, wie sein Programm "
            "ohne LM Studio läuft: Darauf schneidest du keine Kaskade, du fragst ihn, wie der Hinweis sagt "
            "(Kit-BL-522).") in text
    assert ("Er probiert in einem eigenen Terminal; dich beendet er dafür nicht. Beendet er dich doch, schaltet das "
            "Kit LM Studio ganz aus; eine Voraussetzung, für die er dich beenden müsste (etwa: kein Modell "
            "geladen), schreibst du nicht (Kit-BL-522).") in text


def test_die_handabnahme_sagt_ob_lm_studio_dabei_laeuft(git_repo, capsys):
    _kaskade(git_repo, 13)
    assert handabnahme.main([], git_repo) == 0
    aus = capsys.readouterr().out
    assert ("Braucht es LM Studio, schreibst du in Schritt 1, ob LM Studio dabei läuft: Solange du läufst, ist es an "
            "und dein Modell geladen; beendet er dich, schaltet das Kit LM Studio ganz aus (Kit-BL-522). Eine "
            "Voraussetzung, für die er dich beenden müsste (etwa: kein Modell geladen), schreibst du nicht;") in aus


def test_stand_nennt_die_zeiten_waehrend_der_handabnahme(git_repo, capsys, monkeypatch):
    heute = datetime.now()
    monkeypatch.setenv("GIT_COMMITTER_DATE", _um(12, 36, heute).isoformat())
    _kaskade(git_repo, 13)
    lmzeiten.aus_merken(git_repo, "beendet", jetzt=_um(12, 41, heute))
    lmzeiten.an_merken(git_repo, jetzt=_um(12, 43, heute))
    lmzeiten.aus_merken(git_repo, "leerlauf", 30, jetzt=_um(13, 19, heute))
    lmzeiten.an_merken(git_repo, jetzt=_um(14, 7, heute))
    monkeypatch.setenv("GIT_COMMITTER_DATE", _um(12, 48, heute).isoformat())
    _antworten(git_repo, 13, "B — nach etwa 30 Sekunden bricht der Vorgang ab.")
    h = handabnahme.lage(git_repo)
    assert [(f["aus"], f["an"]) for f in h["lm_aus"]] == [(_um(12, 41, heute), _um(12, 43, heute))], \
        "nur die Zeit zwischen dem Commit davor und der Antwort, nicht das Ende im Leerlauf danach"
    schritt = _schritt(_stand(git_repo, capsys))
    assert schritt.endswith(
        "Der Auftrag der nächsten Kaskade beginnt damit: als A empfohlen, sein Satz wörtlich unter Lage (Kit-BL-487). "
        "Während der Handabnahme war LM Studio aus: von 12:41 bis 12:43, weil der Mensch dich beendet hatte "
        "(Kit-BL-523). Lief sein Versuch in dieser Zeit und braucht sein Programm LM Studio, fand es keinen Server; "
        "sein B zeigt dann nur, wie es ohne LM Studio läuft. Bevor du darauf die nächste Kaskade schneidest, fragst du "
        "ihn mit einer Frage (Kit-BL-522): **A** — es soll auch gehen, wenn LM Studio ganz aus ist, so wie eben; "
        "**B** — es reicht, wenn LM Studio läuft: Er probiert es noch einmal und beendet dich dafür nicht."), schritt


def test_ohne_zeiten_bleibt_der_nachsatz_wie_er_war(git_repo, capsys):
    _kaskade(git_repo, 13)
    _antworten(git_repo, 13, "B — geht nicht.")
    assert handabnahme.lage(git_repo)["lm_aus"] == []
    assert _schritt(_stand(git_repo, capsys)).endswith("sein Satz wörtlich unter Lage (Kit-BL-487).")
