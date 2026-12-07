"""Abnahme K25, Stufe 16 (BL-34): abnahme_lokal reicht teile an den Testschreiber durch; meldet er zu_lang, endet es
mit Exit 7, sonst ohne Test mit Exit 6 wie bisher. Ohne Karte, unter tmp_path."""
import abnahmetest

PLAN = "plans/team-kaskade-9-probe.md"
PLANTEXT = ("# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n\n---\n\n## Stufe 1 — Modul\n\n"
            "`f()` liefert 1.\n\n```bauauftrag\naendern: src/modul.py\nabnahme: tests/test_modul.py\n```\n")
SUMMEN = {"versuche": 3, "prompt_token": 1, "ausgabe_token": 1, "denk_token": 0, "einlesen_s": 0.0,
          "erzeugen_s": 0.0}


class _Sitzung:
    def __init__(self, *a, **k):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, name):
        return 0.0


def _lauf(tmp_path, monkeypatch, ergebnis, **kw):
    w = tmp_path / "w"
    (w / "plans").mkdir(parents=True)
    (w / "src").mkdir()
    (w / PLAN).write_text(PLANTEXT, encoding="utf-8")
    (w / "src" / "modul.py").write_text("def f():\n    return 0\n", encoding="utf-8")
    gesehen = {}

    def schreiben(url, modell, anfrage, **k):
        gesehen.update(k)
        return dict(ergebnis, **SUMMEN)

    monkeypatch.setattr(abnahmetest.lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(abnahmetest, "test_schreiben", schreiben)
    return abnahmetest.abnahme_lokal(w, PLAN, 1, **kw), gesehen


def test_teile_gehen_durch_und_zu_lang_ist_exit_7(tmp_path, monkeypatch):
    erg, gesehen = _lauf(tmp_path, monkeypatch, {"text": None, "fehler": ["Antwort unbrauchbar, auch in Teilen"],
                                                 "zu_lang": True}, teile=["\nT1\n", "\nT2\n"])
    assert erg["code"] == 7 and erg["fehler"] == ["Antwort unbrauchbar, auch in Teilen"]
    assert gesehen["teile"] == ["\nT1\n", "\nT2\n"]


def test_ohne_test_exit_6_wie_bisher(tmp_path, monkeypatch):
    erg, gesehen = _lauf(tmp_path, monkeypatch, {"text": None, "fehler": ["Syntax"]})
    assert erg["code"] == 6 and erg["fehler"] == ["Syntax"] and tuple(gesehen["teile"]) == ()
