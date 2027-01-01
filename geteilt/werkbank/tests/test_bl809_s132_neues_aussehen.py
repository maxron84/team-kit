"""Welle S132 (Kit-BL-809): Wählt der Mensch ein neues Aussehen, hält der Plan nicht an den Tests zum alten an.

WAS DIE PROBE ZEIGTE
    Eine fertige Seite sollte „dunkel und edel“ werden, gewählt war ein Entwurf von `BL-801`. Der neue Stil war richtig,
    aber ein Test aus der ersten Kaskade verlangte wörtlich den alten, `--blau: #33608c` und zwanzig solche Zeilen mehr.
    Das Modell sollte einen Stil finden, der beides ist, dachte zweimal drei Minuten lang nach und antwortete leer. Den
    Satz, der die Änderung verlangt, konnte es nicht nennen: Das Kit suchte ihn nur unter Schnittstelle, und er stand
    unter Aussehen.

GEPRÜFT
    Welche Fälle nur im Text des Stils nachsehen; dass sie ohne das Modell entfallen und jede andere Zeile bleibt; dass
    ein Fall bleibt, der die Seite bedient, ansieht oder einen behobenen Fehler bewacht; dass sonst alles ist wie vorher;
    und dass Plan und Fokus es nennen.
"""
import ast

import pytest

import planer
import testanpassung
from test_bl496_bl500_s47_was_die_laeufe_von_k10_zeigten import KOPF, PLAN, Z, _git, _schreibe, _Sitzung, modell  # noqa: F401

VORN = ("import re\nfrom pathlib import Path\n\nimport pytest\n\nWURZEL = Path(__file__).resolve().parents[1]\n"
        "STIL = WURZEL / \"src\" / \"stil\" / \"style.css\"\n\n\ndef _css():\n    return STIL.read_text(encoding=\"utf-8\")\n\n\n"
        "def _block(name):\n    return _css().split(name + \" {\")[1].split(\"}\")[0]\n\n\n"
        "@pytest.fixture\ndef stil():\n    return _css()\n\n\n")


@pytest.mark.parametrize("fall, ja", [
    ("def test_x():\n    assert \"--blau: #33608c\" in _css()\n", True),
    ("def test_x():\n    assert \"14px\" in _block(\".nav\")\n", True),
    ("def test_x(stil):\n    assert re.search(r\"gap: \\d+px\", stil)\n", True),
    ("@pytest.mark.parametrize(\"wort\", [\"a\", \"b\"])\ndef test_x(wort):\n    assert wort in _css()\n", True),
    ("def test_x():\n    assert 'class=\"nav\"' in (WURZEL / \"src\" / \"index.html\").read_text() and \".nav\" in _css()\n", False),
    ("from jsbruecke import im_seite\n\n\ndef test_x():\n    assert im_seite(\"src/index.html\").finde(\".nav\")\n", False),
    ("def test_x():\n    from browserblick import schau\n    assert not schau(\"src/stil/style.css\")\n", False),
    ("from browserblick import schau\n\n\ndef test_x():\n    assert not schau(\"src/stil/style.css\")\n", False),
    ("def test_x():\n    assert 1 + 1 == 2\n", False),
    ("class Test_x:\n    def test_y(self):\n        assert \".nav\" in _css()\n", False)])
def test_was_nur_im_text_des_stils_nachsieht(fall, ja):
    assert testanpassung.nur_stil(VORN + fall) == ({"test_x"} if ja else set())


@pytest.mark.parametrize("fall, ja", [
    ("    assert \"--hintergrund: #f6f8fa\" in _css()\n", True),
    ("    assert \"--akzent: #fab\" in _css()\n", True),
    ("    for farbe in (\"#0d1117\", \"#e6edf3\"):\n        assert farbe in _css()\n", True),
    ("    assert \"rgb(0 0 0 / 40%)\" in _css()\n", True),
    ("    assert \"background: var(--hintergrund)\" in _block(\".balken\")\n", False),
    ("    assert \"#menue-links[hidden]\" in _css() and \"#add\" in _css()\n", False),
    ("    assert \"font-size: clamp(1.5rem, 6vw, 3rem)\" in _block(\"h1\")\n", False)])
def test_ein_farbwert_ist_keine_stelle(fall, ja):
    text = VORN + "def test_x():\n" + fall
    assert testanpassung.nur_stil(text) == {"test_x"}
    assert testanpassung.nur_stil(text, farbwert=True) == ({"test_x"} if ja else set())


def test_ohne_die_faelle_bleibt_jede_andere_zeile():
    bleibt = "def test_b():\n    text = \"\"\"a\n\n\n\nb\"\"\"\n    assert text\n"
    text = (VORN + "# Der blaue Block\n# oben\n@pytest.mark.parametrize(\"w\", [1, 2])\ndef test_a(w):\n    assert w\n\n\n" + bleibt
            + "\n\ndef test_c():\n    assert 1\n")
    assert testanpassung.ohne_faelle(text, {"test_a", "test_c"}) == VORN + bleibt
    leer = testanpassung.ohne_faelle(text, {"test_a", "test_b", "test_c"})
    assert leer == VORN.rstrip("\n") + "\n" and ast.parse(leer)
    assert testanpassung.ohne_faelle(text, set()) == text


# --- Im Plan ------------------------------------------------------------------------------------------------------

CSS_ALT = (":root {\n  --blau: #33608c;\n}\n" + "".join(f".alt{i} {{\n  gap: {i}px;\n}}\n" for i in range(40))
           + ".nav a {\n  min-height: 44px;\n}\n")
CSS_NEU = ":root {\n  --gold: #d8a93e;\n}\n.nav a {\n  min-height: 44px;\n}\n"
SEITE = '<!doctype html>\n<html lang="de">\n<link rel="stylesheet" href="stil/style.css">\n<nav class="nav"><a href="#a">A</a></nav>\n</html>\n'
TEST_STIL = (VORN + "def test_blau():\n    assert \"--blau: #33608c\" in _css()\n\n\n"
             + "".join(f"def test_alt{i}():\n    assert \"gap: {i}px\" in _block(\".alt{i}\")\n\n\n" for i in range(40))
             + "def test_tippen():\n    assert \"min-height: 44px\" in _block(\".nav a\")\n\n\n"
             "def test_jede_klasse_hat_eine_regel():\n"
             "    seite = (WURZEL / \"src\" / \"index.html\").read_text(encoding=\"utf-8\")\n"
             "    assert all(f\".{k}\" in _css() for k in re.findall(r'class=\"([\\w-]+)\"', seite))\n")
AUSSEHEN = "\n## Aussehen\n- Farben: Grund #101214, ein warmer Akzent in Gold #d8a93e.\n- Leiste oben: kein Knopf, nur Verweise.\n"


def _vorlage(css):
    return f"**Umsetzung:** der neue Stil.\n\n{Z}css\n{css}{Z}\n"


def _projekt(repo, aussehen=AUSSEHEN, mehr=None):
    for name, text in {"src/stil/style.css": CSS_ALT, "src/index.html": SEITE, "tests/test_k1_stufe1.py": TEST_STIL,
                       **(mehr or {})}.items():
        _schreibe(repo, name, text)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "stand")
    rumpf = "## Lage\n\n- Neu.\n\n## Schnittstelle\n- Alle Texte bleiben.\n" + aussehen
    return {"plan": PLAN, "pfad": "plans/team-kaskade-10-x/auftrag.md", "text": KOPF + rumpf, "rumpf": rumpf,
            "sprache": planer.wege.SPRACHEN["js"], "dateien": [],
            "kopf": {"Plan": "Kaskade 10 — X", "Typ": "Bau", "Auftrag": "Neu.", "Vorbild": "keins"}}


def _stufe():
    return {"nr": 1, "titel": "Neuer Stil", "datei": "src/stil/style.css", "neu": False, "funktionen": [], "inhalt": "Neu."}


def _vorab(repo, a, schnitt, texte):
    (repo / "plans").mkdir(exist_ok=True)
    (repo / PLAN).write_text(planer.plan_text(a, schnitt, texte, ["naht: style.seite: x."]), encoding="utf-8")
    return planer.bestand_vorab(repo, a, "http://x", repo / "notizen", schnitt, texte, ["naht: style.seite: x."])


def test_die_faelle_zum_alten_stil_entfallen_ohne_das_modell(git_repo, modell, monkeypatch):  # noqa: F811
    """41 rote Fälle, mehr als pytest am Ende der Ausgabe zeigt: Es fragt niemanden und fährt die Tests dreimal."""
    a, schnitt, texte = _projekt(git_repo), [_stufe()], [_vorlage(CSS_NEU)]
    laeufe, echt = [], planer.selbstpruefung.tests_gruen
    monkeypatch.setattr(planer.selbstpruefung, "tests_gruen", lambda *w, **k: laeufe.append(w[2]) or echt(*w, **k))
    assert _vorab(git_repo, a, schnitt, texte) == (0, "") and modell.anfragen == []
    assert len(laeufe) == 3 and texte == [_vorlage(CSS_NEU)], "die Vorlage bleibt, wie sie ist"
    neu = (git_repo / PLAN[:-3] / "stufe-1/tests/test_k1_stufe1.py").read_text(encoding="utf-8")
    assert list(testanpassung.faelle(ast.parse(neu))) == ["test_tippen", "test_jede_klasse_hat_eine_regel"]
    assert neu.startswith(VORN) and (git_repo / "tests/test_k1_stufe1.py").read_text(encoding="utf-8") == TEST_STIL
    plan = (git_repo / PLAN).read_text(encoding="utf-8")
    satz = ("Das Aussehen ist neu; alte Testfälle, die nur im Text des bisherigen Stils nachsahen, entfallen, und was jetzt "
            "gilt, prüft die Stufe mit dem Stil: tests/test_k1_stufe1.py (41)")
    assert "bestand: tests/test_k1_stufe1.py\n" in plan and f"\nbewusst: {satz}\n{Z}" in plan and f"- {satz} (Kit-BL-809).\n" in plan
    zaun = plan.split(f"{Z}fokus\n")[1].split(f"\n{Z}")[0]
    assert planer.fokus_lesen(zaun) == zaun.split("\n"), "die Zeile ist im Fokus erlaubt"


def test_ohne_neues_aussehen_gilt_was_die_tests_pruefen(git_repo, modell):  # noqa: F811
    a, schnitt, texte = _projekt(git_repo, ""), [_stufe()], [_vorlage(CSS_NEU)]
    modell.antworten = [_vorlage(CSS_ALT + ".neu {\n  gap: 1px;\n}\n")]
    assert _vorab(git_repo, a, schnitt, texte) == (0, "") and ".neu" in texte[0]
    anfrage, = modell.anfragen
    assert "Was sie prüfen, gilt weiter." in anfrage and planer.GEWOLLT in anfrage and "oder Aussehen" not in anfrage
    assert "abgeloest" not in a and "bestand" not in schnitt[0]


def test_ein_test_zu_einem_behobenen_fehler_bleibt(git_repo, modell):  # noqa: F811
    """Ihn legt das Kit dem Modell vor; und dessen Satz darf jetzt auch unter Aussehen stehen. Verlangt er nur wörtlich eine
    alte Farbe, entfällt er: In einem Feld stand so der abgeschriebene Test einer früheren Kaskade darin."""
    hm = VORN + "def test_knopf():\n    assert \"cursor: pointer\" in _block(\".nav a\")\n"
    alt = CSS_ALT.replace("min-height: 44px;", "min-height: 44px;\n  cursor: pointer;")
    abgeschrieben = VORN + "def test_farben():\n    assert \"--blau: #33608c\" in _css()\n"
    a = _projekt(git_repo, mehr={"tests/test_hm1_style.py": hm, "tests/test_hm8_k1_stufe1.py": abgeschrieben,
                                 "src/stil/style.css": alt})
    schnitt, texte = [_stufe()], [_vorlage(CSS_NEU)]
    modell.antworten = ["gewollt: tests/test_hm1_style.py::test_knopf: Leiste oben: kein Knopf, nur Verweise."]
    assert _vorab(git_repo, a, schnitt, texte) == (0, "")
    anfrage, = modell.anfragen
    assert "tests/test_hm1_style.py::test_knopf" in anfrage and "test_blau" not in anfrage and "test_hm8" not in anfrage
    assert "weil ein Satz unter Schnittstelle oder Aussehen genau das verlangt" in anfrage
    assert a["gewollt"] == {"tests/test_hm1_style.py::test_knopf": "Leiste oben: kein Knopf, nur Verweise."}
    assert a["abgeloest"] == {"tests/test_hm8_k1_stufe1.py": 1, "tests/test_k1_stufe1.py": 41}


def test_auch_wenn_sich_die_vorlage_spaeter_aendert(git_repo, modell):  # noqa: F811
    """Nach dem Abnahmetest richtet das Modell die Vorlage manchmal noch einmal; dann sieht das Kit wieder nach."""
    a, s = _projekt(git_repo), _stufe()
    code, satz = planer.bestand_pruefen(git_repo, a, "http://x", git_repo / "notizen", [s], [_vorlage(CSS_NEU)], s, {})
    assert code == 0 and satz.startswith("Das Aussehen ist neu;") and satz.endswith("tests/test_k1_stufe1.py (41)")
    assert modell.anfragen == [] and s["bestand"] == ["tests/test_k1_stufe1.py"]


def test_der_ganze_lauf_nennt_es_und_spricht_nicht_von_einer_datenbank(git_repo, monkeypatch):
    _projekt(git_repo)
    _schreibe(git_repo, "werkbank.toml", '[projekt]\nsprache = "js"\n')
    _schreibe(git_repo, "plans/team-kaskade-10-x/auftrag.md", KOPF + "## Lage\n- Neu.\n\n## Schnittstelle\n- Alle Texte bleiben.\n" + AUSSEHEN)
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "auftrag")
    monkeypatch.chdir(git_repo)
    monkeypatch.setattr(planer, "fragen", lambda url, text, lesen, notizen, quelle: (
        [_stufe()] if quelle.endswith("#schnitt") else _vorlage(CSS_NEU) if "#stufe" in quelle else ["naht: style.seite: x."], []))
    monkeypatch.setattr(planer.lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(planer, "_richten", lambda a, wurzel, notizen, text, *rest: text)
    for name, wert in {"wortlaut_runden": {}, "app_vorab": None, "app_nachsehen": None, "selbst": (0, ""),
                       "test_zur_aenderung": (0, ""), "ueberfluessige_zusammenlegen": {}, "ueberfluessig_halt": None}.items():
        monkeypatch.setattr(planer, name, lambda *a, wert=wert, **k: wert)
    monkeypatch.setattr(planer.abnahmetest, "abnahme_lokal", lambda *a, **k: {"code": 0, "fehler": []})
    monkeypatch.setattr(planer.zugleich, "laeuft", lambda: None)
    code, meldung = planer.lauf(git_repo, "plans/team-kaskade-10-x/auftrag.md")
    assert code == 0, meldung
    assert "Das Aussehen ist neu;" in meldung and "(41) (Kit-BL-809)" in meldung and "Datenbank" not in meldung


def test_ein_auftrag_ohne_den_abschnitt_wird_gelesen_wie_bisher():
    rumpf = "## Lage\n- x\n\n## Schnittstelle\n- Der Knopf ist blau wie das Meer.\n\n## Sonst\n- y\n"
    assert planer._schnittstelle(rumpf).strip() == "- Der Knopf ist blau wie das Meer."
    assert planer._schnittstelle(rumpf + AUSSEHEN).count("Gold #d8a93e") == 1
    assert planer._schnittstelle("- nur dies\n" + AUSSEHEN).startswith("- nur dies")
