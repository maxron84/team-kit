"""HM-147: Annotierte Zuweisung oberster Ebene wird in teile._rest und aushaertung.funktion_pruefen als Wert erkannt."""
import aushaertung
import teile

PLAN = "plans/team-kaskade-9-probe.md"
KOPF = ("# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n**Typ:** Bau\n**Stufen:** 1\n"
        "**Auftrag:** Probe\n**Vorbild:** keins\nRALPH_CAP=1\nBUDGET_EMPFEHLUNG_USD=10\n\n---\n")
STUFE = "\n## Stufe {n} — Titel {n}\n\n{text}\n\n```bauauftrag\n{zaun}```\n"


def test_annotierte_zuweisung_zahlt_als_wert():
    assert teile.ausserhalb("GRENZE: int = 5\n", "GRENZE: int = 6\n", ["GRENZE"]) is False


def test_anderes_ziel_ist_ausserhalb():
    assert teile.ausserhalb("GRENZE: int = 5\nX = 1\n", "GRENZE: int = 5\nX = 2\n", ["GRENZE"]) is True


def test_funktion_pruefen_erkennt_annotierte_zuweisung(tmp_path):
    (tmp_path / "plans").mkdir()
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "modul.py").write_text("GRENZE: int = 5\n", encoding="utf-8")
    (tmp_path / "doku.md").write_text("x\n", encoding="utf-8")
    zaun = "aendern: src/modul.py\nfunktion: GRENZE\nabnahme: tests/test_a.py\n"
    (tmp_path / PLAN).write_text(KOPF + STUFE.format(n=1, text="Text.", zaun=zaun), encoding="utf-8")
    fehler, _ = aushaertung.funktion_pruefen(tmp_path, PLAN)
    assert fehler == []
