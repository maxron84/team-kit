"""Welle S40 (Kit-BL-479): Der Fahrer sagt, was ein Exit heißt, und fährt denselben Befehl nach einem Halt erst nach
einer neuen Antwort des Menschen. Der Owner, 2026-12-15, in der ersten Kaskade mit S37: „Wird auf die jeweiligen Exit
Codes entsprechend reagiert vom fahrer?“ Bis dahin nannte der Hinweis nur die Zahl. Hielt der Bau an (etwa Exit 44,
die Suite rot), nannte stand denselben Befehl wieder, und mit der Freigabe A hätte der Berater ihn ohne den Menschen
noch einmal fahren können; am selben Tag lief plan so fünfmal (Kit-BL-475).

Seit Welle S72 (Kit-BL-571) gilt die Freigabe A nach einem Halt weiter, bis derselbe Befehl dreimal hintereinander
anhielt; der Owner am 2026-12-22: „das reicht wenn ich einmal A wähle für JA.“ Die Tests hier prüfen die Grenze.
"""
import sys

import pytest

import aushaertung
import consultant
import stand

PLAN = "plans/team-kaskade-7-probe.md"
NUR_LINUX = pytest.mark.skipif(sys.platform == "win32", reason="fahren gibt es nur unter Linux (Kit-BL-387)")


@pytest.mark.parametrize("art, code, normal, teil", [
    ("sequenz", 46, True, "der Abschluss legte die Fragen an"), ("sequenz", 0, True, "fertig"),
    ("sequenz", 44, False, "die Suite ist rot"), ("sequenz", 47, False, "nicht quittiert"),
    ("plan", 0, True, "fertig"), ("plan", 46, False, "offen: der Lauf braucht den Menschen"),
    ("plan", 1, False, "ohne Ergebnis"), ("abschluss", 46, True, "noch nicht alle beantwortet"),
    ("buchen", 0, True, "fertig"), ("buchen", 1, False, "ein echter Fehler"), ("?", 3, False, "die Startprüfung"),
    ("?", 99, False, "ein Exit, den das Kit nicht kennt"),
])
def test_was_ein_exit_heisst(art, code, normal, teil):
    ist_normal, satz = consultant.bewertung(art, code)
    assert ist_normal is normal and satz.startswith(f"Exit {code} heißt: ") and teil in satz, satz


def test_welche_zeile_das_ist():
    assert consultant.art_der_zeile(aushaertung.befehl_plan(PLAN), PLAN) == "plan"
    assert consultant.art_der_zeile(aushaertung.befehl(PLAN), PLAN) == "sequenz"
    assert consultant.art_der_zeile(aushaertung.befehl_abschluss(PLAN), PLAN) == "abschluss"
    assert consultant.art_der_zeile(aushaertung.befehl_buchen(7, "produkt"), PLAN) == "buchen"
    assert consultant.art_der_zeile("ls", PLAN) == "?"


def _lage(zeile, schritt="Schritt 3: …"):
    return {"kaskade": 7, "plan": PLAN, "schritt": schritt, "zeile": zeile, "text": ""}


def test_der_hinweis_nach_einem_halt_und_im_normalen_gang():
    auftrag = {"zeile": "x", "freigabe": "A", "kaskade": 7, "eingabe": (3, "A"), "art": "sequenz", "halte": 3}
    text = consultant.Fahrer.hinweis(auftrag, "bash s.sh", 44, 60, False, [], _lage(aushaertung.befehl(PLAN)))
    assert ("endete nach 1 min 0 s mit Exit 44. Exit 44 heißt: der Lauf ist durch, aber die Suite ist rot."
            in text), text
    assert ("Das ist ein Halt, kein normaler Gang: Leg dem Menschen Ursache und Vorschlag vor, auch mit Freigabe A"
            in text), text
    assert "gilt weiter" not in text, text
    text = consultant.Fahrer.hinweis(auftrag, "bash s.sh", 46, 60, False, [], _lage("", "Schritt 4: offen …"))
    assert "Exit 46 heißt: der Abschluss legte die Fragen an" in text, text
    assert "Das ist der normale Gang. Die Freigabe A gilt weiter, bis Kaskade 7 durch ist" in text, text


class _Halter:
    def frei(self):
        pass

    def wieder(self, frist_s=0):
        pass


def _mensch(*texte):
    nachrichten = [{"role": "system", "content": "s"}]
    for text in texte:
        nachrichten += [{"role": "assistant", "content": stand.FRAGE},
                        {"role": "user", "content": f'<user_input mode="act">{text}</user_input>'}]
    return nachrichten


@NUR_LINUX
def test_nach_einem_halt_faehrt_derselbe_befehl_erst_nach_einer_neuen_antwort(git_repo, monkeypatch):
    zeile = "exit 44" + aushaertung.ENDE["bash"]
    fahrer = consultant.Fahrer(git_repo)
    monkeypatch.setattr(fahrer, "lage", lambda: _lage(zeile))
    fahrer.eingabe_merken(_mensch("A"))
    for halte in (1, 2, 3):  # Welle S72 (Kit-BL-571): mit A bis zum dritten Halt hintereinander
        assert fahrer.annehmen()[0] is True, halte
        assert fahrer.ein_lauf(_Halter(), fahrer.naechster()) == 44
        assert fahrer.letzter == {"zeile": zeile, "code": 44, "eingabe": (2, "A"), "halt": True, "halte": halte}
    ok, text = fahrer.annehmen()
    assert not ok and text.startswith("Derselbe Befehl hielt eben an (Exit 44), zum 3. Mal") and "Kit-BL-479" in text
    andere = "true" + aushaertung.ENDE["bash"]
    monkeypatch.setattr(fahrer, "lage", lambda: _lage(andere))
    assert fahrer.annehmen()[0] is True, "ein anderer Befehl läuft mit derselben Freigabe A"
    fahrer.laeuft, fahrer.auftrag = False, None
    monkeypatch.setattr(fahrer, "lage", lambda: _lage(zeile))
    fahrer.eingabe_merken(_mensch("A", "A"))  # der Mensch antwortet noch einmal
    assert fahrer.annehmen()[0] is True, "nach seiner neuen Antwort fährt derselbe Befehl wieder"


@NUR_LINUX
def test_im_normalen_gang_haelt_nichts(git_repo, monkeypatch):
    zeile = "exit 0" + aushaertung.ENDE["bash"]
    fahrer = consultant.Fahrer(git_repo)
    monkeypatch.setattr(fahrer, "lage", lambda: _lage(zeile))
    fahrer.eingabe_merken(_mensch("A"))
    assert fahrer.annehmen()[0] is True
    assert fahrer.ein_lauf(_Halter(), fahrer.naechster()) == 0
    assert fahrer.letzter["halt"] is False and fahrer.annehmen()[0] is True


def test_briefing_und_howto_sagen_es():
    from pathlib import Path
    wurzel = Path(__file__).resolve().parents[3]
    briefing, howto = wurzel / "bootstrap" / "consultant.md", wurzel / "doku" / "howto-lokal-mit-cline.md"
    if not briefing.is_file() or not howto.is_file():
        pytest.skip("Briefing und Howto liegen hier nicht (Installation des Projekts)")
    text = " ".join(briefing.read_text(encoding="utf-8").split())
    assert ("Der Hinweis sagt auch, was der Exit heißt und ob er der normale Gang ist; ist er ein Halt, suchst du die "
            "Ursache.") in text
    assert ("Hielt derselbe Befehl dreimal hintereinander an, oder braucht die Ursache den Menschen, legst du ihm "
            "Ursache und Vorschlag vor; dann fährt das Kit ihn erst nach seiner neuen Antwort.") in text
    how = " ".join(howto.read_text(encoding="utf-8").split())
    assert "Hält ein Lauf an, gilt dein A weiter (Welle S72):" in how
