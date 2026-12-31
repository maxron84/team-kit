"""BL-791 (Skizze H, Welle S126): Eine Stufe, die nach der Stufe davor schon steht, hält die Kaskade nicht mehr an.

WAS PASSIERT IST (2026-12-31, an einer Kopie des Feldprojekts, mit dem Hausmodell)
    Die Kaskade war geplant, Stufe 1 und 2 gebaut. Stufe 2 brachte eine Funktion, Stufe 3 sollte sie am Ende derselben
    Datei aufrufen. Das Modell schrieb die zwei Zeilen von Stufe 3 beim Bau der Stufe 2 gleich mit, genau wie im Plan.
    Damit war der Test der Stufe 3 grün, bevor sie an der Reihe war. bau lehnte sie ab („Abnahmetests ohne Änderung
    grün“), der Lauf hielt mit Exit 47 an, und `stand` riet zu einem neuen Plan, obwohl alles stimmte.

GEPRÜFT
    Steht die Vorlage der Stufe schon im Code, trägt bau nur noch ihren Test ein und macht weiter. Steht dasselbe
    anders geschrieben da, setzt das Kit den Code aus dem Plan ein, und die ganze Suite entscheidet. In beiden Fällen
    läuft kein Modell, und die Quittung des Loops nimmt den Commit an. Ein Test, der nichts prüft, wird weiter
    abgelehnt, ebenso ein Plan von Hand und ein Fund von Frank; der Baum bleibt dann, wie er war.
"""
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import bau
import bausteine
import planer
import stand
import wege
from attrappe_server import Attrappe, stueck

WURZEL = Path(bau.__file__).resolve().parent
PLAN = "plans/team-kaskade-2-knopf.md"
STAMM = PLAN[:-3]
PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
ALT = "def anfang():\n    return 'oben'\n\n\nSTAND = anfang()\n"
# Stufe 1 bringt die Funktion, Stufe 2 benutzt sie
VORLAGE_1 = "def ende():\n    return 'unten'\n"
VORLAGE_2 = "def wohin(gerollt):\n    # ganz oben gibt es nichts zu tun\n    return ende() if gerollt else anfang()\n"
TEST_1 = "from seite import ende\n\n\ndef test_ende():\n    assert ende() == 'unten'\n"
TEST_2 = ("from seite import wohin\n\n\ndef test_wohin():\n    assert wohin(True) == 'unten'\n"
          "    assert wohin(False) == 'oben'\n")
PRUEFT_NICHTS = "def test_immer():\n    assert True\n"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _schreibe(repo, name, text):
    pfad = Path(repo) / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_bytes(text.encode("utf-8"))


def _commit(repo, nachricht):
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", nachricht)


def _stufe(nr, titel, datei, namen=()):
    return {"nr": nr, "titel": titel, "datei": datei, "neu": False, "funktionen": list(namen), "inhalt": titel}


def _projekt(repo, monkeypatch, *, seite="src/seite.py", alt=ALT, vorlagen=(VORLAGE_1, VORLAGE_2), sprache="python",
             test_2=TEST_2, nach_stufe_1=None, von_hand=False):
    """Ein Plan des Kits mit zwei Stufen an einer Datei; Stufe 1 ist gebaut, und die Datei steht danach, wie
    nach_stufe_1 sagt (ohne Angabe wie im Plan)."""
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(Path(repo).parent / "notizen"))
    monkeypatch.chdir(repo)
    _schreibe(repo, "pyproject.toml", PYPROJECT)
    _schreibe(repo, seite, alt)
    _schreibe(repo, "tests/test_alt.py", "def test_alt():\n    assert True\n")
    zaun = {"python": "python", "js": "css"}[sprache]
    schnitt = [_stufe(1, "Das Ende", seite, ["ende"]), _stufe(2, "Der Weg dorthin", seite, ["wohin"])]
    texte = [f"**Umsetzung:** Text {i}.\n\n```{zaun}\n{v}```" for i, v in enumerate(vorlagen, 1)]
    a = {"plan": PLAN, "pfad": f"{STAMM}/auftrag.md", "rumpf": "## Lage\n\n- Probe.\n", "sprache": wege.SPRACHEN[sprache],
         "kopf": {"Plan": "Kaskade 2 — Knopf", "Typ": "Bau", "Auftrag": "Ein Weg nach unten", "Vorbild": "keins"}}
    plan = planer.plan_text(a, schnitt, texte, ["- naht src/seite.py.ende: liefert unten"])
    if von_hand:
        plan = plan.replace("Geschrieben von werkbank.py plan mit", "Geschrieben von Hand, nicht mit")
    _schreibe(repo, PLAN, plan)
    _schreibe(repo, f"{STAMM}/stufe-1/tests/test_k2_stufe1.py", TEST_1)
    _schreibe(repo, f"{STAMM}/stufe-2/tests/test_k2_stufe2.py", test_2)
    _commit(repo, "docs(plan): Kaskade 2")
    fertig = planer.stand_vor(repo, schnitt, texte, 2)[seite]
    _schreibe(repo, seite, nach_stufe_1(fertig) if nach_stufe_1 else fertig)
    if sprache == "python":
        _schreibe(repo, "tests/test_k2_stufe1.py", TEST_1)
    _commit(repo, "feat(stufe1): Das Ende")
    return planer.stand_vor(repo, schnitt, texte, 3)[seite]


def _letzte_zeile(repo):
    return json.loads((Path(repo).parent / "notizen/protokoll.jsonl").read_text(encoding="utf-8").splitlines()[-1])


def _geaendert(repo):
    return sorted(_git(repo, "show", "--format=", "--name-only", "HEAD").split())


def _kein_modell(monkeypatch):
    def nein(*args, **kwargs):
        raise AssertionError("ein Modell lief")
    monkeypatch.setattr(bau.lmsteuerung, "Sitzung", nein)


def _gleich_mit(text):
    """Die Datei nach Stufe 1, in die das Modell die Funktion der Stufe 2 gleich mitschrieb."""
    return text.replace("STAND =", f"{VORLAGE_2}\n\nSTAND =")


def test_was_die_stufe_davor_schon_mitbrachte_wird_ohne_modell_quittiert(git_repo, monkeypatch, capsys):
    """Der Fall an der Kopie: Die Datei steht nach Stufe 1 schon da wie nach Stufe 2."""
    _projekt(git_repo, monkeypatch, nach_stufe_1=_gleich_mit)
    _kein_modell(monkeypatch)
    vorher = (git_repo / "src/seite.py").read_bytes()
    assert bau.baue_stufe(PLAN, 2) == 0
    aus = capsys.readouterr().out
    assert "Stufe 2 steht schon: nur ihr Test kommt dazu" in aus
    assert "Ergebnis: Stufe 2 stand schon, ohne Modell gebaut" in aus and "Weiter: nächste Stufe" in aus
    assert (git_repo / "src/seite.py").read_bytes() == vorher
    assert _geaendert(git_repo) == ["tests/test_k2_stufe2.py"]
    nachricht = _git(git_repo, "log", "-1", "--format=%B")
    assert nachricht.startswith("feat(stufe2): Der Weg dorthin\n") and bau.SCHON_DA in nachricht
    assert f"Werkbank-Plan: {PLAN}, Stufe 2" in nachricht and "Werkbank-Versuche: 0 von" in nachricht
    zeile = _letzte_zeile(git_repo)
    assert (zeile["ergebnis"], zeile["exit"], zeile["modell"], zeile["grund"]) == ("ok", 0, None, bau.SCHON_DA)
    assert not bausteine.unsauber(git_repo)


def test_dasselbe_in_anderen_worten_ersetzt_das_kit_durch_den_code_aus_dem_plan(git_repo, monkeypatch, capsys):
    anders = "def wohin(gerollt):\n    ziel = anfang()\n    if gerollt:\n        ziel = ende()\n    return ziel\n"
    soll = _projekt(git_repo, monkeypatch, nach_stufe_1=lambda t: t.replace("STAND =", f"{anders}\n\nSTAND ="))
    _kein_modell(monkeypatch)
    assert bau.baue_stufe(PLAN, 2) == 0
    assert "das Kit setzt den Code aus dem Plan ein" in capsys.readouterr().out
    text = (git_repo / "src/seite.py").read_text(encoding="utf-8")
    assert "return ende() if gerollt else anfang()" in text and "ziel" not in text
    assert text.count("def wohin") == 1 and set(planer._kern(text, "x.py")) == set(planer._kern(soll, "x.py"))
    assert _geaendert(git_repo) == ["src/seite.py", "tests/test_k2_stufe2.py"]
    assert bau.EINGESETZT in _git(git_repo, "log", "-1", "--format=%B")
    assert not bausteine.unsauber(git_repo)


def test_eine_ganze_datei_wie_der_stil_einer_seite(git_repo, monkeypatch):
    """Seite, Stil und das Skript, das die Seite startet, stehen im Plan als Ganzes; dort geschah es."""
    grund = "body {\n  margin: 0;\n}\n"
    eins, zwei = grund + "\n#oben {\n  position: fixed;\n}\n", grund + "\n#oben {\n  position: fixed;\n  right: 1rem;\n}\n"
    test = ("from pathlib import Path\n\n\ndef test_rechts():\n    assert 'right:' in "
            "Path('src/stil.css').read_text(encoding='utf-8')\n")
    args = dict(seite="src/stil.css", alt=grund, vorlagen=(eins, zwei), sprache="js", test_2=test)
    _projekt(git_repo, monkeypatch, **args, nach_stufe_1=lambda t: zwei.replace("1rem", "16px"))
    _kein_modell(monkeypatch)
    assert bau.baue_stufe(PLAN, 2) == 0
    assert (git_repo / "src/stil.css").read_text(encoding="utf-8") == zwei
    assert _geaendert(git_repo) == ["src/stil.css", "tests/test_k2_stufe2.py"]


def test_zeilenenden_bleiben_wie_sie_sind(git_repo, monkeypatch):
    def windows(t):
        return t.replace("STAND =", "def wohin(gerollt):\n    return 'unten' if gerollt else 'oben'\n\n\nSTAND =").replace(
            "\n", "\r\n")
    _projekt(git_repo, monkeypatch, nach_stufe_1=windows)
    _kein_modell(monkeypatch)
    assert bau.baue_stufe(PLAN, 2) == 0
    roh = (git_repo / "src/seite.py").read_bytes()
    assert b"return ende() if gerollt" in roh and roh.count(b"\n") == roh.count(b"\r\n")


ABLEHNEN = {
    # der Test prüft nichts, und der Code des Plans bräche etwas anderes: So ist die Stufe nicht gebaut
    "vorlage_bricht_etwas": dict(test_2=PRUEFT_NICHTS, vorlagen=(VORLAGE_1, "def ende():\n    return 'weg'\n")),
    "plan_von_hand": dict(test_2=PRUEFT_NICHTS, von_hand=True),
    # Fehlt der Maschine etwas, überspringen sich die Tests: Das belegt nichts
    "test_uebersprungen": dict(test_2="import pytest\n\n\ndef test_ohne_browser():\n    pytest.skip('kein Browser')\n"),
    "vorlage_nicht_einsetzbar": dict(test_2=PRUEFT_NICHTS, vorlagen=(VORLAGE_1, "print('etwas anderes')\n")),
}


@pytest.mark.parametrize("fall", sorted(ABLEHNEN))
def test_sonst_lehnt_bau_ab_wie_bisher(git_repo, monkeypatch, capsys, fall):
    _projekt(git_repo, monkeypatch, **ABLEHNEN[fall])
    _kein_modell(monkeypatch)
    vorher, kopf = bausteine.zustand(git_repo), _git(git_repo, "rev-parse", "HEAD")
    assert bau.baue_stufe(PLAN, 2) == 3
    assert "Abnahmetests ohne Änderung grün" in capsys.readouterr().err
    assert (bausteine.zustand(git_repo), _git(git_repo, "rev-parse", "HEAD")) == (vorher, kopf)
    assert not (git_repo / "tests/test_k2_stufe2.py").exists()
    assert _letzte_zeile(git_repo)["ergebnis"] == "abgelehnt"
    assert stand.bau_abgelehnt(git_repo, PLAN) == 2  # stand sagt es wie bisher (Kit-BL-449)


@pytest.mark.parametrize("neu, code", [("assert ende() == 'unten'", 0), ("assert ende() == 'mitte'", 3)])
def test_ein_alter_test_in_neuer_fassung_muss_mit_gruen_sein(git_repo, monkeypatch, neu, code):
    """Nennt der Auftrag einen alten Test, bringt die Stufe ihn in der Fassung des Plans mit (Kit-BL-453)."""
    _projekt(git_repo, monkeypatch, nach_stufe_1=_gleich_mit)
    plan = (git_repo / PLAN).read_text(encoding="utf-8")
    zeile = "abnahme: tests/test_k2_stufe2.py\n"
    assert plan.count(zeile) == 1
    _schreibe(git_repo, PLAN, plan.replace(zeile, f"{zeile}bestand: tests/test_alt.py\n"))
    fassung = f"from seite import ende\n\n\ndef test_alt():\n    {neu}\n"
    _schreibe(git_repo, f"{STAMM}/stufe-2/tests/test_alt.py", fassung)
    _commit(git_repo, "docs(plan): alter Test")
    _kein_modell(monkeypatch)
    assert bau.baue_stufe(PLAN, 2) == code
    assert ((git_repo / "tests/test_alt.py").read_text(encoding="utf-8") == fassung) is (code == 0)
    assert not bausteine.unsauber(git_repo)


def test_ein_fund_von_frank_geht_weiter_an_axel(git_repo, monkeypatch):
    """Franks Plan trägt höchstens Beispiele, keine Vorlage: Ist sein Test ohne Fix grün, urteilt Axel (K29)."""
    _projekt(git_repo, monkeypatch, test_2=PRUEFT_NICHTS)
    frank = f"{bau.kitpfade.frank_ordner()}/hm-7.md"
    _schreibe(git_repo, frank, (git_repo / PLAN).read_text(encoding="utf-8"))
    auftrag = bau.bauauftrag.lies(git_repo, PLAN, 2)
    assert bau._nach_der_vorlage(git_repo, auftrag)
    auftrag.plan = frank
    assert bau._nach_der_vorlage(git_repo, auftrag) is None


def test_trocken_zeigt_wie_bisher_dass_es_nichts_zu_fragen_gibt(git_repo, monkeypatch, capsys):
    _projekt(git_repo, monkeypatch, nach_stufe_1=_gleich_mit)
    kopf = _git(git_repo, "rev-parse", "HEAD")
    assert bau.baue_stufe(PLAN, 2, trocken=True) == 3
    assert "Abnahmetests ohne Änderung grün" in capsys.readouterr().err
    assert _git(git_repo, "rev-parse", "HEAD") == kopf and not bausteine.unsauber(git_repo)


def _programmstufe():
    pfad = WURZEL.parent / "tools" / "programmstufe.py"
    spec = importlib.util.spec_from_file_location("programmstufe_s126", pfad)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def test_der_loop_quittiert_die_stufe_und_stand_zaehlt_sie(git_repo, monkeypatch, capsys):
    """Ohne Modell, aber mit dem Programm des Loops, wie an der Kopie: Exit 0 statt 47."""
    _projekt(git_repo, monkeypatch, nach_stufe_1=_gleich_mit)
    ps = _programmstufe()
    log = git_repo.parent / "ralph.json"
    befehl = f'"{sys.executable}" "{WURZEL / "werkbank.py"}" bau "{{plan}}" "{{stufe}}"'
    umgebung = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    strom = [stueck({"content": "nichts"}), stueck({}, finish="stop"), b"data: [DONE]\n\n"]
    with Attrappe("eigen", stuecke=strom) as a:
        umgebung["WERKBANK_URL"] = a.url
        assert ps.fahren(PLAN, 2, befehl, str(log), 120, umgebung=umgebung) == 0, capsys.readouterr()
        assert a.anfragen == []
    ergebnis = json.loads(log.read_text(encoding="utf-8"))
    assert ergebnis["team_programm"]["quittiert"] is True
    assert ps.eintragszeile(2, ergebnis["team_programm"]["commits"], "lokal", None).startswith("- Stufe 2 (lokal gebaut")
    assert stand.abschluss.gebaute_stufen(git_repo, PLAN) == 2
    assert stand.bau_abgelehnt(git_repo, PLAN) is None
