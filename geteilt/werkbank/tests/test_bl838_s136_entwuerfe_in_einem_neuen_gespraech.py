"""BL-838 (Skizze H, Welle S136): Auch in einem neuen Gespräch weiß der Berater, dass es Entwürfe gibt, welchen der Mensch
gewählt hat und dass das Kit ihn vor dem Bau noch anders zeichnen kann.

WAS DIE PROBE ZEIGTE (2027-01-02, das Update von `Feld Q` an einer Kopie)
    Der Auftrag stand, gewählt war ein Entwurf für den PC. In einem neuen Gespräch sagte der Mensch: „Zeig mir den gewählten
    Entwurf vorher noch fürs Handy.“ Der Berater las den Auftrag und die Worte dazu, suchte dann bei den Handy-Apps und
    schlug einen kleinen Webserver vor. Vom Zeichnen stand nirgends etwas, und gewählt war die 2 aus Runde 2 von vier:
    „die 2“ allein hätte die 2 der letzten Runde gemeint.

DER FIX
    stand nennt die Entwürfe, solange die Kaskade nicht baut, und werkbank.py spezialist sagt, wie der gewählte heißt."""
import json
import os

import pytest

import spezialist
import werkbank
from test_bl444_bl445_s25_testdatei_und_roter_plan import OHNE_TESTDATEI, _git, _schreibe, _stand

AUFTRAG = "plans/team-kaskade-{n}-neu/auftrag.md"
KOPF = "**Plan:** Kaskade {n} — Neu\n**Typ:** Bau\n**Auftrag:** Ein Gruß.\n**Vorbild:** keins\n---\n\n"
WIE = (" Will er vor dem Bau einen noch einmal sehen, anders oder fürs Handy, zeichnet ihn das Kit, rund zwei Minuten; wie, "
       "zeigt dir python3 team/werkbank/werkbank.py spezialist.\n")


def _commit(repo, betreff, **dateien):
    for name, text in dateien.items():
        _schreibe(repo, name, text)
    _git(repo, "add", "-A", "--", ".", ":!notizen")
    _git(repo, "commit", "-q", "--allow-empty", "-m", betreff)


def _kaskade(repo, n=1):
    _commit(repo, f"Auftrag {n}", **{"src/probe.py": "def gruss():\n    return 'Hallo'\n", "tests/test_probe.py":
                                     "def test_da():\n    assert True\n", AUFTRAG.format(n=n): KOPF.format(n=n) + OHNE_TESTDATEI})


def _runde(repo, nr, *schirme, gewaehlt=(), alter=0):
    """Eine Runde mit je einem Entwurf auf diesem Schirm („“: einer von vor S135, ohne Angabe), so viele Sekunden alt."""
    eintraege = [{"nr": i, "richtung": spezialist.RICHTUNGEN[i - 1][0], "bild": f"{i}.png", "s": 30,
                  **({"format": schirm} if schirm else {})} for i, schirm in enumerate(schirme, 1)]
    zeit = os.stat(repo).st_mtime + 1000 - alter
    for name, text in {"stand.json": json.dumps({"titel": "Radwerkstatt Speiche", "entwuerfe": eintraege}),
                       **{f"worte-{g}.md": "## Aussehen\n- warm\n" for g in gewaehlt}}.items():
        pfad = _schreibe(repo, f"notizen/entwurf/{nr}/{name}", text)
        os.utime(pfad, (zeit, zeit))


@pytest.fixture(autouse=True)
def _notizen(monkeypatch):
    monkeypatch.delenv("WERKBANK_NOTIZEN", raising=False)


def test_stand_nennt_den_gewaehlten(git_repo, monkeypatch, capsys):
    _kaskade(git_repo)
    assert "Kit-BL-838" not in _stand(git_repo, monkeypatch, capsys), "ohne Entwürfe kein Wort davon"
    _runde(git_repo, 1, "", "", "", gewaehlt=(2,))
    _runde(git_repo, 2, "handy", "handy")
    aus = _stand(git_repo, monkeypatch, capsys)
    satz = "Entwürfe (Kit-BL-838): Gewählt hat der Mensch Entwurf 2 aus Runde 1, gezeichnet für den PC." + WIE
    assert satz in aus, aus
    assert aus.index(satz) < aus.index("Nächster Schritt laut Briefing:") < aus.index("**Soll ich den Befehl selbst"), aus


@pytest.mark.parametrize("schirme, was", [
    (("handy", "handy"), "liegt Entwurf 1 und 2, gezeichnet fürs Handy"), (("pc",), "liegt Entwurf 1, gezeichnet für den PC")])
def test_stand_sagt_dass_noch_keiner_gewaehlt_ist(git_repo, monkeypatch, capsys, schirme, was):
    """Am nächsten Morgen, bevor es einen Auftrag gibt."""
    _commit(git_repo, "start", **{"AGENTS.md": "# Projekt\n"})
    _runde(git_repo, 1, "pc", "pc")
    _runde(git_repo, 2, *schirme)
    aus = _stand(git_repo, monkeypatch, capsys)
    assert "Schritt 1: der Auftrag unter" in aus
    assert f"Entwürfe (Kit-BL-838): In notizen/entwurf/2 {was}; gewählt hat der Mensch noch keinen." + WIE in aus, aus


def test_was_schon_gebaut_ist_nennt_stand_nicht_mehr(git_repo, monkeypatch, capsys):
    """Solange gebaut wird und danach geht es um die Seite, nicht um den Entwurf; neue gehören zur nächsten Kaskade."""
    _kaskade(git_repo)
    _runde(git_repo, 1, "pc", gewaehlt=(1,))
    assert "Kit-BL-838" in _stand(git_repo, monkeypatch, capsys)
    plan = AUFTRAG.format(n=1).replace("/auftrag.md", ".md")
    _commit(git_repo, "docs(plan): Kaskade 1", **{plan: "# Kaskade 1 — Neu\n\n## Stufe 1 — Gruß\n", ".ralph-plan": plan + "\n"})
    assert "Kit-BL-838" in _stand(git_repo, monkeypatch, capsys), "geplant, noch nicht gebaut"
    _commit(git_repo, "feat(stufe1): Gruß", **{"src/probe.py": "def gruss():\n    return 'Moin'\n"})
    assert "Kit-BL-838" not in _stand(git_repo, monkeypatch, capsys)
    _commit(git_repo, "Abschluss", **{"plans/kaskade-1-abschluss.md": "# Kaskade 1 — Abschluss-Protokoll\n"})
    _runde(git_repo, 1, "pc", gewaehlt=(1,), alter=5000)
    assert "Kit-BL-838" not in _stand(git_repo, monkeypatch, capsys), "der gehört zur ersten"
    _runde(git_repo, 2, "pc", "pc")
    aus = _stand(git_repo, monkeypatch, capsys)
    assert "In notizen/entwurf/2 liegt Entwurf 1 und 2, gezeichnet für den PC; gewählt hat der Mensch noch keinen." in aus, aus
    _kaskade(git_repo, 2)
    assert "In notizen/entwurf/2 liegt" in _stand(git_repo, monkeypatch, capsys)


def test_der_gewaehlte_ist_der_den_er_zuletzt_nahm(git_repo):
    assert spezialist.gewaehlt(git_repo) == (None, None)
    _runde(git_repo, 1, "pc", "pc", gewaehlt=(1, 2), alter=50)
    _runde(git_repo, 2, "handy", gewaehlt=(1,), alter=90)
    _runde(git_repo, 3, "pc")
    os.utime(git_repo / "notizen/entwurf/1/worte-1.md", (1, 1))
    ordner, eintrag = spezialist.gewaehlt(git_repo)
    assert (ordner.name, eintrag["nr"]) == ("1", 2), "er nahm zuletzt doch den aus der ersten Runde"


def test_die_hilfe_sagt_wie_er_heisst(git_repo, monkeypatch):
    """Und unter diesem Namen findet das Kit genau ihn, nicht den mit derselben Nummer aus der letzten Runde."""
    monkeypatch.setattr(spezialist.comfyui, "geeignet", lambda: "")
    monkeypatch.setattr(spezialist.comfyui, "fehlt", lambda: [])
    _runde(git_repo, 1, "pc", "pc", gewaehlt=(2,))
    _runde(git_repo, 2, "handy", "handy")
    gesagt = []
    assert spezialist.hilfe(git_repo, gesagt.append) == 0
    alles = "\n".join(gesagt)
    assert "Letzte Runde: notizen/entwurf/2, „Radwerkstatt Speiche“, fürs Handy, 1: ruhig, 2: wie von Hand; daraus keiner" in alles
    assert ("Gewählt hat der Mensch Entwurf 2 aus Runde 1, „wie von Hand“, für den PC, in Worten: notizen/entwurf/1/worte-2.md. "
            "Unter **Vorlage:** und hinter nimm heißt er 1/2.") in alles, alles
    assert spezialist.entwurf_finden(git_repo, *spezialist._nummer("1/2"))[0].name == "1"
    assert spezialist.entwurf_finden(git_repo, 2)[0].name == "2"


@pytest.mark.parametrize("gewaehlt, seite, zeigt", [((2,), True, "1/index.html"), ((), True, "2/index.html"),
                                                    ((1,), False, "1/1.png")])
def test_nur_ansehen_kostet_keine_zeichnung(git_repo, monkeypatch, gewaehlt, seite, zeigt):
    """Den gewählten, sonst die letzte Runde; ein eigenes Bild des Menschen hat keine Seite zum Wählen."""
    monkeypatch.setattr(spezialist.comfyui, "geeignet", lambda: "")
    monkeypatch.setattr(spezialist.comfyui, "fehlt", lambda: [])
    _runde(git_repo, 1, "pc", "pc", gewaehlt=gewaehlt)
    _runde(git_repo, 2, "pc")
    for runde in (1, 2) if seite else ():
        _schreibe(git_repo, f"notizen/entwurf/{runde}/index.html", "<!doctype html>\n")
    gesagt = []
    spezialist.hilfe(git_repo, gesagt.append)
    assert ("Will er ihn nur noch einmal ansehen, wie er ist, zeichnest du nicht: xdg-open notizen/entwurf/" + zeigt) in gesagt


@pytest.mark.parametrize("wort", ["--hilfe", "--help", "-h"])
def test_auch_mit_hilfe_sagt_er_was_jetzt_geht(monkeypatch, capsys, wort):
    """So fragte der Berater in der Probe und bekam nur die Liste der Befehle, nicht den gewählten Entwurf."""
    rufe = []
    monkeypatch.setattr(spezialist, "main", lambda werte, wurzel, ja: rufe.append((werte, ja)) or 0)
    assert werkbank.main(["spezialist", wort]) == 0
    assert rufe == [([], False)] and "spezialist [design <Datei>" in capsys.readouterr().out
    assert werkbank.main(["stand", wort]) == 0 and len(rufe) == 1
