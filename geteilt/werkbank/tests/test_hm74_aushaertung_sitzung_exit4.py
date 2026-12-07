"""HM-74: LmStudioFehler aus Sitzung.__enter__ (Sperre belegt / nicht erreichbar) ergibt Exit 4 mit
Protokollzeile, keinen Traceback. Ohne Karte: Sitzung wird durch eine Attrappe ersetzt."""
import abnahmetest
import lmsteuerung
import protokoll

PLAN = "plans/team-kaskade-9-probe.md"
PLANTEXT = ("# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n\n---\n\n## Stufe 1 — Modul\n\n"
            "`f()` liefert 1.\n\n```bauauftrag\naendern: src/modul.py\nabnahme: tests/test_modul.py\n```\n")


class _Kaputt:
    def __init__(self, *a, **k):
        pass

    def __enter__(self):
        raise lmsteuerung.LmStudioFehler("Sperre belegt")

    def __exit__(self, *a):
        return False


def test_sitzung_enter_fehler_ist_exit_4(tmp_path, monkeypatch):
    w = tmp_path / "w"
    (w / "plans").mkdir(parents=True)
    (w / "src").mkdir()
    (w / PLAN).write_text(PLANTEXT, encoding="utf-8")
    (w / "src" / "modul.py").write_text("def f():\n    return 0\n", encoding="utf-8")
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Kaputt)
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path / "n"))
    erg = abnahmetest.abnahme_lokal(w, PLAN, 1)
    assert erg["code"] == 4
    assert "Sperre belegt" in "; ".join(erg["fehler"])
    (zeile,) = protokoll.lies(tmp_path / "n")
    assert zeile["exit"] == 4 and zeile["art"] == "aushaertung"
