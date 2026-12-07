"""HM-75: Fällt der Server beim Schreiben weg (lmrest.ServerNichtErreichbar), ist das Exit 4 mit
Grund und Protokollzeile, nicht Exit 6 mit leerem Grund."""
import abnahmetest
import lmrest
import lmsteuerung
import protokoll

PLAN = "plans/team-kaskade-9-probe.md"
PLANTEXT = ("# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n\n---\n\n## Stufe 1 — Modul\n\n"
            "`f()` liefert 1.\n\n```bauauftrag\naendern: src/modul.py\nabnahme: tests/test_modul.py\n```\n")


class _Sitzung:
    def __init__(self, *a, **k):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, name):
        return 0.0


def _weg(*a, **k):
    raise lmrest.ServerNichtErreichbar("Server weg")


def test_server_weg_beim_schreiben_ist_exit_4(tmp_path, monkeypatch):
    w = tmp_path / "w"
    (w / "plans").mkdir(parents=True)
    (w / "src").mkdir()
    (w / PLAN).write_text(PLANTEXT, encoding="utf-8")
    (w / "src" / "modul.py").write_text("def f():\n    return 0\n", encoding="utf-8")
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", _weg)
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path / "n"))
    erg = abnahmetest.abnahme_lokal(w, PLAN, 1)
    assert erg["code"] == 4
    assert "Server weg" in "; ".join(erg["fehler"])
    (zeile,) = protokoll.lies(tmp_path / "n")
    assert zeile["exit"] == 4 and zeile["grund"]
