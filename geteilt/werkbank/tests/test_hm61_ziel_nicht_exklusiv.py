"""HM-61: Das Ziel wird exklusiv geschrieben; legt jemand es zwischen Prüfung und Schreiben an, bleibt es unverändert (Exit 3)."""
import subprocess

import abschluss

KOPF = ("**Plan:** Kaskade 99 — x\n**Stufen:** 1–2\n**Typ:** Produkt\n"
        "RALPH_CAP=2\nBUDGET_EMPFEHLUNG_USD=5\n**Auftrag:** a\n---\n")


def _lauf(tmp_path, monkeypatch, lokal):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / "plans").mkdir()
    (tmp_path / "plans" / "team-kaskade-99-x.md").write_text(KOPF, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    (tmp_path / "out").mkdir()  # HM-71: der Ordner des Ziels muss existieren
    ziel = tmp_path / "out" / "ziel.md"

    def doc_stub(*a, **k):
        ziel.write_text("MENSCH", encoding="utf-8")
        return "MASCHINE"

    monkeypatch.setattr(abschluss, "antworten", lambda t: {i: "x" for i in range(1, 7)})
    monkeypatch.setattr(abschluss, "doc", doc_stub)
    monkeypatch.setattr(abschluss, "lokal_lauf", lambda *a: {"code": 0, "text": "t"})
    code = abschluss.verb("plans/team-kaskade-99-x.md", str(ziel), lokal=lokal)
    return code, ziel


def test_ziel_im_wettlauf_wird_nicht_ueberschrieben(tmp_path, monkeypatch):
    code, ziel = _lauf(tmp_path, monkeypatch, False)
    assert code == 3
    assert ziel.read_text(encoding="utf-8") == "MENSCH"


def test_ziel_im_wettlauf_lokal_wird_nicht_ueberschrieben(tmp_path, monkeypatch):
    code, ziel = _lauf(tmp_path, monkeypatch, True)
    assert code == 3
    assert ziel.read_text(encoding="utf-8") == "MENSCH"
