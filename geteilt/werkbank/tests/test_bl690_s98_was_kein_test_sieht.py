"""Welle S98 (Kit-BL-690): Ändert die Vorlage den Code, sind die Tests aber schon ohne sie grün, ist nicht das Verhalten
schon da, sondern der Test blind. plan fragt den Testschreiber einmal neu, mit dem Unterschied; findet er nichts, sagen
plan und stand, was kein Test sieht, statt den Auftrag für erfüllt zu halten.

Im Feld O wünschte sich der Mensch nach „Mobile First statt Web“ einen Umbau: der Knopf in voller Breite unter dem Feld
statt daneben, das Kästchen links. Die Abnahmetests prüften nur Texte und Abläufe, waren also gegen den alten Code grün,
und plan hielt nach 507 s an. Der Berater schrieb: „das Gebaute erfüllt die neuen Specs schon“."""
import json
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

import pytest

import abnahmetest
import aushaertung
import planer
import stand

PLAN, STAMM = "plans/team-kaskade-1-probe.md", "plans/team-kaskade-1-probe"
AUFTRAG = f"{STAMM}/auftrag.md"
QUELLE = "tests/test_k1_stufe1.py"
ALT = 'def gruss(name):\n    """Alt."""\n    return "Hallo " + name\n'
NEU = "Am Ende steht ein Ausrufezeichen.\n\n```python\ndef gruss(name):\n    return \"Hallo \" + name + \"!\"\n```"
BLIND = "from gruss import gruss\n\n\ndef test_gruss():\n    assert gruss(\"Eva\").startswith(\"Hallo Eva\")\n"
SIEHT = "from gruss import gruss\n\n\ndef test_gruss():\n    assert gruss(\"Eva\") == \"Hallo Eva!\"\n"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True).stdout


def _schreibe(repo, rel, text):
    pfad = repo / rel
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(text, encoding="utf-8", newline="\n")


def _auftrag(sprache=planer.PY):
    return {"plan": PLAN, "pfad": AUFTRAG, "rumpf": "## Entscheide\n\n- Der Gruß endet mit !", "text": "", "dateien": [],
            "kopf": {"Plan": "Kaskade 1 — Probe", "Typ": "Bau", "Auftrag": "Gruß", "Vorbild": "keins"},
            "sprache": sprache}


def _plan(repo, vorlage=NEU, test=BLIND, datei="src/gruss.py", code=ALT):
    _schreibe(repo, "pyproject.toml", "[tool.pytest.ini_options]\npythonpath = [\"src\"]\n")
    _schreibe(repo, datei, code)
    schnitt = [{"nr": 1, "titel": "Gruß", "datei": datei, "neu": False, "funktionen": ["gruss"], "inhalt": "x"}]
    texte = [vorlage]
    _schreibe(repo, AUFTRAG, "**Plan:** Kaskade 1 — Probe\n**Typ:** Bau\n**Auftrag:** Gruß.\n**Vorbild:** keins\n---\n\n"
                             "## Lage\n\n- Probe.\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "docs(auftrag): Kaskade 1")
    _schreibe(repo, PLAN, planer.plan_text(_auftrag(), schnitt, texte, ["- naht src/gruss.py.gruss: der Gruß"]))
    _schreibe(repo, f"{STAMM}/stufe-1/{QUELLE}", test)
    return schnitt, texte


# --- was die Vorlage ändert -----------------------------------------------------------------------------------------

def test_aenderung_zeigt_den_unterschied_und_uebergeht_kommentare(git_repo):
    schnitt, texte = _plan(git_repo)
    diff = planer.aenderung(git_repo, schnitt, texte, 1)
    assert '-    return "Hallo " + name' in diff and '+    return "Hallo " + name + "!"' in diff, diff
    assert planer._umfang(diff).startswith("src/gruss.py, ") and "neu" in planer._umfang(diff)
    gleich = ["x\n\n```python\ndef gruss(name):\n    # anders beschrieben\n    return \"Hallo \" + name\n```"]
    assert planer.aenderung(git_repo, schnitt, gleich, 1) == "", "Kommentar und Docstring ändern das Programm nicht"


@pytest.mark.parametrize("datei, alt, neu, anders", [
    ("a.css", "#kopf { color: red; }\n", "#kopf { color: blue; }\n", True),
    ("a.css", "/* a */\np { }\n", "/* b */\np { }\n", False),
    ("a.dart", "// a\nint x = 1;\n", "/// b\nint  x = 1;\n", False),
    ("a.sh", "# a\necho 1\n", "# b\necho 2\n", True),
    ("a.py", "x = (1,\n", "x = (2,\n", True)])
def test_der_kern_je_sprache(datei, alt, neu, anders):
    assert (planer._kern(alt, datei) != planer._kern(neu, datei)) is anders


# --- der Testschreiber, einmal neu ----------------------------------------------------------------------------------

def _testschreiber(monkeypatch, repo, *fassungen, code=6):
    """abnahme_lokal, die je Fassung pruefen fragt und die erste schreibt, die gilt; sonst Code code."""
    rufe = []

    def lokal(wurzel, plan, stufe, zusatz="", pruefen=None, **rest):
        fehler = ["keine"]
        for text in fassungen:
            fehler = pruefen(text)
            rufe.append((zusatz, fehler))
            if not fehler:
                _schreibe(repo, f"{STAMM}/stufe-{stufe}/{QUELLE}", text)
                return {"code": 0, "geschrieben": [QUELLE], "fehler": []}
        rufe.append((zusatz, fehler))
        return {"code": code, "geschrieben": [], "fehler": fehler}
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", lokal)
    return rufe


def test_ein_blinder_test_wird_einmal_mit_dem_unterschied_neu_geschrieben(git_repo, monkeypatch):
    schnitt, texte = _plan(git_repo)
    rufe = _testschreiber(monkeypatch, git_repo, BLIND, SIEHT)
    a = _auftrag()
    code, satz = planer.test_zur_aenderung(git_repo, a, schnitt, texte, schnitt[0])
    assert code == 0 and "sah ihre Änderung erst nicht und ist neu geschrieben" in satz
    assert "DEIN TEST SIEHT DIE ÄNDERUNG NICHT" in rufe[0][0] and '+    return "Hallo " + name + "!"' in rufe[0][0]
    assert "startswith" in rufe[0][0], "der alte Test liegt daneben"
    assert rufe[0][1] == [planer.OHNE_GRUEN] and rufe[1][1] == []
    assert (git_repo / STAMM / "stufe-1" / QUELLE).read_text(encoding="utf-8") == SIEHT
    assert planer.ueberfluessig_halt(git_repo, a, schnitt, texte) is None, "die Stufe wird gebaut"


def test_ein_test_der_die_aenderung_sieht_kostet_keine_frage(git_repo, monkeypatch):
    schnitt, texte = _plan(git_repo, test=SIEHT)
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", lambda *a, **k: pytest.fail("nicht nötig"))
    assert planer.test_zur_aenderung(git_repo, _auftrag(), schnitt, texte, schnitt[0]) == (0, "")


def test_steht_das_verhalten_schon_fragt_niemand(git_repo, monkeypatch):
    schnitt, texte = _plan(git_repo, vorlage="x\n\n```python\ndef gruss(name):\n    return \"Hallo \" + name\n```")
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", lambda *a, **k: pytest.fail("nicht nötig"))
    a = _auftrag()
    assert planer.test_zur_aenderung(git_repo, a, schnitt, texte, schnitt[0]) == (0, "")
    code, meldung = planer.ueberfluessig_halt(git_repo, a, schnitt, texte)
    assert code == 7 and "Stufe 1 bringt nichts Neues" in meldung, "wie bisher (Kit-BL-448)"


def test_findet_er_keinen_bleibt_der_alte_und_der_halt_sagt_was_kein_test_sieht(git_repo, monkeypatch):
    schnitt, texte = _plan(git_repo)
    _testschreiber(monkeypatch, git_repo, BLIND, BLIND)
    a = _auftrag()
    assert planer.test_zur_aenderung(git_repo, a, schnitt, texte, schnitt[0]) == (0, "")
    assert (git_repo / STAMM / "stufe-1" / QUELLE).read_text(encoding="utf-8") == BLIND
    code, meldung = planer.ueberfluessig_halt(git_repo, a, schnitt, texte)
    assert code == 7 and "Stufe 1: Kein Test sieht, was ihre Vorlage ändert (src/gruss.py, " in meldung, meldung
    assert "bringt nichts Neues" not in meldung and "erfüllt ist der Auftrag damit nicht" in meldung


def test_ein_abbruch_laesst_den_alten_test_stehen(git_repo, monkeypatch):
    schnitt, texte = _plan(git_repo)
    _testschreiber(monkeypatch, git_repo, code=4)
    code, satz = planer.test_zur_aenderung(git_repo, _auftrag(), schnitt, texte, schnitt[0])
    assert code == 4 and "Testschreiber Code 4" in satz
    assert (git_repo / STAMM / "stufe-1" / QUELLE).read_text(encoding="utf-8") == BLIND


@pytest.mark.parametrize("sprache, wort", [("flutter", "a.lage("), ("js", "liest er dessen Datei als Text"),
                                           ("php", "liest er dessen Datei als Text")])
def test_je_sprache_steht_womit_man_es_sieht(sprache, wort):
    assert wort in planer.SICHTBAR[sprache]


def test_dieselbe_frage_kostet_nur_einen_lauf(git_repo, monkeypatch):
    schnitt, texte = _plan(git_repo)
    laeufe = []
    monkeypatch.setattr(planer.selbstpruefung, "gruen", lambda *a, **k: laeufe.append(a) or (True, ""))
    for _ in range(3):
        assert planer.stufe_ueberfluessig(git_repo, PLAN, schnitt, texte, 1)
    assert len(laeufe) == 1
    _schreibe(git_repo, f"{STAMM}/stufe-1/{QUELLE}", SIEHT)
    planer.stufe_ueberfluessig(git_repo, PLAN, schnitt, texte, 1)
    assert len(laeufe) == 2, "ein anderer Test ist eine andere Frage"


def test_eine_entfallene_stufe_nennt_was_nicht_gebaut_wird():
    satz = planer.ungesehen_satz({3: "src/a.dart, 5 Zeilen neu, 2 weg"})
    assert "Stufe 3 (src/a.dart, 5 Zeilen neu, 2 weg)" in satz and "nicht gebaut" in satz
    assert satz in planer.entfallen_annahme([3], {3: "src/a.dart, 5 Zeilen neu, 2 weg"})
    assert planer.ungesehen_satz(None) == "" and "Kit-BL-690" not in planer.entfallen_annahme([2])


# --- stand sagt es dem Berater --------------------------------------------------------------------------------------

def _halt(repo, monkeypatch, meldung, wann=None):
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(repo / "notizen"))
    zeit = (wann or datetime.now().astimezone() + timedelta(seconds=5)).isoformat(timespec="seconds")
    _schreibe(repo, "notizen/protokoll.jsonl", json.dumps(
        {"zeit": zeit, "art": "plan", "quelle": PLAN, "ergebnis": "offen", "exit": 7, "grund": meldung}) + "\n")
    if not (repo / ".gitignore").exists():
        _schreibe(repo, ".gitignore", "/notizen/\n")
        _git(repo, "add", ".gitignore")
        _git(repo, "commit", "-qm", "chore: Notizen")
    monkeypatch.chdir(repo)


def test_stand_haelt_den_auftrag_nicht_fuer_erfuellt(git_repo, monkeypatch, capsys):
    schnitt, texte = _plan(git_repo)
    _code, meldung = planer.ueberfluessig_halt(git_repo, _auftrag(), schnitt, texte)
    _halt(git_repo, monkeypatch, meldung)
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert "Stufe 1: Ihre Vorlage ändert src/gruss.py, " in aus and "kein Test sieht es; gebaut ist es nicht" in aus, aus
    assert "steht das Verhalten schon" not in aus and "hinfällig" not in aus, aus
    assert "Schritt 2: Was der Auftrag verlangt, ist noch nicht gebaut" in aus, aus
    assert f"werkbank.py verwerfen {PLAN}" in aus and "den man messen kann" in aus, aus
    assert f"verwerfen {AUFTRAG}" not in aus, "den Auftrag nimmt er nicht zurück"


def test_nach_dem_verwerfen_steht_die_zeile_da_und_erst_ein_geaenderter_auftrag_laesst_den_hinweis_fallen(
        git_repo, monkeypatch, capsys):
    schnitt, texte = _plan(git_repo)
    _code, meldung = planer.ueberfluessig_halt(git_repo, _auftrag(), schnitt, texte)
    _halt(git_repo, monkeypatch, meldung)
    (git_repo / PLAN).unlink()
    (git_repo / STAMM / "stufe-1" / QUELLE).unlink()
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert "Vorher: Der letzte Lauf von plan hielt, weil kein Test sieht" in aus, aus
    assert aus.endswith(f"Befehl für den Menschen, wörtlich: {aushaertung.befehl_plan(PLAN)}\n"), aus
    # der Auftrag, eine Stunde später geändert: nichts hält mehr auf
    _schreibe(git_repo, AUFTRAG, (git_repo / AUFTRAG).read_text(encoding="utf-8") + "- Der Gruß endet mit „!“.\n")
    monkeypatch.setenv("GIT_COMMITTER_DATE", (datetime.now().astimezone() + timedelta(hours=1)).isoformat())
    _git(git_repo, "add", AUFTRAG)
    _git(git_repo, "commit", "-qm", "docs(auftrag): messbar")
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert "Vorher: Der letzte Lauf" not in aus and "Schritt 2: Auftrag committen" in aus, aus


def test_ein_halt_des_vorigen_auftrags_zaehlt_nicht(git_repo, monkeypatch, capsys):
    schnitt, texte = _plan(git_repo)
    _code, meldung = planer.ueberfluessig_halt(git_repo, _auftrag(), schnitt, texte)
    _halt(git_repo, monkeypatch, meldung, datetime.now().astimezone() - timedelta(hours=1))
    assert stand.nichts_neues(git_repo, PLAN, stand._angelegt_um(git_repo, AUFTRAG)) == (0, None, False, "")


# --- die Lage in Flutter --------------------------------------------------------------------------------------------

def test_die_bruecke_und_der_testschreiber_kennen_die_lage():
    ordner = stand.Path(planer.__file__).parent
    bruecke = (ordner / "flutter" / "flutterbruecke.py").read_text(encoding="utf-8")
    assert "def lage(self, was, bei=None, nr=None, haken=False)" in bruecke
    assert "case 'lage'" in (ordner / "flutter" / "flutterbruecke_app.dart").read_text(encoding="utf-8")
    assert "a.lage(" in (ordner / "wissen" / "flutter" / "tests.md").read_text(encoding="utf-8")
    assert "a.lage(" in (ordner / "wissen" / "flutter" / "oberflaeche.md").read_text(encoding="utf-8")
    assert "prüft er sie mit a.lage(…)" in (ordner / "abnahmetest.py").read_text(encoding="utf-8")


def test_das_briefing_sagt_dass_die_arbeit_noch_aussteht():
    datei = Path(__file__).resolve().parents[3] / "bootstrap" / "consultant.md"
    if not datei.is_file():
        pytest.skip("nur im Repo des Kits")
    text = " ".join(datei.read_text(encoding="utf-8").split())
    assert "dass kein Test sieht, was eine Vorlage ändert, ist die Arbeit nötig und noch nicht getan" in text
    assert "Du nimmst den Auftrag nie zurück und nennst ihn nie erledigt." in text
    assert "dass Tests schon vor der Kaskade rot sind, liegt es nicht am Auftrag" in text
