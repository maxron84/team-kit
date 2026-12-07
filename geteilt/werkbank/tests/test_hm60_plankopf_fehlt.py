"""HM-60: Fehlt dem Plankopf ein Schlüssel, endet `abschluss` mit Exit 3 und nennt ihn, vor der Fragen-Datei."""
import subprocess

import abschluss


def _repo(tmp_path, kopf):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / "plans").mkdir()
    (tmp_path / "plans" / "team-kaskade-99-x.md").write_text(kopf, encoding="utf-8")


def test_plan_ohne_kopf_gibt_exit_3(tmp_path, monkeypatch, capsys):
    _repo(tmp_path, "# Plan ohne Kopf\n")
    monkeypatch.chdir(tmp_path)
    ziel = tmp_path / "out" / "ziel.md"
    assert abschluss.verb("plans/team-kaskade-99-x.md", str(ziel)) == 3
    err = capsys.readouterr().err
    assert "Plan" in err and "Stufen" in err
    assert not (tmp_path / "out").exists()


def test_vollstaendiger_kopf_wird_nicht_beanstandet(tmp_path, monkeypatch):
    kopf = ("**Plan:** Kaskade 99 — x\n**Stufen:** 1–2\n**Typ:** Produkt\n"
            "RALPH_CAP=2\nBUDGET_EMPFEHLUNG_USD=5\n---\n")
    _repo(tmp_path, kopf)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "out").mkdir()  # HM-71: der Ordner des Ziels muss existieren
    ziel = tmp_path / "out" / "ziel.md"
    assert abschluss.verb("plans/team-kaskade-99-x.md", str(ziel)) == 7
