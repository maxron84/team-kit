"""BL-813 und BL-820 (Skizze H, Welle S134): Fällt nach dem Auftrag eine Datei weg, löscht das Kit sie selbst.

WAS DAS FELD ZEIGTE (`Feld Q`, 2027-01-02)
    Ein neues Aussehen, und der Auftrag sagte: „Die Dateien … und … fallen weg.“ Im Schnitt gab es dafür keine Form. Das
    Modell schrieb in zwei Läufen aendern: mit „Die Datei wird entfernt“ und als Vorlage einen Kommentar: Gelöscht hätte
    das nichts, und jeder alte Test zu den Dateien wäre geblieben oder rot geworden.

GEPRÜFT
    Der Schnitt kennt weg:, auch in der Form, in der das Modell es schrieb, und der Auftrag selbst zählt mit. Der Plan
    bekommt am Ende eine Stufe, die bau ohne Modell baut: Sie löscht die Dateien, nimmt einen Ladebefehl mit, den niemand
    mehr braucht, und die alten Testfälle, die nur sie prüften. Was noch jemand braucht, bleibt liegen, und der Plan sagt
    es. Ein alter Fall, der nur von etwas handelt, das es nirgends mehr gibt, darf entfallen; die anderen bleiben. Einen
    import, den nach einer Stufe niemand mehr braucht, nimmt das Kit mit (BL-829): Das Modell schreibt nur ganze Funktionen
    und konnte ihn nicht entfernen, und ruff lehnte den Code ab.
"""
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

import abnahmetest
import bau
import bauauftrag
import bausteine
import handabnahme
import lmrest
import lmsteuerung
import planer
import selbstpruefung
import teile
import wegfall
import wege

S, Z = chr(0x2014), "`" * 3
ORT, PLAN = "plans/team-kaskade-3-hell/auftrag.md", "plans/team-kaskade-3-hell.md"
PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
FARBEN = ('"""Die Farben der Werkstatt."""\n\n\ndef dunkel():\n    return "#101010"\n\n\n'
          "def naechste(farbe):\n    return farbe\n")
SEITE = ('"""Die Seite."""\nimport farben\n\n\ndef zeige(name):\n    return f"{name} auf {farben.dunkel()}"\n\n\n'
         'def fuss():\n    return "Speiche"\n')
SEITE_OHNE = SEITE.replace("import farben\n", "").replace("{farben.dunkel()}", "hell")
TEST_FARBEN = ('import farben\n\n\ndef test_dunkel():\n    assert farben.dunkel() == "#101010"\n\n\n'
               'def test_naechste():\n    assert farben.naechste("rot") == "rot"\n')
TEST_SEITE = ('import farben\nimport seite\n\n\ndef test_zeige():\n    assert seite.zeige("Rad") == "Rad auf #101010"\n\n\n'
              'def test_farbe():\n    assert farben.dunkel().startswith("#")\n\n\ndef test_fuss():\n'
              '    assert seite.fuss() == "Speiche"\n')
AUFTRAG = (f"**Plan:** Kaskade 3 {S} Hell\n**Typ:** Bau\n**Auftrag:** Die Seite ist immer hell.\n**Vorbild:** keins\n\n---\n\n"
           "## Lage\n\n- Geänderte Datei: `tests/test_seite.py`\n\n## Schnittstelle\n\n- `zeige(name)` in `src/seite.py` nennt "
           "immer hell. Die Datei `src/farben.py` fällt weg.\n")
SCHNITT = (f"## Stufe 1 {S} Immer hell\naendern: src/seite.py\nfunktion: zeige\ninhalt: zeige nennt hell statt der Farbe.\n\n"
           f"## Stufe 2 {S} Farben weg\nweg: src/farben.py\ninhalt: Die Datei fällt weg.\n")
VORLAGE = f'**Umsetzung:** hell.\n\n{Z}python\ndef zeige(name):\n    return f"{{name}} auf hell"\n{Z}\n'
TEST_1 = 'import seite\n\n\ndef test_hell():\n    assert seite.zeige("Rad") == "Rad auf hell"\n'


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
    """Das Modell: je Art der Anfrage die Antworten der Reihe nach, die letzte immer wieder; fragen sind (Art, Text)."""
    m = SimpleNamespace(antworten={"schnitt": [SCHNITT], "vorlage": [VORLAGE], "test": [f"{Z}python\n{TEST_1}{Z}\n"],
                                   "fokus": [f"{Z}fokus\nnaht: seite.zeige: nennt hell.\n{Z}\n"], "ok": ["OK"]}, fragen=[])
    anfang = [("schnitt", planer.SCHNITT), ("vorlage", planer.VORLAGE), ("fokus", planer.FOKUS), ("alt", planer.BESTAND),
              ("test", abnahmetest.AUFTRAG_TEST), ("ok", abnahmetest.AUFTRAG_GEGENLESER), ("bau", bauauftrag.AUFTRAG)]

    def auftrag(url, name, text, **_):
        art = next(a for a, vorn in anfang if text.startswith(vorn[:60]))
        m.fragen.append((art, text))
        antworten = m.antworten[art]
        antwort = antworten.pop(0) if len(antworten) > 1 else antworten[0]
        return lmrest.Ergebnis(text=antwort, prompt_token=1, ausgabe_token=1, denk_token=0, einlesen_s=0.0, erzeugen_s=0.0,
                               stopgrund="stop", modell=name)
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    monkeypatch.setenv("WERKBANK_ZUGLEICH", "1")
    monkeypatch.delenv("WERKBANK_OPENROUTER", raising=False)
    return m


@pytest.fixture
def projekt(git_repo, monkeypatch):
    monkeypatch.chdir(git_repo)
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(git_repo.parent / "notizen"))
    for name, text in {"pyproject.toml": PYPROJECT, "src/seite.py": SEITE, "src/farben.py": FARBEN, ORT: AUFTRAG,
                       "tests/test_farben.py": TEST_FARBEN, "tests/test_seite.py": TEST_SEITE}.items():
        _schreibe(git_repo, name, text)
    _commit(git_repo, "stand")
    return git_repo


ANGEPASST = TEST_SEITE.replace('"Rad auf #101010"', '"Rad auf hell"')


def _geplant(projekt, modell, soll=0):
    modell.antworten["alt"] = [f"{Z}python\n{ANGEPASST}{Z}\n"]
    code, meldung = planer.lauf(projekt, ORT)
    assert code == soll, meldung
    return meldung


def test_plan_und_bau_loeschen_die_datei_mit_ihren_tests(projekt, modell, capsys):
    """Der ganze Weg: zwei Stufen im Schnitt, eine davon baut das Modell, die andere löscht das Kit."""
    meldung = _geplant(projekt, modell)
    assert "2 Stufen" in meldung and "Stufe 2 löscht, was wegfällt: src/farben.py, und 3 alte Testfälle" in meldung
    assert sorted(art for art, _ in modell.fragen) == ["alt", "fokus", "ok", "schnitt", "test", "vorlage"]
    plan = (projekt / PLAN).read_text(encoding="utf-8")
    assert "**Stufen:** 1–2\n" in plan and "RALPH_CAP=2\n" in plan
    zaun = plan.split(f"## Stufe 2 {S} Was wegfällt\n")[1].split(f"{Z}bauauftrag\n")[1].split(Z)[0]
    assert zaun == ("weg: src/farben.py\nweg: tests/test_farben.py\nabnahme: tests/test_k3_stufe2.py\n"
                    "bestand: tests/test_seite.py\n")
    assert "\nbewusst: Stufe 2 löscht, was wegfällt: src/farben.py" in plan and "(Kit-BL-813).\n" in plan
    _commit(projekt, "docs(plan): Kaskade 3")
    assert planer.aushaertung.fehler_plan(projekt, PLAN) == planer.aushaertung.fehler_schnitt(projekt, PLAN) == []
    # Stufe 1 mit dem Modell, Stufe 2 ohne
    modell.antworten["bau"] = ['datei: src/seite.py\n<<<<<<< SEARCH\n    return f"{name} auf {farben.dunkel()}"\n=======\n'
                               '    return f"{name} auf hell"\n>>>>>>> REPLACE\n']
    assert bau.baue_stufe(PLAN, 1) == 0, capsys.readouterr()
    modell.fragen.clear()
    assert bau.baue_stufe(PLAN, 2) == 0 and modell.fragen == [], capsys.readouterr()
    aus = capsys.readouterr().out
    assert "> Stufe 2: Das Kit löscht 2 Dateien" in aus and "Ergebnis: Stufe 2 ohne Modell gebaut, Commit" in aus
    assert (projekt / "src/seite.py").read_text(encoding="utf-8") == SEITE_OHNE
    assert not (projekt / "src/farben.py").exists() and not (projekt / "tests/test_farben.py").exists()
    alt = (projekt / "tests/test_seite.py").read_text(encoding="utf-8")
    assert "farben" not in alt and "def test_fuss" in alt and '"Rad auf hell"' in alt
    nachricht = _git(projekt, "log", "-1", "--format=%B")
    assert nachricht.startswith("feat(stufe2): Was wegfällt\n") and f"Werkbank-Plan: {PLAN}, Stufe 2" in nachricht
    assert not bausteine.unsauber(projekt)


def test_vergisst_es_der_schnitt_gilt_der_auftrag(projekt, modell):
    """Der Auftrag nennt die Datei, das Modell nicht. Ein alter Fall, der auch ohne sie grün ist, bleibt."""
    _schreibe(projekt, "tests/test_rest.py", "from pathlib import Path\n\n\ndef test_kein_ordner():\n"
              "    assert not Path('src/farben.py').is_dir()\n\n\ndef test_text():\n    assert Path('src/farben.py').read_text()\n")
    _commit(projekt, "rest")
    modell.antworten["schnitt"] = [SCHNITT.split("## Stufe 2")[0]]
    assert "Stufe 2 löscht, was wegfällt: src/farben.py, und 4 alte Testfälle" in _geplant(projekt, modell)
    rest = (projekt / PLAN[:-3] / "stufe-2/tests/test_rest.py").read_text(encoding="utf-8")
    assert "def test_kein_ordner" in rest and "def test_text" not in rest


def test_was_erst_danach_rot_wird_passt_er_auch_an(projekt, modell):
    """test_a.py lädt die Datei, pytest bricht beim Einsammeln ab; dass auch test_b.py sie braucht, zeigt erst der nächste
    Lauf. Beide prüfen auch die Seite, also passt der Testschreiber sie an."""
    a_alt = "import farben\nimport seite\n\n\ndef test_a():\n    assert farben.dunkel() and seite.fuss() == 'Speiche'\n"
    b_alt = ("from pathlib import Path\n\nimport seite\n\n\ndef test_b():\n"
             "    assert Path('src/farben.py').read_text() and seite.fuss() == 'Speiche'\n")
    _schreibe(projekt, "tests/test_a.py", a_alt)
    _schreibe(projekt, "tests/test_b.py", b_alt)
    _commit(projekt, "mehr")
    a_neu = "import seite\n\n\ndef test_a():\n    assert seite.fuss() == 'Speiche'\n"
    b_neu = "from pathlib import Path\n\nimport seite\n\n\ndef test_b():\n    assert seite.fuss() == 'Speiche'\n"
    modell.antworten["alt"] = [f"{Z}python\n{text}{Z}\n" for text in (ANGEPASST, a_neu, b_neu)]
    code, meldung = planer.lauf(projekt, ORT)
    assert code == 0 and "Stufe 2 löscht, was wegfällt: src/farben.py, und 3 alte Testfälle" in meldung, meldung
    ordner = projekt / PLAN[:-3] / "stufe-2/tests"
    assert sorted(p.name for p in ordner.iterdir()) == ["test_a.py", "test_b.py", "test_k3_stufe2.py", "test_seite.py"]
    assert (ordner / "test_a.py").read_text(encoding="utf-8") == a_neu
    assert (ordner / "test_b.py").read_text(encoding="utf-8") == b_neu
    assert [art for art, _ in modell.fragen].count("alt") == 3


def test_der_ordner_des_codes_bleibt(tmp_path):
    (tmp_path / "src/alt/rest").mkdir(parents=True)
    wegfall.leere_ordner(tmp_path, ["src/alt/rest/a.py", "src/b.py"])
    assert [p.name for p in tmp_path.rglob("*")] == ["src"]


def test_was_noch_jemand_braucht_bleibt_liegen(projekt, modell):
    """Die Seite nennt weiter die Farbe: Der Plan ist fertig, löscht aber nichts und sagt, warum."""
    modell.antworten["vorlage"] = [VORLAGE.replace("auf hell", "auf {farben.naechste('hell')}")]
    meldung = _geplant(projekt, modell)
    assert "1 Stufen" in meldung and "src/farben.py bleibt liegen, siehe Annahmen im Plan (Kit-BL-813)" in meldung
    plan = (projekt / PLAN).read_text(encoding="utf-8")
    assert "- src/farben.py bleibt liegen, obwohl es wegfallen sollte: src/seite.py braucht es noch (Kit-BL-813).\n" in plan
    assert "RALPH_CAP=1\n" in plan and "weg:" not in plan and "bewusst:" not in plan
    assert not (projekt / PLAN[:-3] / "stufe-2").exists()
    vorlagen = [text for art, text in modell.fragen if art == "vorlage"]
    assert len(vorlagen) == 1, "was die Datei schon lädt, ist kein Fehler der Vorlage"


def test_ein_auftrag_der_nur_loescht(projekt, modell):
    """Der Schnitt hat keine Stufe für das Modell; den Plan schreibt das Kit allein."""
    _schreibe(projekt, "src/alt.py", "def alt():\n    return 1\n")
    _schreibe(projekt, "tests/test_alt.py", "import alt\n\n\ndef test_alt():\n    assert alt.alt() == 1\n")
    _schreibe(projekt, ORT, AUFTRAG.split("## Schnittstelle")[0] + "## Schnittstelle\n\n- Die Datei `src/alt.py` entfällt.\n")
    _commit(projekt, "mehr")
    modell.antworten["schnitt"] = [f"## Stufe 1 {S} Weg damit\nweg: src/alt.py\ninhalt: Die Datei entfällt.\n"]
    code, meldung = planer.lauf(projekt, ORT)
    assert code == 0 and "1 Stufe. Stufe 1 löscht, was wegfällt: src/alt.py, und 1 alten Testfall, der nur das prüfte" in meldung
    assert [art for art, _ in modell.fragen] == ["schnitt"]
    _commit(projekt, "docs(plan): Kaskade 3")
    assert planer.aushaertung.fehler_plan(projekt, PLAN) == [] and planer.aushaertung.naht_pruefen(projekt, PLAN) == []
    assert bau.baue_stufe(PLAN, 1) == 0
    assert sorted(p.name for p in (projekt / "src").glob("*.py")) == ["farben.py", "seite.py"]
    assert sorted(p.name for p in (projekt / "tests").glob("*.py")) == ["test_farben.py", "test_k3_stufe1.py", "test_seite.py"]


def test_nur_loeschen_und_jemand_braucht_es_noch(projekt, modell):
    _schreibe(projekt, ORT, AUFTRAG.replace("nennt immer hell", "bleibt"))
    _commit(projekt, "mehr")
    modell.antworten["schnitt"] = [f"## Stufe 1 {S} Weg damit\nweg: src/farben.py\ninhalt: Die Datei fällt weg.\n"]
    code, meldung = planer.lauf(projekt, ORT)
    assert code == 7 and "src/farben.py bleibt liegen, obwohl es wegfallen sollte: src/seite.py braucht es noch" in meldung
    assert not (projekt / PLAN).exists() and not (projekt / PLAN[:-3] / "stufe-1").exists()


# --- Der Schnitt --------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("text, soll", [
    ("Die Dateien `src/a.py` und `src/b.py` fallen weg; der Rest bleibt.", ["src/a.py", "src/b.py"]),
    ("Die Datei `src/a.py` entfällt.", ["src/a.py"]),
    ("Das Modul `src/a.py` wird ganz gelöscht.", ["src/a.py"]),
    ("- `src/a.py`, `src/b.py` fallen ersatzlos weg.", ["src/a.py", "src/b.py"]),
    ("Die beiden Dateien `src/b.py` sowie `src/a.py` werden entfernt.", ["src/b.py", "src/a.py"]),
    ("Der Knopf in der Datei `src/a.py` fällt weg.", []),
    ("Die Funktion `x` in `src/a.py` fällt weg.", []),
    ("In `src/a.py` fällt der Knopf weg.", []),
    ("Die Datei `src/a.py` fällt nicht weg.", []),
    ("Die Datei `src/a.py` wird nicht gelöscht.", []),
    ("Die Datei `src/a.py` wird beim Beenden gelöscht.", []),
    ("Die Datei `src/fehlt.py` fällt weg.", []),
    ("Die Datei `tests/test_a.py` fällt weg.", [])])
def test_welche_dateien_der_auftrag_selbst_wegfallen_laesst(tmp_path, text, soll):
    for name in ("src/a.py", "src/b.py", "tests/test_a.py"):
        _schreibe(tmp_path, name, "")
    assert wegfall.aus_auftrag(f"## Schnittstelle\n\n{text}\n", tmp_path) == soll


def _schnitt(wurzel, *stufen, sprache="python", **weiter):
    for name in ("src/seite.py", "src/farben.py", "src/logik/design.js", "src/main.js"):
        _schreibe(wurzel, name, "")
    text = "\n".join(f"## Stufe {n} {S} Titel {n}\n{s}" for n, s in enumerate(stufen, 1))
    return planer.schnitt_lesen(text, wurzel, wege.SPRACHEN[sprache], **weiter)


AENDERN = "aendern: src/seite.py\nfunktion: zeige\ninhalt: wie Stufe 1.\n"


@pytest.mark.parametrize("weg", [
    "weg: src/farben.py\ninhalt: fällt weg.\n",
    "- **weg:** `src/farben.py`, `tests/test_farben.py`\n- **inhalt:** Entfällt samt Test.\n",
    "aendern: src/farben.py\ninhalt: Die Datei wird vollständig entfernt; niemand lädt sie mehr.\n",
    "aendern: src/farben.py\nfunktion: -\ninhalt: Die Datei `src/farben.py` wird entfernt, alle Funktionen gehen mit.\n",
    "aendern: src/farben.py\ninhalt: Löscht die ganze Datei.\n"])
def test_was_wegfaellt_ist_keine_stufe_fuer_das_modell(tmp_path, weg):
    schnitt = _schnitt(tmp_path, weg, AENDERN)
    assert [(s["nr"], s["datei"]) for s in schnitt] == [(1, "src/seite.py")] and schnitt.weg == ["src/farben.py"]
    assert planer.schnitt_text(schnitt).endswith(
        "\nDanach löscht das Kit selbst: src/farben.py. Die Zeile, die sie in einer alten Datei nur lädt (etwa import, "
        "require oder source), nimmt es dabei auch heraus. Kein neuer Code lädt, nutzt oder nennt sie noch.\n")


def test_was_der_auftrag_nennt_zaehlt_auch_wenn_der_schnitt_es_umbaut(tmp_path):
    umbau = "aendern: src/farben.py\nfunktion: dunkel\ninhalt: liefert nichts mehr.\n"
    schnitt = _schnitt(tmp_path, umbau, AENDERN, weg=["src/farben.py"])
    assert [s["datei"] for s in schnitt] == ["src/seite.py"] and schnitt.weg == ["src/farben.py"]


@pytest.mark.parametrize("inhalt", ["Die Datei liest die Farben nicht mehr, der Schalter wird entfernt.",
                                    "Die Datei wird um den Schalter gekürzt und der Rest entfernt.",
                                    "zeige ruft farben nicht mehr; der import wird entfernt."])
def test_ein_umbau_ist_keine_loeschung(tmp_path, inhalt):
    schnitt = _schnitt(tmp_path, f"aendern: src/seite.py\nfunktion: zeige\ninhalt: {inhalt}\n")
    assert [s["datei"] for s in schnitt] == ["src/seite.py"] and schnitt.weg == []
    assert planer.schnitt_text(schnitt).endswith(f"inhalt: {inhalt}\n"), "ohne weg: bleibt der Text, wie er war"


@pytest.mark.parametrize("weg, grund", [
    ("weg: src/gibtesnicht.py", "Stufe 2: weg: src/gibtesnicht.py, die Datei gibt es nicht"),
    ("weg: src/logik", "Stufe 2: weg: src/logik ist ein Ordner, nenn jede Datei darin"),
    ("weg: doku/alt.md", "Stufe 2: weg: doku/alt.md liegt nicht unter src/"),
    ("weg: ja", "Stufe 2: genau eine Zeile neu: oder aendern:, gefunden 0")])
def test_was_nicht_wegfallen_kann(tmp_path, weg, grund):
    with pytest.raises(planer.NichtInForm) as fehler:
        _schnitt(tmp_path, AENDERN, f"{weg}\ninhalt: fällt weg.\n")
    assert grund in str(fehler.value)


def test_ein_pfad_allein_meint_was_der_auftrag_wegfallen_laesst(tmp_path):
    """So schrieb es das Hausmodell in einem von 36 Schnitten: nur der Pfad, ohne weg: davor."""
    allein = "- `src/farben.py`\ninhalt: Die Farben werden gelöscht.\n"
    schnitt = _schnitt(tmp_path, AENDERN, allein, weg=["src/farben.py"])
    assert [s["datei"] for s in schnitt] == ["src/seite.py"] and schnitt.weg == ["src/farben.py"]
    with pytest.raises(planer.NichtInForm) as fehler:
        _schnitt(tmp_path, AENDERN, allein)
    assert str(fehler.value) == ("Stufe 2: genau eine Zeile neu: oder aendern:, gefunden 0; vor src/farben.py fehlt neu:, "
                                 "aendern: oder weg:")
    stufe, = _schnitt(tmp_path, f"src/farben.py\n{AENDERN}")  # steht die Zeile da, stört der Pfad nicht
    assert stufe["datei"] == "src/seite.py" and "ohne" not in stufe


def test_neu_und_weg_zugleich_geht_nicht(tmp_path):
    with pytest.raises(planer.NichtInForm, match="Stufe 1: src/farben.py steht unter neu: und unter weg:"):
        _schnitt(tmp_path, "neu: src/farben.py\ninhalt: neue Farben.\n", "weg: src/farben.py\ninhalt: fällt weg.\n")


def test_acht_stufen_und_eine_loeschung(tmp_path):
    """Die Löschung zählt nicht zu den Stufen, die das Modell schreibt."""
    stufen = [f"neu: src/teil{n}.py\ninhalt: Teil {n}.\n" for n in range(planer.STUFEN_HOECHSTENS)]
    assert len(_schnitt(tmp_path, *stufen, "weg: src/farben.py\ninhalt: fällt weg.\n")) == planer.STUFEN_HOECHSTENS


@pytest.mark.parametrize("satz, ja", [
    ("Der Knopf fällt weg.", True), ("Den Knopf bitte weg.", True), ("Der Code dafür kann auch weg.", True),
    ("Die Mail am Ende entfällt.", True), ("Die Datei `src/a.py` wird gelöscht.", True), ("Der Wegfall der Liste", True),
    ("Wir brauchen kein dunkles Design mehr.", True), ("Den Export braucht niemand mehr.", True),
    ("Die Einkaufsliste brauchen wir nicht mehr.", True), ("Bitte ganz herausnehmen, auch den Code.", True),
    ("Das kommt raus.", True),
    ("Der Weg zum Laden steht unten.", False), ("Der Text läuft nicht mehr über den Rand.", False),
    ("Am Ende kommt die Summe heraus.", False), ("Ein Klick zeigt mehr.", False), ("Ein Knopf löscht den Eintrag.", False)])
def test_wann_der_auftrag_etwas_wegfallen_laesst(satz, ja):
    assert wegfall.gefragt(satz) is ja


@pytest.mark.parametrize("sprache", sorted(wege.SPRACHEN))
def test_die_regel_steht_nur_da_wenn_etwas_wegfaellt(tmp_path, sprache):
    (tmp_path / "src").mkdir()

    def anfrage(satz):
        return planer.anfrage_schnitt({"text": satz, "dateien": [], "sprache": wege.SPRACHEN[sprache]}, tmp_path)
    ohne, mit = anfrage("Der Knopf wird rot."), anfrage("Der Knopf fällt weg.")
    assert wegfall.REGEL not in ohne and mit.count(wegfall.REGEL) == 1
    assert mit.replace(wegfall.REGEL, "").replace("fällt weg", "wird rot") == ohne, "sonst ist die Vorgabe wie vorher"
    assert mit.index(wegfall.REGEL) < mit.index("- Höchstens ") < mit.index("=== AUFTRAG ===")


def test_in_bash_heisst_eine_zuweisung_wie_in_der_uebersicht(tmp_path):
    """Kit-BL-825: Die Übersicht nennt sie ort=; das Modell schrieb es ab, und der Schnitt war nicht in Form."""
    _schreibe(tmp_path, "src/a.sh", 'ort=x\nf() {\n    echo "$ort"\n}\n')
    assert "  ort=\n" in planer.uebersicht(tmp_path, "", *planer._s(wege.SPRACHEN["bash"]))
    stufe, = _schnitt(tmp_path, "aendern: src/a.sh\nfunktion: ort=, f()\ninhalt: Neu.", sprache="bash")
    assert stufe["funktionen"] == ["ort", "f"]


def test_eine_vorlage_laedt_nicht_was_wegfaellt(tmp_path):
    schnitt = _schnitt(tmp_path, "aendern: src/main.js\nfunktion: start\ninhalt: Start.\n",
                       "weg: src/logik/design.js\ninhalt: fällt weg.\n", sprache="js")
    text = f"x\n\n{Z}javascript\nimport {{ setze }} from \"./logik/design.js\";\nexport function start() {{\n  setze();\n}}\n{Z}"
    for _ in range(2):
        with pytest.raises(planer.NichtInForm, match="dein Code nennt src/logik/design.js; das löscht das Kit am Ende"):
            planer.nur_was_da_ist(tmp_path, schnitt, schnitt[0], text)
    planer.nur_was_da_ist(tmp_path, schnitt, schnitt[0], text)  # höchstens zweimal je Stufe


# --- Wer eine Datei noch lädt -------------------------------------------------------------------------------------

D = "src/logik/design.js"
PHP = pytest.mark.skipif(shutil.which("php") is None, reason="PHP fehlt")
LADEN = [  # Datei, Datei, die wegfällt, der Code, der Code danach (None: sie wird noch gebraucht)
    ("src/main.js", D, 'import { setze } from "./logik/design.js";\nimport { lade } from "./daten/stand.js";\nlade();\n',
     'import { lade } from "./daten/stand.js";\nlade();\n'),
    ("src/main.js", D, 'import {\n  setze as an,\n  hole,\n} from "./logik/design.js"; // Farben\nstart();\n', "start();\n"),
    ("src/main.js", D, 'import * as design from "./logik/design.js";\nstart();\n', "start();\n"),
    ("src/main.js", D, 'import "./logik/design.js";\nstart();\n', "start();\n"),
    ("src/main.js", D, 'import { setze } from "./logik/design.js";\nsetze();\n', None),
    ("src/main.js", D, 'import { setze as an } from "./logik/design.js";\nan();\n', None),
    ("src/main.js", D, 'const d = await import("./logik/design.js");\n', None),
    ("src/main.js", D, 'export { setze } from "./logik/design.js";\n', None),
    ("src/main.js", D, '// früher in logik/design.js\nstart();\n', "start();\n"),
    ("src/index.html", D, '<head>\n  <script type="module" src="logik/design.js"></script>\n</head>\n', "<head>\n</head>\n"),
    ("src/index.html", "src/stil/alt.css", '<link rel="stylesheet" href="stil/alt.css">\n<p>Rad</p>\n', "<p>Rad</p>\n"),
    ("src/index.html", "src/bild.png", '<img src="bild.png" alt="Rad">\n', None),
    ("src/stil/style.css", "src/stil/alt.css", '@import "alt.css";\nbody { margin: 0; }\n', "body { margin: 0; }\n"),
    ("src/seite.py", "src/logik/farben.py", "import os\nfrom logik.farben import dunkel\n\nos.sep\n", "import os\n\nos.sep\n"),
    ("src/seite.py", "src/logik/farben.py", "from logik import farben, teile\n\nteile.x()\n", "from logik import teile\n\nteile.x()\n"),
    ("src/seite.py", "src/logik/farben.py", "import logik.farben as f\n\nf.dunkel()\n", None),
    ("src/seite.py", "src/farben.py", "def zeige():\n    import farben\n    return 1\n", "def zeige():\n    return 1\n"),
    ("src/index.php", "src/logik/farben.php", "<?php\nrequire_once __DIR__ . '/logik/farben.php';\necho 1;\n", "<?php\necho 1;\n"),
    pytest.param("src/index.php", "src/logik/farben.php",
                 "<?php\nrequire_once __DIR__ . '/logik/farben.php';\necho dunkel();\n", None, marks=PHP),
    ("src/main.dart", "src/logik/farben.dart", "import '../src/logik/farben.dart';\nvoid main() {}\n", "void main() {}\n"),
    ("src/start.sh", "src/farben.sh", '#!/usr/bin/env bash\nsource "$(dirname "$0")/farben.sh"\necho 1\n', "#!/usr/bin/env bash\necho 1\n"),
    ("src/start.sh", "src/logik/farben.sh",
     '# shellcheck source=src/logik/teile.sh\nsource "$ort/logik/teile.sh"\n# shellcheck source=src/logik/farben.sh\n'
     'source "$ort/logik/farben.sh"\nteile\n',
     '# shellcheck source=src/logik/teile.sh\nsource "$ort/logik/teile.sh"\nteile\n'),
    ("src/start.ps1", "src/logik/Farben.ps1", '. "$PSScriptRoot/logik/Farben.ps1"\nWrite-Host 1\n', "Write-Host 1\n"),
]
INHALT = {"php": "<?php\ndeclare(strict_types=1);\n\nfunction dunkel(): string\n{\n    return '#101010';\n}\n",
          "sh": "dunkel() {\n  echo 1\n}\n", "py": FARBEN}


@pytest.mark.parametrize("datei, ziel, code, soll", LADEN)
def test_der_befehl_zum_laden_geht_mit_wenn_ihn_niemand_braucht(datei, ziel, code, soll):
    neu, noch = wegfall.lader({datei: code}, {ziel: INHALT.get(ziel.rsplit(".", 1)[1], "")})
    if soll is None:
        assert (neu, noch) == ({}, {ziel: [datei]})
    elif wegfall.nennt(datei, wegfall._kern(code, datei), ziel):
        assert (neu, noch) == ({datei: soll}, {})
    else:
        assert (neu, noch) == ({}, {}), "ein Kommentar zählt nicht und bleibt"


def test_dieselbe_endung_in_einem_anderen_ordner_ist_nicht_gemeint():
    stand = {"src/main.js": 'import { setze } from "./daten/design.js";\nsetze();\n', "src/daten/design.js": "export const setze = 1;\n"}
    assert wegfall.lader(stand, {D: "export function setze() {}\n"}) == ({}, {})


@PHP
def test_in_php_kommt_eine_funktion_auch_ueber_eine_dritte_datei():
    """index.php lädt nur kopf.php; dunkel() kam von dort aus farben.php. Steht dieselbe Funktion woanders, ist es gut."""
    stand = {"src/index.php": "<?php\nrequire_once __DIR__ . '/kopf.php';\necho dunkel();\n",
             "src/kopf.php": "<?php\nrequire_once __DIR__ . '/logik/farben.php';\n"}
    alt = {"src/logik/farben.php": INHALT["php"]}
    assert wegfall.lader(stand, alt) == ({"src/kopf.php": "<?php\n"}, {"src/logik/farben.php": ["src/index.php"]})
    stand["src/logik/neu.php"] = INHALT["php"]
    assert wegfall.lader(stand, alt) == ({"src/kopf.php": "<?php\n"}, {})


# --- Die alten Tests ----------------------------------------------------------------------------------------------

JS = ('from pathlib import Path\n\nfrom jsbruecke import im_dom, im_seite, rufe\n\nMODUL = "src/logik/design.js"\n'
      'SEITE = "src/index.html"\nWURZEL = Path(__file__).resolve().parents[1]\n\n\ndef _ruf(name):\n    return rufe(MODUL, name)\n\n\n')


@pytest.mark.parametrize("fall, ja", [
    ('    assert _ruf("hole") == "hell"\n', True),
    ('    assert rufe("src/logik/design.js", "hole")\n', True),
    ('    assert "export" in (WURZEL / "src" / "logik" / "design.js").read_text()\n', True),
    ('    assert rufe("src/logik/rad.js", "zahl") == 2\n', False),
    ('    assert _ruf("hole") == "hell" and im_seite("src/index.html").text("h1")\n', False),
    ('    """Ohne design.js geht es auch."""\n    assert 1 + 1 == 2\n', False),
    # Die Seite ist nur die Umgebung: In `Feld Q` musste das Modell solche Fälle umschreiben, und jeder Plan brauchte
    # dafür zwei oder drei Anläufe
    ('    assert im_dom("src/logik/design.js", "hole", seite="src/index.html").wert == "hell"\n', True),
    ('    assert im_dom(MODUL, "hole", seite=SEITE, speicher={"a": "b"}).wert == "hell"\n', True),
    ('    assert im_dom(MODUL, "hole", seite=SEITE).wert == im_seite(SEITE).text("h1")\n', False),
    ('    assert im_dom("src/logik/rad.js", "zahl", seite="src/index.html").wert == 2\n', False),
    ('    assert _ruf("hole") == lies("titel", seite="src/index.html")\n', False),
    ('    assert im_dom(MODUL, "hole", "src/index.html").wert == "hell"\n', False)])
def test_welche_faelle_nur_die_datei_pruefen(fall, ja):
    text = f"{JS}def test_x():\n{fall}"
    assert wegfall.nur_davon(text, [D], ["src/index.html", "src/logik/rad.js"]) == ({"test_x"} if ja else set())


def test_zwei_dateien_mit_demselben_namen():
    """In `Feld Q` hießen beide design.js; nur eine davon fällt weg."""
    text = f"{JS}def test_x():\n    assert _ruf('a')\n\n\ndef test_y():\n    assert rufe('src/daten/design.js', 'a')\n"
    assert wegfall.nur_davon(text, [D], ["src/daten/design.js"]) == {"test_x"}
    assert wegfall.nur_davon(text, [D, "src/daten/design.js"], ["src/index.html"]) == {"test_x", "test_y"}


def test_ohne_den_import_den_nur_sie_brauchten():
    ohne = wegfall.ohne_diese(TEST_SEITE, {"test_farbe"}, ["src/farben.py"])
    assert "farben" not in ohne and "import seite" in ohne and "def test_zeige" in ohne
    bleibt = wegfall.ohne_diese(TEST_SEITE, {"test_fuss"}, ["src/farben.py"])
    assert bleibt.startswith("import farben\n"), "test_farbe braucht ihn noch"


VORHER = {"src/index.html": '<button id="design-knopf" class="knopf rund" data-design="hell">Hell</button>\n<p class="rund">Rad</p>\n',
          "src/main.js": 'import { schalte } from "./logik/design.js";\ndocument.querySelector("#design-knopf");\nschalte("dunkel");\n',
          "src/logik/design.js": "export function schalte(name) {}\nconst SPEICHER = 'farbwahl';\n"}
NACHHER = {"src/index.html": '<p class="rund">Rad, auch im dunkel der Werkstatt</p>\n', "src/main.js": "start();\n"}


def test_was_danach_nirgends_mehr_steht():
    fort = wegfall.verschwunden(VORHER, NACHHER)
    assert fort == {"design-knopf", "knopf", "data-design", "hell", "schalte", "SPEICHER", "farbwahl", "design.js",
                    "./logik/design.js"} - {"./logik/design.js"}
    assert wegfall.verschwunden(VORHER, VORHER) == set()


ALT = ('from jsbruecke import im_seite\n\n\ndef _seite():\n    return im_seite("src/index.html")\n\n\n'
       'def _knopf():\n    return _seite().finde("#design-knopf")\n\n\ndef test_knopf_da():\n    assert _knopf()\n\n\n'
       'def test_knopf_rund():\n    assert "rund" in _knopf()["class"]\n\n\ndef test_rad():\n'
       '    assert _seite().text("p") == "Rad"\n')


def test_welcher_fall_von_etwas_handelt_das_es_nicht_mehr_gibt():
    fort = wegfall.verschwunden(VORHER, NACHHER)
    assert wegfall.handelt_davon(ALT, "test_knopf_rund", fort) == ["design-knopf"]
    assert wegfall.handelt_davon(ALT, "test_rad", fort) == wegfall.handelt_davon(ALT, "test_gibtesnicht", fort) == []


def _lesen(monkeypatch, neu, faelle=("test_knopf_da", "test_knopf_rund"), fort=frozenset({"design-knopf"})):
    monkeypatch.setattr(planer.selbstpruefung, "tests_gruen", lambda *a, **k: (True, "3 passed"))
    monkeypatch.setattr(planer, "_stumm", lambda wurzel, bis, datei, alt, text, namen, angepasst: [
        n for n in namen if f"def {n}(" not in text])
    return planer.bestand_lesen(f"{Z}python\n{neu}{Z}\n", Path("."), [], "tests/test_k1.py", ALT, list(faelle), {}, fort=fort)


OHNE_KNOPF = ('from jsbruecke import im_seite\n\n\ndef _seite():\n    return im_seite("src/index.html")\n\n\n'
              'def test_rad():\n    assert _seite().text("p") == "Rad"\n')


def test_ein_fall_darf_entfallen_mit_seinem_helfer(monkeypatch):
    assert _lesen(monkeypatch, OHNE_KNOPF) == OHNE_KNOPF
    a = {}
    planer.ausgelassen(a, "tests/test_k1.py", ALT, OHNE_KNOPF)
    planer.ausgelassen(a, "tests/test_k2.py", ALT, ALT)
    assert a == {"ausgelassen": {"tests/test_k1.py": ["test_knopf_da", "test_knopf_rund"]}}
    assert wegfall.annahmen(a) == ("- 2 alte Testfälle entfallen, weil es nirgends mehr gibt, was sie prüften: "
                                   "tests/test_k1.py (test_knopf_da, test_knopf_rund) (Kit-BL-820).\n")
    assert wegfall.bewusst(a) == ["bewusst: 2 alte Testfälle entfallen, weil es nirgends mehr gibt, was sie prüften: "
                                  "tests/test_k1.py (2)"]


@pytest.mark.parametrize("neu, faelle, fort, grund", [
    (OHNE_KNOPF, ("test_knopf_da", "test_knopf_rund"), frozenset(), "jeder Fall bleibt mit seinem Namen"),
    (OHNE_KNOPF, ("test_knopf_da",), frozenset({"design-knopf"}), "jeder Fall bleibt mit seinem Namen (weg: test_knopf_rund;"),
    (OHNE_KNOPF.split("def test_rad")[0], ("test_knopf_da", "test_knopf_rund", "test_rad"), frozenset({"design-knopf"}),
     "mindestens ein Fall bleibt in der Datei"),
    (ALT.split("def test_rad")[0], ("test_knopf_da", "test_rad"), frozenset({"design-knopf"}), "(weg: test_rad; neu: nichts)"),
    (ALT.replace('def _seite():\n    return im_seite("src/index.html")\n\n\n', ""), ("test_knopf_da",),
     frozenset({"design-knopf"}), "(weg: _seite; neu: nichts)")])
def test_und_kein_anderer(monkeypatch, neu, faelle, fort, grund):
    with pytest.raises(planer.NichtInForm) as fehler:
        _lesen(monkeypatch, neu, faelle, fort)
    assert grund in str(fehler.value)


NUR_KNOPF = ALT.split("def test_rad")[0].rstrip() + "\n"
FEHLT = ('from jsbruecke import im_seite\n\n\ndef test_der_knopf_ist_weg():\n'
         '    assert im_seite("src/index.html").alle("#design-knopf") == []\n')


@pytest.mark.parametrize("alt, neu, heute_gruen, grund", [
    (NUR_KNOPF, FEHLT, False, None),
    (NUR_KNOPF, FEHLT, True, "test_der_knopf_ist_weg ist schon mit dem Code von heute grün"),
    (NUR_KNOPF, FEHLT + "\n\ndef test_mehr():\n    assert True\n", False, "neu: test_der_knopf_ist_weg, test_mehr"),
    (ALT, FEHLT + "\n\ndef test_rad():" + ALT.split("def test_rad():")[1], False, "neu: test_der_knopf_ist_weg")],
    ids=["einer für alle", "sagt nichts", "zwei neue", "ein alter bleibt"])
def test_an_die_stelle_aller_tritt_ein_neuer(monkeypatch, alt, neu, heute_gruen, grund):
    """Handeln alle Fälle einer Datei von etwas, das wegfällt, gab das Modell dem einen, der bleibt, in drei von drei
    Proben einen Namen, der passt, und der Plan wies ihn jedes Mal ab."""
    gefahren = []

    def tests_gruen(wurzel, stufen, tests, dateien, ganz=False):
        gefahren.append((len(stufen), tests))
        return bool(stufen) or heute_gruen, "1 passed"
    monkeypatch.setattr(planer.selbstpruefung, "tests_gruen", tests_gruen)
    monkeypatch.setattr(planer, "_stumm", lambda *a: [])

    def lesen():
        return planer.bestand_lesen(f"{Z}python\n{neu}{Z}\n", Path("."), ["Stufe"], "tests/test_k1.py", alt,
                                    ["test_knopf_da", "test_knopf_rund"], {}, fort=frozenset({"design-knopf"}))
    if grund is None:
        assert lesen() == neu
        assert gefahren == [(1, ["tests/test_k1.py"]), (0, ["tests/test_k1.py::test_der_knopf_ist_weg"])]
        return
    with pytest.raises(planer.NichtInForm) as fehler:
        lesen()
    assert grund in str(fehler.value)


IMPORT = "from jsbruecke import im_seite\n"


@pytest.mark.parametrize("vorher, nachher, darf", [
    (IMPORT, "import re\n" + IMPORT, True),
    (IMPORT, "", True),
    (IMPORT, IMPORT + "\nSEITE = 1\n", False),
    ("def test_rad", 'print("x")\n\n\ndef test_rad', False)])
def test_ausser_den_roten_faellen_darf_nur_ein_import_anders_sein(monkeypatch, vorher, nachher, darf):
    neu = ALT.replace(vorher, nachher)
    if darf:  # braucht den alten import noch jemand, sind die Tests gleich rot
        assert _lesen(monkeypatch, neu) == neu
        return
    with pytest.raises(planer.NichtInForm, match="bleibt jede Zeile, nur ein import darf neu sein oder wegfallen"):
        _lesen(monkeypatch, neu)


def test_die_anfrage_sagt_es_nur_wenn_ein_roter_fall_davon_handelt():
    a = {"rumpf": "## Lage\n", "sprache": wege.SPRACHEN["js"]}
    s = {"nr": 1, "titel": "Seite", "datei": "src/index.html", "neu": False, "funktionen": [], "inhalt": "x"}

    def anfrage(faelle, **weiter):
        return planer.anfrage_bestand(a, [s], ["x"], s, "tests/test_k1.py", ALT, faelle, "rot", **weiter)
    fort = {"design-knopf", "schalte"}
    mit = anfrage(["test_rad", "test_knopf_da"], fort=fort)
    assert planer.BESTAND_FORT.format(namen="design-knopf") in mit
    assert anfrage(["test_rad"], fort=fort) == anfrage(["test_rad"]) and "darf entfallen" not in anfrage(["test_knopf_da"])


LEISTE = '\n\ndef leiste():\n    return ["hell", "nacht"]\n'
ALT_LEISTE = ('import seite\n\n\ndef _schalter(name):\n    return name in seite.leiste()\n\n\ndef test_nacht():\n'
              '    assert _schalter("nacht")\n\n\ndef test_hell():\n    assert seite.leiste()[0] == "hell"\n')


def test_im_plan_entfaellt_ein_fall_zu_etwas_das_es_nicht_mehr_gibt(projekt, modell):
    """Den Schalter für die Nacht gibt es danach nirgends mehr: Der Testschreiber darf den Fall weglassen, und der Plan
    nennt ihn. Steht das Wort noch irgendwo, darf er es nicht."""
    _schreibe(projekt, "src/seite.py", SEITE + LEISTE)
    _schreibe(projekt, "tests/test_leiste.py", ALT_LEISTE)
    _schreibe(projekt, ORT, AUFTRAG.split("## Lage")[0] + "## Lage\n\n- Geänderte Datei: `tests/test_leiste.py`\n\n"
              "## Schnittstelle\n\n- `leiste()` in `src/seite.py`: nur noch hell, der andere Schalter fällt weg.\n")
    _commit(projekt, "mehr")
    ohne = "import seite\n\n\ndef test_hell():" + ALT_LEISTE.split("def test_hell():")[1]
    modell.antworten.update(
        schnitt=[f"## Stufe 1 {S} Nur hell\naendern: src/seite.py\nfunktion: leiste\ninhalt: leiste gibt nur hell.\n"],
        vorlage=[f'**Umsetzung:** hell.\n\n{Z}python\ndef leiste():\n    return ["hell"]\n{Z}\n'],
        test=[f'{Z}python\nimport seite\n\n\ndef test_nur_hell():\n    assert seite.leiste() == ["hell"]\n{Z}\n'],
        fokus=[f"{Z}fokus\nnaht: seite.leiste: nennt hell.\n{Z}\n"], alt=[f"{Z}python\n{ohne}{Z}\n"])
    code, meldung = planer.lauf(projekt, ORT)
    assert code == 0 and "1 alter Testfall entfällt" in meldung, meldung
    anfragen = [text for art, text in modell.fragen if art == "alt"]
    assert len(anfragen) == 1 and planer.BESTAND_FORT.format(namen="nacht") in anfragen[0]
    plan = (projekt / PLAN).read_text(encoding="utf-8")
    satz = "1 alter Testfall entfällt, weil es nirgends mehr gibt, was er prüfte: tests/test_leiste.py ("
    assert f"- {satz}test_nacht) (Kit-BL-820).\n" in plan and f"\nbewusst: {satz}1)\n" in plan
    assert (projekt / PLAN[:-3] / "stufe-1/tests/test_leiste.py").read_text(encoding="utf-8") == ohne
    assert planer.aushaertung.fehler_plan(projekt, PLAN) == []


def test_steht_das_wort_noch_irgendwo_entfaellt_nichts(projekt, modell):
    _schreibe(projekt, "src/seite.py", SEITE + LEISTE + '\n\nNACHT = "nacht"\n')
    _schreibe(projekt, "tests/test_leiste.py", ALT_LEISTE)
    _commit(projekt, "mehr")
    schnitt = planer.schnitt_lesen(f"## Stufe 1 {S} Nur hell\naendern: src/seite.py\nfunktion: leiste\ninhalt: hell.\n", projekt)
    a = planer.auftrag_lesen(projekt, ORT)
    vorlage = f'**Umsetzung:** hell.\n\n{Z}python\ndef leiste():\n    return ["hell"]\n{Z}\n'
    assert "nacht" not in planer.was_fort_ist(projekt, a, schnitt, [vorlage])


# --- Bauauftrag und Bau -------------------------------------------------------------------------------------------

def _plan(zaun):
    return f"# Kaskade 3 {S} Hell\n\n## Stufe 1 {S} Was wegfällt\n\nText.\n\n{Z}bauauftrag\n{zaun}{Z}\n"


@pytest.mark.parametrize("zaun, grund", [
    ("weg: src/farben.py\n", "mindestens ein abnahme nötig"),
    ("weg: src/farben.py\naendern: src/seite.py\nabnahme: tests/test_k3_stufe1.py\n", "weg steht allein"),
    ("weg: plans/alt.md\nabnahme: tests/test_k3_stufe1.py\n", "Pfad nicht erlaubt (Pläne"),
    ("weg: tests/conftest.py\nabnahme: tests/test_k3_stufe1.py\n", "Pfad nicht erlaubt (Testkonfiguration"),
    ("weg: README.md\nabnahme: tests/test_k3_stufe1.py\n", "weg: nur Code unter src/ und Tests: README.md"),
    ("weg: tests/daten.json\nabnahme: tests/test_k3_stufe1.py\n", "weg: nur Code unter src/ und Tests"),
    ("weg: ../fremd.py\nabnahme: tests/test_k3_stufe1.py\n", "Pfad nicht erlaubt"),
    ("weg: tests/test_x.py\nbestand: tests/test_x.py\nabnahme: tests/test_k3_stufe1.py\n", "Pfad doppelt")])
def test_was_ein_bauauftrag_nicht_loescht(tmp_path, zaun, grund):
    with pytest.raises(bauauftrag.AuftragFalsch) as fehler:
        bauauftrag.lies(tmp_path, PLAN, 1, text=_plan(zaun))
    assert grund in str(fehler.value)


def _fertiger_plan(projekt, *weg, bestand=None):
    """Ein Plan mit einer Stufe, die diese Dateien löscht, wie wegfall.planen ihn schreibt."""
    w = {"nr": 1, "weg": [d for d in weg if d.startswith("src/")], "tests": [d for d in weg if d.startswith("tests/")],
         "lader": [], "bleibt": {}, "faelle": {}, "bestand": list(bestand or ())}
    kopf = {"Plan": f"Kaskade 3 {S} Hell", "Typ": "Bau", "Auftrag": "x", "Vorbild": "keins"}
    _schreibe(projekt, PLAN, planer.plan_text({"kopf": kopf, "rumpf": "## Lage\n", "pfad": ORT, "weg": w}, [], [], ["naht: x.y: z."]))
    alte = {d: (projekt / d).read_bytes() for d in w["weg"] if (projekt / d).is_file()}
    _schreibe(projekt, f"{PLAN[:-3]}/stufe-1/tests/test_k3_stufe1.py", wegfall.abnahmetest(3, 1, alte))
    for name, text in (bestand or {}).items():
        _schreibe(projekt, f"{PLAN[:-3]}/stufe-1/{name}", text)
    _commit(projekt, "docs(plan): Kaskade 3")


TEST_OHNE = TEST_SEITE.replace("import farben\n", "").split("def test_farbe")[0].replace("#101010", "hell") + (
    'def test_fuss():\n    assert seite.fuss() == "Speiche"\n')


@pytest.fixture
def ohne_farben(projekt, modell):
    """Die Seite ruft farben nicht mehr, lädt es aber noch."""
    _schreibe(projekt, "src/seite.py", SEITE.replace("{farben.dunkel()}", "hell").replace("\n", "\r\n"))
    _schreibe(projekt, "tests/test_seite.py", TEST_SEITE.replace("#101010", "hell", 1))
    _commit(projekt, "vorher")
    return projekt


def test_der_bau_loescht_und_die_quittung_nimmt_ihn_an(ohne_farben, modell, capsys):
    repo, vorher = ohne_farben, None
    _schreibe(repo, "src/alt/rest/leer.py", "")
    _commit(repo, "mehr")
    _fertiger_plan(repo, "src/farben.py", "src/alt/rest/leer.py", "tests/test_farben.py", bestand={"tests/test_seite.py": TEST_OHNE})
    vorher = _git(repo, "rev-parse", "HEAD").strip()
    assert bau.baue_stufe(PLAN, 1, trocken=True) == 0 and not bausteine.unsauber(repo)
    assert "Das Kit löscht ohne Modell: src/farben.py, src/alt/rest/leer.py, tests/test_farben.py" in capsys.readouterr().out
    assert bau.baue_stufe(PLAN, 1) == 0 and modell.fragen == [], capsys.readouterr()
    assert (repo / "src/seite.py").read_bytes() == SEITE_OHNE.replace("\n", "\r\n").encode(), "CRLF bleibt"
    assert not (repo / "src/alt").exists() and not bausteine.unsauber(repo)
    assert _git(repo, "show", "--format=", "--name-status", "HEAD").split("\n")[:-1] == [
        "D\tsrc/alt/rest/leer.py", "D\tsrc/farben.py", "M\tsrc/seite.py", "D\ttests/test_farben.py",
        "A\ttests/test_k3_stufe1.py", "M\ttests/test_seite.py"]
    zeile = json.loads((repo.parent / "notizen/protokoll.jsonl").read_text(encoding="utf-8").splitlines()[-1])
    assert (zeile["ergebnis"], zeile["modell"]) == ("ok", None) and zeile["grund"].endswith("tests/test_farben.py")
    ort = Path(bau.__file__).resolve().parent.parent / "tools/programmstufe.py"
    spez = importlib.util.spec_from_file_location("programmstufe", ort)
    stufe = importlib.util.module_from_spec(spez)
    sys.modules["programmstufe"] = stufe
    spez.loader.exec_module(stufe)
    ziele = [(f"{PLAN[:-3]}/stufe-1/{d}", d) for d in ("tests/test_k3_stufe1.py", "tests/test_seite.py")]
    assert stufe.quittung_pruefen(str(repo), vorher, PLAN[:-3], 1, ziele, {}) == []
    assert handabnahme._angelegt(repo, PLAN) and handabnahme.produkt_dateien(repo, PLAN) == ["src/seite.py"]


def test_eine_neue_datei_mit_demselben_namen_stoert_den_test_nicht(ohne_farben, modell):
    _fertiger_plan(ohne_farben, "src/farben.py", "tests/test_farben.py", bestand={"tests/test_seite.py": TEST_OHNE})
    assert bau.baue_stufe(PLAN, 1) == 0
    test = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_k3_stufe1.py"]
    for inhalt, code in ((None, 0), ("ROT = 1\n", 0), (FARBEN, 1), (FARBEN.replace("\n", "\r\n"), 1)):
        if inhalt:
            _schreibe(ohne_farben, "src/farben.py", inhalt)
        assert subprocess.run(test, cwd=ohne_farben, capture_output=True).returncode == code, inhalt


def test_was_schon_fehlt_haelt_den_bau_nicht_an(ohne_farben, modell):
    _fertiger_plan(ohne_farben, "src/farben.py", "tests/test_farben.py", bestand={"tests/test_seite.py": TEST_OHNE})
    for name in ("src/farben.py", "tests/test_farben.py"):
        (ohne_farben / name).unlink()
    _schreibe(ohne_farben, "src/seite.py", SEITE_OHNE)
    _schreibe(ohne_farben, "tests/test_seite.py", TEST_OHNE)
    _commit(ohne_farben, "von Hand gelöscht")
    assert bau.baue_stufe(PLAN, 1) == 0
    assert "nichts, es war schon alles weg" in _git(ohne_farben, "log", "-1", "--format=%B")


def _steht_wie_vorher(repo, kopf):
    assert _git(repo, "rev-parse", "HEAD").strip() == kopf and not bausteine.unsauber(repo)


def test_braucht_sie_beim_bau_noch_jemand_bleibt_alles_stehen(projekt, modell, capsys):
    _fertiger_plan(projekt, "src/farben.py", "tests/test_farben.py")
    kopf = _git(projekt, "rev-parse", "HEAD").strip()
    assert bau.baue_stufe(PLAN, 1) == bau.EXIT_UEBERGABE and modell.fragen == []
    assert "Grund: src/seite.py braucht noch src/farben.py; gelöscht ist nichts (Kit-BL-813)" in capsys.readouterr().out
    _steht_wie_vorher(projekt, kopf)


def test_wird_ein_anderer_test_rot_kommt_alles_zurueck(ohne_farben, modell, capsys):
    """tests/test_seite.py lädt farben noch, und der Plan hat es übersehen."""
    _fertiger_plan(ohne_farben, "src/farben.py", "tests/test_farben.py")
    kopf = _git(ohne_farben, "rev-parse", "HEAD").strip()
    assert bau.baue_stufe(PLAN, 1) == bau.EXIT_UEBERGABE
    assert "Grund: Ohne src/farben.py, tests/test_farben.py läuft nicht mehr alles: " in capsys.readouterr().out
    _steht_wie_vorher(ohne_farben, kopf)
    assert (ohne_farben / "src/farben.py").is_file() and (ohne_farben / "tests/test_farben.py").is_file()


def test_was_git_nicht_kennt_loescht_das_kit_nicht(ohne_farben, modell, capsys):
    _fertiger_plan(ohne_farben, "src/farben.py", "src/geheim.py")
    _schreibe(ohne_farben, ".gitignore", "src/geheim.py\n")
    _commit(ohne_farben, "ignoriert")
    _schreibe(ohne_farben, "src/geheim.py", "X = 1\n")
    assert bau.baue_stufe(PLAN, 1) == bau.EXIT_ABGELEHNT and (ohne_farben / "src/geheim.py").is_file()
    assert "weg: src/geheim.py ist nicht versioniert, gelöscht wäre es für immer" in capsys.readouterr().err


def test_der_test_der_stufe_ist_in_form():
    text = wegfall.abnahmetest(3, 2, {"src/a.py": b"x\r\n", "src/b.py": b"x\n"})
    assert abnahmetest.testfehler(text) == [] and text.count("73cb3858a687a8494ca3323053016282f3dad39d42cf62ca4e79dda2aac7d9ac") == 2


# --- BL-829: der import, den nach einer Stufe niemand mehr braucht ------------------------------------------------------

def _lauf(kopf, code):
    return f"{kopf}\n\ndef lauf():\n    return {code}\n"


@pytest.mark.parametrize("kopf, vorher, nachher, soll", [
    ("from logik.csv import als_csv\n", "als_csv()", "1", ""),
    ("import os\nfrom logik.csv import (\n    als_csv,\n)\n", "als_csv(os)", "os", "import os\n"),
    ("from logik.csv import als_csv, summe\n", "als_csv(summe)", "summe()", "from logik.csv import summe\n"),
    ("import csv, json\n", "csv.x(json)", "json.y()", "import json\n"),
    ("import os.path\n", "os.path.join()", "1", ""),
    ("import numpy as np\n", "np.x()", "'np'  # np", ""),
    # Hier bleibt er
    ("from a import Buch\n\n\ndef b(x: 'list[Buch]'):\n    pass\n", "Buch", "1", None),
    ("from a import Buch\n\n\ndef b() -> 'Buch':\n    pass\n", "Buch", "1", None),
    ("import a\n\n__all__ = ['a']\n", "a", "1", None),
    ("import a  # noqa: F401\n", "a", "1", None),
    ("import a\n", "1", "2", None),
    ("import a; import b\n", "a, b", "b", None),
    ("from a import *\n", "a", "1", None),
    ("from __future__ import annotations\n", "annotations", "1", None)])
def test_ein_import_den_niemand_mehr_braucht_geht_mit(kopf, vorher, nachher, soll):
    assert teile.ohne_tote_importe(_lauf(kopf, vorher), _lauf(kopf, nachher)) == _lauf(kopf if soll is None else soll, nachher)


def test_was_kein_python_ist_bleibt_wie_es_ist():
    assert teile.ohne_tote_importe("import a\na()\n", "import a\ndef (\n") == "import a\ndef (\n"
    assert teile.ohne_tote_importe("def (\n", "import a\n") == "import a\n"


DART = {"src/logik/rechnen.dart": "int summe(int a) => a;\nclass Buch {}\nint _intern() => 1;\n",
        "src/logik/dazu.dart": "int f() => 1;\nextension Dazu on int {}\n", "src/logik/kaputt.dart": "int f( {\n"}


@pytest.mark.parametrize("kopf, vorher, nachher, soll", [
    ("import 'logik/rechnen.dart';\n", "summe(1)", "g()", ""),
    ("import 'dart:io';\n\nimport 'logik/rechnen.dart';\n", "summe(1)", "g()", "import 'dart:io';\n"),
    ("import 'dart:math' as math;\n", "math.max(1, 2)", "g()", ""),
    ("import 'dart:math' show max;\n", "max(1, 2)", "g()", ""),
    ("// Die App\nimport 'logik/rechnen.dart';\nimport 'dart:io';\n", "summe(1)", "g()", "// Die App\nimport 'dart:io';\n"),
    # Hier bleibt er
    ("import 'logik/rechnen.dart';\n", "summe(1)", "print('${summe(2)}')", None),
    ("import 'logik/rechnen.dart' hide summe;\n", "summe(1)", "g()", None),
    ("import 'logik/rechnen.dart';\n", "g()", "h()", None),
    ("import 'logik/dazu.dart';\n", "f()", "1.x", None),
    ("import 'logik/kaputt.dart';\n", "f()", "g()", None),
    ("import 'logik/fehlt.dart';\n", "f()", "g()", None),
    ("import 'dart:math';\n", "max(1, 2)", "g()", None)])
def test_dasselbe_in_dart(kopf, vorher, nachher, soll):
    alt, neu, gut = (f"{k}\nvoid main() {{\n  {c};\n}}\n" for k, c in (
        (kopf, vorher), (kopf, nachher), (kopf if soll is None else soll, nachher)))
    fertig = selbstpruefung.ohne_tote_importe("src/main.dart", alt, neu, DART.get)
    assert fertig.lstrip("\n") == gut.lstrip("\n")


def test_in_den_anderen_sprachen_bleibt_er():
    alt, neu = ("import { a } from \"./a.js\";\nexport function f() {\n  return " + c + ";\n}\n" for c in ("a()", "1"))
    assert selbstpruefung.ohne_tote_importe("src/main.js", alt, neu, {}.get) == neu


def test_der_plan_sieht_die_datei_schon_ohne_ihn(projekt):
    """In der Selbstprüfung, bei der Mindestqualität und beim Testschreiber."""
    code = 'def zeige(name):\n    return f"{name} auf hell"\n'
    with bausteine.kopie(projekt) as ort:
        assert selbstpruefung._vorlagen_einsetzen(ort, [("src/seite.py", code, False)]) is None
        fertig = (Path(ort) / "src/seite.py").read_text(encoding="utf-8")
    assert "import farben" not in fertig and "def fuss():" in fertig
    schnitt = [{"datei": "src/seite.py", "neu": False, "nr": 1}]
    assert planer.stand_vor(projekt, schnitt, [f"x\n\n{Z}python\n{code}{Z}\n"], 2) == {"src/seite.py": fertig}


@pytest.mark.parametrize("ende", ["\n", "\r\n"])
def test_der_bau_nimmt_ihn_mit(tmp_path, git_repo, ende):
    import test_bau as b
    rechner = "from helfer import minus\n\n\ndef add(a, b):\n    return minus(a, b)\n\n\ndef mul(a, b):\n    return a * b\n"
    for name, text in (("pyproject.toml", PYPROJECT), ("src/helfer.py", "def minus(a, b):\n    return a - b\n"),
                       (b.REZ, rechner.replace("\n", ende)), ("tests/test_alt.py", b.ALT), (b.PLAN, b.plan_text()),
                       (b.QUELLE, b.NEU)):
        b._schreibe(git_repo, name, text)
    b._commit(git_repo, "projekt")
    with b.eigen(b.FIX.replace("return a - b", "return minus(a, b)")) as server:
        r = b.Umg(tmp_path, git_repo).starte(server.url, b.PLAN, 1)
    assert r.returncode == 0, r.stderr
    neu = (git_repo / b.REZ).read_bytes().decode("utf-8")
    assert neu.lstrip("\r\n") == rechner.split("\n\n\n", 1)[1].replace("minus(a, b)", "a + b").replace("\n", ende)


def test_ein_alter_test_behaelt_seinen_import(tmp_path):
    """Was in einem Test stehen bleibt, prüft testanpassung, Zeile für Zeile."""
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests/test_x.py").write_text("import a\n\n\ndef test_x():\n    assert 1\n", encoding="utf-8")
    bau._tote_importe(tmp_path, SimpleNamespace(aendern=["tests/test_x.py", "src/fehlt.py"], stand=SimpleNamespace(
        vorher={"tests/test_x.py": b"import a\n\n\ndef test_x():\n    assert a\n", "src/fehlt.py": b""})))
    assert (tmp_path / "tests/test_x.py").read_text(encoding="utf-8").startswith("import a\n")
