"""Abnahme K16, Stufe 8 (BL-13): abschluss nimmt den Weg des Architekten aus werkbank.toml, der Zuruf gilt
davor, ein falscher Weg ist Exit 3. Test-Repo unter tmp_path, bis die Fragen offen sind (Exit 7)."""
import abschluss

PLAN = "plans/team-kaskade-9-probe.md"
FRAGEN = "plans/kaskade-9-abschluss-fragen.md"
KOPF = ("# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n**Typ:** Bau\n**Stufen:** 1\n"
        "**Auftrag:** Probe\nRALPH_CAP=1\nBUDGET_EMPFEHLUNG_USD=10\n\n---\n")


def _aufbau(repo, wege=None):
    (repo / "plans").mkdir(exist_ok=True)
    (repo / PLAN).write_text(KOPF, encoding="utf-8")
    if wege is not None:
        (repo / "werkbank.toml").write_text("[wege]\n" + wege, encoding="utf-8")


def _abschnitt_6(repo):
    return "## 6. Für Menschen" in (repo / FRAGEN).read_text(encoding="utf-8")


def test_ohne_datei_entfernt(git_repo, monkeypatch):
    monkeypatch.chdir(git_repo)
    _aufbau(git_repo)
    assert abschluss.verb(PLAN) == 7
    assert _abschnitt_6(git_repo)


def test_zuruf_entfernt_vor_der_datei(git_repo, monkeypatch):
    monkeypatch.chdir(git_repo)
    _aufbau(git_repo, 'architekt = "lokal"\n')
    assert abschluss.verb(PLAN, lokal=False) == 7
    assert _abschnitt_6(git_repo)
