"""Abnahme K23, Stufe 6 (BL-25): der ganze Sweep. Plan aus .ralph-plan oder --plan, Stand aus .harry-state oder
.marv-state oder --von; je naht ein Punkt der Reihe nach, jeder druckt seine Zeile; der Stand wird nur weitergesetzt,
wenn werkbank.toml die Rolle lokal führt; LM Studio weg hält an. pruefe_punkt ist eine Attrappe, Repo unter tmp_path."""
import subprocess

import pytest

import lmsteuerung
import sweep

PLAN = "plans/team-kaskade-9-probe.md"
PLANTEXT = "# Kaskade 9 — Probe\n\n```fokus\nnaht: rechner rechnet\nbewusst: so gewollt\nmarv: leer\nnaht: die Hilfe\n```\n"
FOKUS = (["so gewollt"], ["leer"])


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


@pytest.fixture
def repo(git_repo):
    (git_repo / ".gitignore").write_text("__pycache__/\n.pytest_cache/\n.ralph-plan\n.harry-state\n.marv-state\n",
                                         encoding="utf-8")
    for name, inhalt in {"src/rechner.py": "x = 1\n", "plans/beutebuch.md": "# Beutebuch\n\n## Funde\n",
                         PLAN: PLANTEXT}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "von")
    (git_repo / "src" / "rechner.py").write_text("x = 2\n", encoding="utf-8")
    (git_repo / "src" / "neu.py").write_text("y = 1\n", encoding="utf-8")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "stand")
    (git_repo / ".ralph-plan").write_text(PLAN + "\n", encoding="utf-8")
    (git_repo / ".harry-state").write_text(_git(git_repo, "rev-parse", "HEAD~1"), encoding="utf-8")
    return git_repo


def _attrappe(monkeypatch, ergebnisse=None):
    aufrufe = []

    def pruefe_punkt(wurzel, rolle, plan, i, punkt, fokus, von, stand, geaendert):
        aufrufe.append((rolle, plan, i, punkt, fokus, von, stand, sorted(geaendert)))
        e = (ergebnisse or {}).get(i, ("ohne", "geprüft, ohne Befund"))
        if isinstance(e, BaseException):
            raise e
        return e
    monkeypatch.setattr(sweep, "pruefe_punkt", pruefe_punkt)
    return aufrufe


def _wege_lokal(repo):
    (repo / "werkbank.toml").write_text('[wege]\nharry = "lokal"\n', encoding="utf-8")
    _git(repo, "add", "werkbank.toml")
    _git(repo, "commit", "-q", "-m", "wege")


def test_punkte_der_reihe_nach(repo, monkeypatch, capsys):
    aufrufe = _attrappe(monkeypatch, {1: ("fund", "Fund HM-1")})
    von, stand = _git(repo, "rev-parse", "HEAD~1").strip(), _git(repo, "rev-parse", "HEAD").strip()
    code, meldung = sweep.sweep(repo, "harry")
    geaendert = ["src/neu.py", "src/rechner.py"]
    assert aufrufe == [("harry", PLAN, 1, "rechner rechnet", FOKUS, von, stand, geaendert),
                       ("harry", PLAN, 2, "die Hilfe", FOKUS, von, stand, geaendert)]
    assert (code, meldung) == (0, f"Harry lokal über {von[:7]}..{stand[:7]}: Funde 1, Vermutungen 0, "
                                  "ohne Befund 1, nicht geprüft 0")
    assert capsys.readouterr().out.splitlines() == ["Punkt 1: Fund HM-1", "Punkt 2: geprüft, ohne Befund"]


def test_stand_nur_gelesen(repo, monkeypatch):
    _attrappe(monkeypatch)
    vorher = (repo / ".harry-state").read_text(encoding="utf-8")
    assert sweep.sweep(repo, "harry")[0] == 0
    assert (repo / ".harry-state").read_text(encoding="utf-8") == vorher


def test_den_stand_setzt_das_kit_auch_mit_alten_wegen(repo, monkeypatch):
    """Im Kit (Welle S5b): In `Feld H` setzte der Sweep .harry-state selbst weiter, wenn werkbank.toml die Rolle
    lokal fuehrte. Im Kit fuehrt den Stand das Kit (Welle S2), und eine alte Tabelle [wege] gilt nicht."""
    _attrappe(monkeypatch)
    _wege_lokal(repo)
    vorher = (repo / ".harry-state").read_text(encoding="utf-8")
    assert sweep.sweep(repo, "harry")[0] == 0
    assert (repo / ".harry-state").read_text(encoding="utf-8") == vorher


def test_plan_und_von_als_schalter_lassen_den_stand(repo, monkeypatch):
    aufrufe = _attrappe(monkeypatch)
    _wege_lokal(repo)
    (repo / ".ralph-plan").write_text("plans/fehlt.md\n", encoding="utf-8")
    vorher = (repo / ".harry-state").read_text(encoding="utf-8")
    assert sweep.sweep(repo, "harry", PLAN, "HEAD~2")[0] == 0
    assert (repo / ".harry-state").read_text(encoding="utf-8") == vorher
    assert aufrufe[0][5] == _git(repo, "rev-parse", "HEAD~2").strip()


def test_marv_nimmt_marv_state(repo, monkeypatch):
    aufrufe = _attrappe(monkeypatch)
    (repo / ".marv-state").write_text(_git(repo, "rev-parse", "HEAD~1"), encoding="utf-8")
    assert sweep.sweep(repo, "marv")[1].startswith("Marv lokal über ")
    assert [a[0] for a in aufrufe] == ["marv", "marv"]


def test_nichts_zu_tun(repo, monkeypatch):
    aufrufe = _attrappe(monkeypatch)
    stand = _git(repo, "rev-parse", "HEAD").strip()
    assert sweep.sweep(repo, "harry", von=stand) == (0, f"Harry lokal: nichts zu tun, kein neuer Commit seit {stand[:7]}")
    assert aufrufe == []


def test_lm_studio_weg_haelt_an(repo, monkeypatch, capsys):
    aufrufe = _attrappe(monkeypatch, {1: lmsteuerung.LmStudioFehler("Sperre belegt")})
    assert sweep.sweep(repo, "harry") == (4, "Harry lokal: Halt bei Punkt 1 von 2, LM Studio nicht erreichbar")
    assert len(aufrufe) == 1
    assert "Punkt 1: Halt, LM Studio: Sperre belegt" in capsys.readouterr().out


@pytest.mark.parametrize("vorbereiten, grund", [
    (lambda r: (r / "neu.txt").write_text("x", encoding="utf-8"), "Baum nicht sauber"),
    (lambda r: (r / ".harry-state").unlink(), "nicht lesbar"),
    (lambda r: (r / ".harry-state").write_text("0" * 40 + "\n", encoding="utf-8"), "Stand unbekannt"),
    (lambda r: (r / ".ralph-plan").write_text("plans/fehlt.md\n", encoding="utf-8"), "nicht lesbar"),
])
def test_falsch(repo, monkeypatch, vorbereiten, grund):
    _attrappe(monkeypatch)
    vorbereiten(repo)
    with pytest.raises(sweep.SweepFalsch, match=grund):
        sweep.sweep(repo, "harry")


def test_unbekannte_rolle(repo, monkeypatch):
    _attrappe(monkeypatch)
    with pytest.raises(sweep.SweepFalsch, match="unbekannte Rolle: axel"):
        sweep.sweep(repo, "axel")
