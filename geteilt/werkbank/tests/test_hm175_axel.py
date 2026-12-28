"""Reproducer für HM-175: _teile wird bei gruen mit leerer Liste aufgerufen und zwingt Exit 7."""
import bausteine
import bauauftrag
import frank
import lmsteuerung
import protokoll
import sweep

import axel


class _SitzungAttrappe:
    def __init__(self, url=None):
        self.url = url

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def modell(self, m):
        return 1.0


class _Antwort:
    text = "leere Antwort des Modells"


class _Abnahme:
    def __init__(self, ziel, quelle):
        self.ziel = ziel
        self.quelle = quelle


class _Auftrag:
    def __init__(self):
        self.aendern = ["src/axel.py"]
        self.abnahme = [_Abnahme("tests/test_hm175_axel.py", "tests/test_hm175_axel.py")]
        self.neu = "neu"
        self.plan = "plans/plan.md"
        self.aufgabe = "aufgabe"


def test_hm175_gruen_erster_fehler_fragt_nicht_in_teilen(git_repo, monkeypatch):
    """Franks Test ohne Änderung grün + Fehlschlag der ersten Runde ⇒ Exit 6, nicht Exit 7."""
    hm = "HM-175"

    beutebuch = git_repo / "beutebuch.md"
    beutebuch.write_text("inhalt", encoding="utf-8")
    werkzeug = git_repo / "werkzeug.bin"
    werkzeug.write_text("x", encoding="utf-8")
    plan_pfad = git_repo / "plans" / "plan.md"
    plan_pfad.parent.mkdir(parents=True, exist_ok=True)
    plan_pfad.write_text("x", encoding="utf-8")
    src = git_repo / "src" / "axel.py"
    src.parent.mkdir(parents=True, exist_ok=True)
    src.write_text("# axel\n", encoding="utf-8")

    monkeypatch.setattr(frank, "BEUTEBUCH", "beutebuch.md")
    monkeypatch.setattr(frank, "WERKZEUG", werkzeug)
    monkeypatch.setattr(frank, "plan_pfad", lambda h: "plans/plan.md")
    monkeypatch.setattr(bausteine, "unsauber", lambda w: False)
    monkeypatch.setattr(frank, "fund", lambda text, h: {
        "hm": h, "titel": "t", "status": frank.AN_AXEL,
        "dateien": ["src/axel.py"], "block": "b",
        "reproducer": "tests/test_hm175_axel.py",
    })
    monkeypatch.setattr(bauauftrag, "lies", lambda w, p, k: _Auftrag())
    monkeypatch.setattr(frank, "ohne_fix_gruen", lambda w, h, r: True)
    monkeypatch.setattr(bauauftrag, "modell_fuer", lambda text: "mod")
    monkeypatch.setattr(lmsteuerung, "Sitzung", _SitzungAttrappe)
    monkeypatch.setattr(sweep, "suche",
                        lambda url, m, t: [(_Antwort(), "leere Antwort", 0.5)])
    monkeypatch.setattr(axel, "bericht", lambda h: None)
    monkeypatch.setattr(axel, "fehlende_namen", lambda w, t: [])
    monkeypatch.setattr(axel, "doppel_kandidaten", lambda text, f: [])
    monkeypatch.setattr(protokoll, "anhaengen", lambda *a, **k: None)

    code, meldung = axel.ermittle(git_repo, hm)

    # Bis Welle S98 Exit 6; seither ist auch das ein Fall für den Menschen (Kit-BL-697), ohne Teile wie zuvor
    assert code == 7 and "nicht in Teile zerlegbar" not in meldung
