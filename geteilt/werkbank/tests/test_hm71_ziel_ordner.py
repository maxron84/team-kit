"""HM-71: `--ziel` in einem fehlenden Ordner legt nichts an (Exit 3); ein Ziel unter dem Eingang wird abgewiesen."""
import subprocess

import abschluss

KOPF = ("**Plan:** Kaskade 99 — x\n**Stufen:** 1–2\n**Typ:** Produkt\n"
        "RALPH_CAP=2\nBUDGET_EMPFEHLUNG_USD=5\n---\n")
PLAN = "plans/team-kaskade-99-x.md"


def _repo(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / "plans").mkdir()
    (tmp_path / "plans" / "team-kaskade-99-x.md").write_text(KOPF, encoding="utf-8")


def test_fehlender_ordner_gibt_exit_3_und_legt_nichts_an(tmp_path, monkeypatch, capsys):
    _repo(tmp_path)
    monkeypatch.chdir(tmp_path)
    assert abschluss.verb(PLAN, str(tmp_path / "nein" / "a.md")) == 3
    assert "Ordner fehlt" in capsys.readouterr().err
    assert not (tmp_path / "nein").exists()


def test_ziel_unter_dem_eingang_wird_abgewiesen(tmp_path, monkeypatch, capsys):
    _repo(tmp_path)
    (tmp_path / "raw").mkdir()
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("WERKBANK_RAW", raising=False)
    assert abschluss.verb(PLAN, str(tmp_path / "raw" / "x.md")) == 3
    assert "Eingang" in capsys.readouterr().err
    assert list((tmp_path / "raw").iterdir()) == []


def test_ziel_unter_gesetztem_eingang_wird_abgewiesen(tmp_path, monkeypatch):
    _repo(tmp_path)
    (tmp_path / "eingang").mkdir()
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("WERKBANK_RAW", str(tmp_path / "eingang"))
    assert abschluss.verb(PLAN, str(tmp_path / "eingang" / "x.md")) == 3
    assert list((tmp_path / "eingang").iterdir()) == []
