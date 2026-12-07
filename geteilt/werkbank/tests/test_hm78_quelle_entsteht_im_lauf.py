"""HM-78: Entsteht eine Abnahmequelle, während das Modell schreibt, bleibt sie unberührt, wird als
übersprungen gemeldet und protokolliert; kein FileExistsError, kein Exit 1."""
import abnahmetest
import lmsteuerung
import protokoll

PLAN = "plans/team-kaskade-9-probe.md"
PLANTEXT = ("# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n\n---\n\n## Stufe 1 — Modul\n\n"
            "`f()` liefert 1.\n\n```bauauftrag\naendern: src/modul.py\nabnahme: tests/test_modul.py\n```\n")
FREMD = "# vom Menschen\n"


class _Sitzung:
    def __init__(self, *a, **k):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, name):
        return 0.0


def test_quelle_entsteht_im_lauf_bleibt_und_wird_gemeldet(tmp_path, monkeypatch):
    w = tmp_path / "w"
    (w / "plans").mkdir(parents=True)
    (w / "src").mkdir()
    (w / PLAN).write_text(PLANTEXT, encoding="utf-8")
    (w / "src" / "modul.py").write_text("def f():\n    return 0\n", encoding="utf-8")
    QUELLE = "plans/team-kaskade-9-probe/stufe-1/tests/test_modul.py"
    ziel = w / QUELLE

    def _schreiben(url, modell, anfrage, **_):
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(FREMD, encoding="utf-8")
        return {"text": "def test_x():\n    assert f() == 1\n", "fehler": [], "versuche": 1,
                "prompt_token": 1, "ausgabe_token": 1, "denk_token": 0,
                "einlesen_s": 0.0, "erzeugen_s": 0.0}

    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(abnahmetest, "test_schreiben", _schreiben)
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path / "n"))
    erg = abnahmetest.abnahme_lokal(w, PLAN, 1)
    assert erg["code"] == 0
    assert erg["geschrieben"] == []
    assert erg["uebersprungen"] == [QUELLE]
    assert ziel.read_text(encoding="utf-8") == FREMD
    (zeile,) = protokoll.lies(tmp_path / "n")
    assert zeile["exit"] == 0 and "schon vorhanden" in zeile["grund"]
