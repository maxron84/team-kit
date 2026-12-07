"""Skizze H, Welle S6: der Rueckkanal als Pflicht — die Zeile „Kit-Meldungen dieser Kaskade“ im Abschluss-Doc.

Entscheid des Owners vor S6, woertlich: „Warnen, Closeout-Pflicht (Recommended)“ — der Closeout verlangt im
Abschluss-Doc die Zeile (gemeldet, abgelegt oder keine). Die Werkbank fuehrt sie in der Fragen-Datei vor Abschnitt 1:
vorbelegt mit „keine“, wenn keine Kit-Datei des Projekts von team/.kit-stand abweicht, sonst offen.
"""
import abschluss
from test_kit_s5c_architekt import PLAN, _git, _kaskade, _schreibe

ZEILE = "Kit-Meldungen dieser Kaskade"
FRAGEN = "plans/kaskade-10-abschluss-fragen.md"


def _geaenderte_kit_datei(repo):
    """team/.kit-stand ueber team/lib.sh, danach die Datei im Projekt geaendert."""
    _schreibe(repo, "team/lib.sh", "# lib\n")
    summe = abschluss._kit_stand().pruefsumme(str(repo / "team" / "lib.sh"))
    _schreibe(repo, "team/.kit-stand", f"# Kit-BL-270\n{summe}  team/lib.sh\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "Kit")
    _schreibe(repo, "team/lib.sh", "# lib, im Projekt geaendert\n")


def _alle_antworten(repo):
    pfad = repo / FRAGEN
    pfad.write_text(pfad.read_text(encoding="utf-8").replace("Antwort:\n", "Antwort:\nja\n"), encoding="utf-8")


def test_ohne_abweichung_steht_keine_schon_da(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _kaskade(git_repo)
    assert abschluss.verb(PLAN) == abschluss.EXIT_FRAGEN_OFFEN
    assert f"{ZEILE}: keine\n" in (git_repo / FRAGEN).read_text(encoding="utf-8")
    _alle_antworten(git_repo)
    assert abschluss.verb(PLAN) == 0, capsys.readouterr()
    doc = (git_repo / "plans" / "kaskade-10-abschluss.md").read_text(encoding="utf-8")
    assert f"**{ZEILE}:** keine\n" in doc, doc[:900]


def test_mit_abweichung_ist_die_zeile_offen(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _kaskade(git_repo)
    _geaenderte_kit_datei(git_repo)
    assert abschluss.verb(PLAN) == abschluss.EXIT_FRAGEN_OFFEN
    fragen = (git_repo / FRAGEN).read_text(encoding="utf-8")
    assert f"{ZEILE}: \n" in fragen and "Abweichend von team/.kit-stand: team/lib.sh" in fragen, fragen[:600]
    _alle_antworten(git_repo)
    capsys.readouterr()
    assert abschluss.verb(PLAN) == abschluss.EXIT_FRAGEN_OFFEN, "Ohne die Zeile ist der Closeout offen."
    assert f"Fragen offen: {ZEILE} in" in capsys.readouterr().out
    pfad = git_repo / FRAGEN
    pfad.write_text(pfad.read_text(encoding="utf-8").replace(f"{ZEILE}: \n", f"{ZEILE}: gemeldet (lib.md)\n"),
                    encoding="utf-8")
    assert abschluss.verb(PLAN) == 0
    doc = (git_repo / "plans" / "kaskade-10-abschluss.md").read_text(encoding="utf-8")
    assert f"**{ZEILE}:** gemeldet (lib.md)\n" in doc, doc[:900]


def test_eine_fragen_datei_von_vor_s6_bekommt_die_zeile(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _kaskade(git_repo)
    alt = abschluss.fragen(10, "Probe fuer den Abschluss").replace(abschluss.kit_block(), "")
    assert ZEILE not in alt
    _schreibe(git_repo, FRAGEN, alt.replace("Antwort:\n", "Antwort:\nja\n"))
    assert abschluss.verb(PLAN) == 0
    assert f"Die Zeile {ZEILE} fehlte" in capsys.readouterr().out
    assert f"{ZEILE}: keine\n" in (git_repo / FRAGEN).read_text(encoding="utf-8")
    assert abschluss.antworten((git_repo / FRAGEN).read_text(encoding="utf-8")) == {n: "ja" for n in range(1, 7)}
