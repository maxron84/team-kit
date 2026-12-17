"""Welle S47 (Kit-BL-496 bis Kit-BL-500): Was die Läufe von Kaskade 10 in `Feld K` zeigten.

WAS DER OWNER SAGTE (2026-12-17)
    „Habe jetzt abgebrochen, war sehr unbefriedigend.“

WAS DIE LÄUFE ZEIGTEN
    Von 21:44 am Vorabend bis 11:50 lief plan fünfmal (26, 18, 29, 31 und 37 Minuten), und kein Plan blieb. Jeder Lauf
    schnitt neu und hielt an einer anderen Stelle: die Selbstprüfung von Stufe 1 rot (ein & im Ersatz von
    ${wert//muster/ersatz}, im Halt nur „FAILED … - ...“), zweimal vorhandene Tests rot, erst nach dem Abnahmetest
    ihrer Stufe und je Lauf eine Stufe, einmal ein Abnahmetest dreimal kein Python (Grund: „Syntax“). Eine der Vorlagen
    ließ eine zweite Meldung auf stderr durch, die ein alter Test zu Recht nicht zuließ; der Berater nannte den Test
    trotzdem als geändert.

GEPRÜFT
    BL-496: plan prüft die vorhandenen Tests aller Stufen gleich nach dem Plan, vor dem ersten Abnahmetest; eine
        Vorlage, die einen Test rot macht, den der Auftrag nicht nennt, bekommt eine Runde; was rot bleibt, nennt ein
        Halt für alle Stufen auf einmal. BL-497: Ein Halt sagt, woran ein Test rot ist. BL-498: Ein Test, der kein
        Python ist, kommt mit Grund und Zeile zurück. BL-499: die Karte zu den Fallen in Bash. BL-500: wann ein Test als
        geändert gilt, im Halt und im Briefing.
"""
import json
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

import abnahmetest
import lmrest
import lmsteuerung
import planer
import wissen

WURZEL = Path(__file__).resolve().parents[3]
Z = "`" * 3
S = chr(0x2014)
AUF, ZU = chr(0x201E), chr(0x201C)
PLAN = "plans/team-kaskade-10-x.md"
KOPF = "**Plan:** Kaskade 10 — X\n**Typ:** Bau\n**Auftrag:** Neu.\n**Vorbild:** keins\n---\n\n"
TEXT_ALT = "def gruss():\n    return 'alt'\n\n\ndef rest():\n    return 1\n"
TEST_ALT = ("import sys\nfrom pathlib import Path\n\nsys.path.insert(0, str(Path(__file__).resolve().parents[1] / "
            "'src'))\nimport text  # noqa: E402\n\n\ndef test_gruss():\n    assert text.gruss() == 'alt'\n\n\n"
            "def test_rest():\n    assert text.rest() == 1\n")
GRUSS_NEU = f"**Umsetzung:** der neue Gruß.\n\n{Z}python\ndef gruss():\n    return 'neu'\n{Z}\n"
GRUSS_BLEIBT = f"**Umsetzung:** der Gruß bleibt, dazu neu.\n\n{Z}python\ndef neu():\n    return 'neu'\n{Z}\n"
REST_NEU = f"**Umsetzung:** der neue Rest.\n\n{Z}python\ndef rest():\n    return 2\n{Z}\n"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _schreibe(repo, name, inhalt):
    pfad = Path(repo) / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(inhalt, encoding="utf-8")


class _Sitzung:
    def __init__(self, url=None, **_):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, schluessel):
        return 0.0


@pytest.fixture
def modell(monkeypatch):
    """Die Antworten des Modells der Reihe nach; jede Anfrage steht in anfragen."""
    m = SimpleNamespace(antworten=[], anfragen=[])

    def auftrag(url, modell_name, text, max_tokens=0, denkstufe=""):
        m.anfragen.append(text)
        return SimpleNamespace(text=m.antworten.pop(0), prompt_token=1, ausgabe_token=1, denk_token=0,
                               einlesen_s=0.0, erzeugen_s=0.0)

    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    return m


def _stufe(nr, titel, funktionen):
    return {"nr": nr, "titel": titel, "datei": "src/text.py", "neu": False, "funktionen": funktionen,
            "inhalt": f"{titel}."}


def _projekt(repo, nennt=""):
    """Ein Projekt mit src/text.py und seinem Test; der Auftrag nennt nennt als geänderte Datei, wenn nennt."""
    _schreibe(repo, "src/text.py", TEXT_ALT)
    _schreibe(repo, "tests/test_text.py", TEST_ALT)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "stand")
    rumpf = "## Lage\n\n- Neu." + (f"\n- Geänderte Datei: {nennt}" if nennt else "") + "\n"
    return {"plan": PLAN, "pfad": "plans/team-kaskade-10-x/auftrag.md", "text": KOPF + rumpf, "rumpf": rumpf,
            "sprache": planer.PY, "dateien": [],
            "kopf": {"Plan": "Kaskade 10 — X", "Typ": "Bau", "Auftrag": "Neu.", "Vorbild": "keins"}}


def _vorab(repo, a, schnitt, texte):
    (Path(repo) / "plans").mkdir(exist_ok=True)
    (Path(repo) / PLAN).write_text(planer.plan_text(a, schnitt, texte, ["naht: text.gruss: x."]), encoding="utf-8")
    return planer.bestand_vorab(repo, a, "http://x", Path(repo) / "notizen", schnitt, texte, ["naht: text.gruss: x."])


def _protokoll(repo):
    pfad = Path(repo) / "notizen" / "protokoll.jsonl"
    return [json.loads(z) for z in pfad.read_text(encoding="utf-8").splitlines()] if pfad.is_file() else []


# --- BL-496: die vorhandenen Tests aller Stufen gleich nach dem Plan ---------------------------------------------

def test_eine_vorlage_die_einen_alten_test_rot_macht_bekommt_eine_runde(git_repo, modell):
    a = _projekt(git_repo)
    schnitt, texte = [_stufe(1, "Gruß", ["gruss"])], [GRUSS_NEU]
    modell.antworten = [GRUSS_BLEIBT]
    assert _vorab(git_repo, a, schnitt, texte) == (0, "")
    assert [x.strip() for x in texte] == [GRUSS_BLEIBT.strip()], "die Runde ersetzt die Vorlage"
    assert "def neu():" in (git_repo / PLAN).read_text(encoding="utf-8"), "der Plan steht neu da"
    anfrage, = modell.anfragen
    assert anfrage.startswith(planer.VORLAGE) and "tests/test_text.py::test_gruss" in anfrage
    assert "Was sie prüfen, gilt weiter." in anfrage and "assert 'neu' == 'alt'" in anfrage, anfrage[-1500:]
    assert [z["quelle"] for z in _protokoll(git_repo)] == [f"{PLAN}#vorab-1"]


def test_die_runde_verliert_keinen_text_aus_der_schnittstelle(git_repo, modell):
    a = _projekt(git_repo)
    a["rumpf"] = a["rumpf"] + "\n## Schnittstelle\n\n- Der neue Gruß ist „Hallo Welt“.\n"
    a["text"] = KOPF + a["rumpf"]
    hallo = GRUSS_NEU.replace("'neu'", "'Hallo Welt'")
    ohne = GRUSS_BLEIBT
    mit = GRUSS_BLEIBT.replace("return 'neu'", "return 'Hallo Welt'")
    modell.antworten = [ohne, mit]
    texte = [hallo]
    assert _vorab(git_repo, a, [_stufe(1, "Gruß", ["gruss"])], texte) == (0, "")
    assert "return 'Hallo Welt'" in texte[0] and "def neu():" in texte[0]
    assert len(modell.anfragen) == 2
    assert "Text aus der Schnittstelle fehlt Zeichen für Zeichen: „Hallo Welt“" in modell.anfragen[1]


def test_bleibt_er_rot_haelt_plan_vor_dem_ersten_abnahmetest_mit_allen_stufen(git_repo, modell):
    a = _projekt(git_repo)
    schnitt = [_stufe(1, "Gruß", ["gruss"]), _stufe(2, "Rest", ["rest"])]
    texte = [GRUSS_NEU, REST_NEU]
    modell.antworten = [GRUSS_NEU, REST_NEU]
    code, satz = _vorab(git_repo, a, schnitt, texte)
    assert code == 7 and len(modell.anfragen) == 2, "eine Runde je Stufe, nicht mehr"
    assert "tests/test_text.py::test_gruss" in modell.anfragen[0] and "test_rest" not in modell.anfragen[0]
    assert "tests/test_text.py::test_rest" in modell.anfragen[1]
    fehler = modell.anfragen[1].split("=== FEHLER ===")[1]
    assert "test_gruss" not in fehler and "'neu' == 'alt'" not in fehler, (
        "den Fall, den schon Stufe 1 rot macht, legt Stufe 2 nicht noch einmal vor, auch nicht in der Ausgabe")
    assert "assert 2 == 1" in fehler
    assert satz.startswith("Die Vorlagen machen vorhandene Tests rot, die der Auftrag nicht nennt, auch nach einer "
                           "Runde je Stufe: Stufe 1 (Gruß): tests/test_text.py::test_gruss " + S + " woran: E "), satz
    assert "; Stufe 2 (Rest): tests/test_text.py::test_rest " + S + " woran: E " in satz, satz
    assert "assert 2 == 1" in satz and "Geänderte Datei: tests/test_text.py" in satz
    assert satz.count("'neu' == 'alt'") == 1, "je Stufe nur ihre Fälle"
    assert satz.endswith(f"erst werkbank.py verwerfen {PLAN} (Kit-BL-496)") and planer.GEAENDERT in satz


def test_ein_test_den_der_auftrag_nennt_bekommt_keine_runde(git_repo, modell):
    a = _projekt(git_repo, nennt="tests/test_text.py")
    assert _vorab(git_repo, a, [_stufe(1, "Gruß", ["gruss"])], [GRUSS_NEU]) == (0, "")
    assert modell.anfragen == [], "anpassen tut ihn bestand_pruefen, wie bisher"


def test_gruene_vorlagen_kosten_keine_anfrage(git_repo, modell):
    a = _projekt(git_repo)
    assert _vorab(git_repo, a, [_stufe(1, "Gruß", ["neu"])], [GRUSS_BLEIBT]) == (0, "")
    assert modell.anfragen == [] and _protokoll(git_repo) == []


# Der ganze Lauf: der Halt kommt vor dem ersten Abnahmetest
PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
ORT = "plans/team-kaskade-20-x/auftrag.md"
AUFTRAG = ("# Auftrag\n\n**Plan:** Kaskade 20 " + S + " X\n**Typ:** Bau\n**Auftrag:** BL-9\n**Vorbild:** keins\n\n"
           f"---\n\n## Schnittstelle\n\nf liefert {AUF}neu{ZU}.\n")
SCHNITT = f"## Stufe 1 {S} Eins\naendern: src/eins.py\nfunktion: f\ninhalt: f.\n"
FOKUS = f"{Z}fokus\nnaht: eins.f: liefert neu.\n{Z}\n"
VORLAGE_NEU = f'**Umsetzung:** neu.\n\n{Z}python\ndef f():\n    return "neu"\n{Z}\n'


@pytest.fixture
def projekt(tmp_path, monkeypatch):
    wurzel = tmp_path / "projekt"
    (wurzel / "plans" / "team-kaskade-20-x").mkdir(parents=True)
    (wurzel / ORT).write_text(AUFTRAG, encoding="utf-8")
    _schreibe(wurzel, "src/eins.py", 'def f():\n    return "alt"\n')
    _schreibe(wurzel, "tests/test_eins.py", 'from eins import f\n\n\ndef test_f():\n    assert f() == "alt"\n')
    (wurzel / "pyproject.toml").write_text(PYPROJECT, encoding="utf-8")
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path / "notizen"))
    p = SimpleNamespace(wurzel=wurzel, notizen=tmp_path / "notizen", anfragen=[], abnahmen=[])

    def auftrag(url, modell_name, text, max_tokens=0, denkstufe=""):
        p.anfragen.append(text)
        if text.startswith(planer.SCHNITT):
            antwort = SCHNITT
        elif text.startswith(planer.VORLAGE):
            antwort = VORLAGE_NEU
        elif text.startswith(planer.FOKUS):
            antwort = FOKUS
        else:
            raise AssertionError(text[:80])
        return SimpleNamespace(text=antwort, prompt_token=1, ausgabe_token=1, denk_token=0, einlesen_s=0.0,
                               erzeugen_s=0.0)

    def abnahme_lokal(w, plan, stufe, **weiter):
        p.abnahmen.append(stufe)
        raise AssertionError("der Abnahmetest kommt erst nach den vorhandenen Tests")

    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", abnahme_lokal)
    return p


def test_der_lauf_haelt_vor_dem_ersten_abnahmetest_und_sichert_den_entwurf(projekt):
    code, meldung = planer.lauf(projekt.wurzel, ORT)
    assert code == 7 and projekt.abnahmen == [], meldung
    assert meldung.startswith("Plan geschrieben: plans/team-kaskade-20-x.md; Die Vorlagen machen vorhandene Tests "
                              "rot, die der Auftrag nicht nennt, auch nach einer Runde je Stufe: Stufe 1 (Eins): "
                              "tests/test_eins.py::test_f"), meldung
    vorab = [t for t in projekt.anfragen if "=== FEHLER ===" in t and "tests/test_eins.py::test_f" in t]
    assert len(vorab) == 1, "eine Runde für die Vorlage, vor dem Halt"
    entwurf, = (projekt.notizen / "plan").glob("team-kaskade-20-x-*.md")
    assert "Halt: Plan geschrieben" in entwurf.read_text(encoding="utf-8")


# --- BL-497: woran ein Test rot ist ------------------------------------------------------------------------------

GEKUERZT = ("____ test_adresse ____\ntests/test_k10_stufe1.py:40: in test_adresse\n    assert zeilen == erwartet\n"
            "E   AssertionError: assert ['T\\thttps://e.org/?a=1%26b=2'] == ['T\\thttps://e.org/?a=1&b=2']\nE     \n"
            "E     At index 0 diff: 'T\\thttps://e.org/?a=1%26b=2' != 'T\\thttps://e.org/?a=1&b=2'\n"
            "=========================== short test summary info ============================\n"
            "FAILED tests/test_k10_stufe1.py::test_adresse - ...\n1 failed in 0.21s\n")


def test_rot_nach_den_runden_sagt_woran_wenn_pytest_die_zeile_kuerzt(tmp_path, monkeypatch):
    monkeypatch.setattr(planer, "pruefe_stufe", lambda *a, **k: (False, GEKUERZT, "def test_adresse(): pass\n"))
    schnitt = [{"nr": 1, "titel": "Adresse", "datei": "src/a.sh", "neu": False, "funktionen": ["adresse"]}]
    a = {"plan": PLAN, "rumpf": "R", "text": "T", "dateien": [], "sprache": planer.PY}
    code, grund = planer.selbst(tmp_path, a, "http://x", tmp_path / "notizen", schnitt, ["x"], [], schnitt[0], {1: 0})
    assert code == 6 and grund == (
        "rot nach den Runden: FAILED tests/test_k10_stufe1.py::test_adresse - ...; woran: E AssertionError: assert "
        "['T\\thttps://e.org/?a=1%26b=2'] == ['T\\thttps://e.org/?a=1&b=2'] | E At index 0 diff: "
        "'T\\thttps://e.org/?a=1%26b=2' != 'T\\thttps://e.org/?a=1&b=2'"), grund


def test_ganze_zeilen_bleiben_wie_bisher():
    assert planer._woran("FAILED tests/t.py::test_a - assert 1 == 2\n") == ""
    assert planer._woran("E   assert 1 == 2\nE   \nE     +  where 1 = f()\n") == "E assert 1 == 2 | E + where 1 = f()"


def test_der_halt_von_bestand_pruefen_sagt_woran(git_repo, modell):
    a = _projekt(git_repo)
    s = _stufe(1, "Gruß", ["gruss"])
    code, satz = planer.bestand_pruefen(git_repo, a, "http://x", git_repo / "notizen", [s], [GRUSS_NEU], s, {})
    assert code == 7 and modell.anfragen == []
    assert "Die Vorlage macht vorhandene Tests rot: tests/test_text.py::test_gruss. Woran: E " in satz, satz
    assert "assert 'neu' == 'alt'" in satz and planer.GEAENDERT in satz and satz.endswith("(Kit-BL-453)")


# --- BL-498: Syntax mit Grund und Zeile -------------------------------------------------------------------------

def test_ein_test_der_kein_python_ist_kommt_mit_grund_und_zeile_zurueck(monkeypatch):
    anfragen = []

    def auftrag(url, modell_name, text, max_tokens=0, denkstufe=""):
        anfragen.append(text)
        return SimpleNamespace(text=f'{Z}python\ndef test_a():\n    skript = f"{{x"\n    assert skript\n{Z}',
                               prompt_token=1, ausgabe_token=1, denk_token=0, einlesen_s=0.0, erzeugen_s=0.0)

    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    erg = abnahmetest.test_schreiben("http://x", planer.MODELL, "Schreib den Test.")
    grund = "Syntax: f-string: expecting '}', Zeile 2: skript = f\"{x\""
    assert erg["text"] is None and erg["fehler"] == [grund] and len(anfragen) == 3, erg
    assert f"=== FEHLER ===\n{grund}" in anfragen[1]
    assert abnahmetest.testfehler('def test_a(:\n    assert 1\n') == ["Syntax"], "testfehler bleibt, wie er war"


# --- BL-499: die Karte zu den Fallen in Bash ----------------------------------------------------------------------

def test_die_karte_nennt_das_und_im_ersatz():
    text = wissen.lesen("bash", next(k for k in wissen.index("bash") if k.datei == "fallen.md"))
    assert "Im Ersatz von `${wert//muster/ersatz}` steht `&` für den Treffer (Bash 5.2)" in text
    assert 'printf \'%s\\n\' "${wert//%26/\\&}"' in text
    gewaehlt = wissen.auswahl("bash", "", "## Stufe 1 — Adresse dekodieren\ninhalt: dekodiert %26.\n",
                              titel="Adresse dekodieren")
    assert "fallen.md" in [k.datei for k, _ in gewaehlt]


def test_die_karte_hat_recht():
    ersetzt = subprocess.run(["bash", "-c", 'w="a%26b"; amp="&"; printf "%s %s %s" "${w//%26/\\&}" '
                              '"${w//%26/"&"}" "${w//%26/$amp}"'], capture_output=True, text=True, check=True)
    assert ersetzt.stdout == "a&b a&b a%26b", "so verhält sich Bash 5.2; die Karte sagt es"


# --- BL-500: wann ein Test als geändert gilt -----------------------------------------------------------------------

def test_das_briefing_sagt_es():
    pfad = WURZEL / "bootstrap" / "consultant.md"
    if not pfad.is_file():
        pytest.skip("Briefing liegt hier nicht (Installation des Projekts)")
    text = " ".join(pfad.read_text(encoding="utf-8").split())
    assert ("Mit Absicht heißt: Die Schnittstelle verlangt genau die Änderung, die der Fall prüft.") in text
    assert ("Eine Testdatei nennst du dann nur als `Geänderte Datei`, wenn die Schnittstelle des Auftrags genau die "
            "Änderung verlangt, die ihr roter Fall prüft") in text
    assert ("Sonst gilt, was der Test prüft, weiter, auch wenn die Änderung klein aussieht (etwa eine Meldung mehr auf "
            "stderr): Du schreibst in die Schnittstelle einen Satz, was bleibt, nennst die Testdatei nicht") in text
