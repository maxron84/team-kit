"""BL-796 und BL-798 (Skizze H, Welle S128): Etwas zieht von einer Seite auf eine eigene um.

WAS DAS FELD ZEIGTE (`Feld Q`, Kaskade 6, 2027-01-01)
    Zwei Abschnitte der Startseite sollten auf eigene Seiten, und ein Link fiel ganz weg. Der Schnitt nahm die Abschnitte
    zuerst von der Startseite und legte die neuen Seiten erst danach an: Dazwischen standen ihre Texte nirgends. Den
    alten Test, der sie verlangt, passte das Modell dreimal an, bis zu zwei Minuten je Versuch, und der Plan hielt nach
    zehn Minuten an.

GEPRÜFT
    BL-798: Eine Seite, die es schon gibt, ändert der Plan erst, wenn seine neuen Seiten stehen, in JavaScript und in
    PHP; was eine neue Seite an Code lädt, steht weiter vor ihr, und wo nichts umzieht, bleibt die Folge des Modells.
    BL-796: Ein angepasster Fall prüft, was nach der Stufe gilt, und darf vor ihr rot sein; eine neue Hilfsfunktion ist
    erlaubt, ein neuer Fall, eine Fixture oder ein setup nicht. bau baut eine Stufe mit so einem Test. Macht eine Stufe
    mehrere alte Tests rot, passt das Modell sie zugleich an.
"""
import re
from types import SimpleNamespace

import pytest

import lmrest
import lmsteuerung
import nachtrag
import planer
import test_bl694_s96_plan_und_sweep as zugleich_attrappe
import wege
import zugleich
from test_bl452_bl454_s29_was_kaskade3_zeigte import (  # noqa: F401
    ALT, Z, _bau, _bau_projekt, _bestand, _git, _schreibe, modell)

JS, PHP = wege.SPRACHEN["js"], wege.SPRACHEN["php"]
START = ("<main>\n<section id=\"start\"><h1>Bäckerei</h1><p>Brot seit 1950.</p></section>\n"
         "<section id=\"anfahrt\"><h2>Anfahrt</h2><p>Mit dem Bus 7 bis Marktplatz.</p></section>\n</main>\n"
         "<footer><a href=\"#anfahrt\">Anfahrt</a></footer>\n")


def _stufe(nr, datei, neu=True, inhalt="x"):
    return {"nr": nr, "titel": datei, "datei": datei, "neu": neu, "funktionen": [], "inhalt": inhalt}


def _folge(stufen):
    return [(s["nr"], s["datei"]) for s in stufen]


# --- BL-798: erst die neue Seite, dann die alte ändern -----------------------------------------------------------------

SCHNITT = ("## Stufe 1 — Abschnitte weg, Links auf die neuen Seiten\naendern: src/index.html\n"
           "inhalt: Anfahrt und Preise fallen weg; die Links zeigen auf die Seiten aus Stufe 2 und Stufe 3.\n\n"
           "## Stufe 2 — Seite Anfahrt\nneu: src/anfahrt.html\ninhalt: Der Abschnitt Anfahrt auf seiner Seite.\n\n"
           "## Stufe 3 — Seite Preise\nneu: src/preise.html\ninhalt: Der Abschnitt Preise, wie in Stufe 2.\n\n"
           "## Stufe 4 — Stil\naendern: src/stil/style.css\ninhalt: Der Stil dazu.\n")


def test_erst_stehen_die_neuen_seiten_dann_aendert_der_plan_die_alte(tmp_path):
    _schreibe(tmp_path, "src/index.html", START)
    _schreibe(tmp_path, "src/stil/style.css", "main { color: black; }\n")
    schnitt = planer.schnitt_lesen(SCHNITT, tmp_path, JS)
    assert _folge(schnitt) == [(1, "src/anfahrt.html"), (2, "src/preise.html"), (3, "src/index.html"),
                               (4, "src/stil/style.css")]
    assert schnitt[2]["inhalt"].endswith("die Seiten aus Stufe 1 und Stufe 2.") and not schnitt[2]["neu"]
    assert schnitt[1]["inhalt"] == "Der Abschnitt Preise, wie in Stufe 1."


@pytest.mark.parametrize("stufen", [
    [_stufe(1, "src/index.html", neu=False), _stufe(2, "src/logik/brot.js"), _stufe(3, "src/stil/style.css", neu=False)],
    [_stufe(1, "src/preise.html"), _stufe(2, "src/index.html", neu=False)],
    [_stufe(1, "src/main.js", neu=False), _stufe(2, "src/index.html", neu=False)],
    [_stufe(1, "src/index.html")],
])
def test_wo_nichts_umzieht_bleibt_die_folge(stufen):
    vorher = _folge(stufen)
    assert _folge(planer._seite_zuerst(stufen)) == vorher


def test_zwischen_alter_und_neuer_seite_bleibt_der_rest_wie_er_war():
    """Der Code am DOM sucht, was die alte Seite neu mitbringt: Er bleibt hinter ihr."""
    schnitt = planer._seite_zuerst([
        _stufe(1, "src/index.html", neu=False), _stufe(2, "src/logik/brot.js"), _stufe(3, "src/oberflaeche/korb.js"),
        _stufe(4, "src/preise.html"), _stufe(5, "src/main.js", neu=False)])
    assert _folge(schnitt) == [(1, "src/logik/brot.js"), (2, "src/preise.html"), (3, "src/index.html"),
                               (4, "src/oberflaeche/korb.js"), (5, "src/main.js")]


def test_in_php_steht_der_code_der_neuen_seite_weiter_vor_ihr(tmp_path):
    _schreibe(tmp_path, "src/index.php", START)
    schnitt = planer.schnitt_lesen(
        "## Stufe 1 — Abschnitt weg\naendern: src/index.php\ninhalt: Die Preise fallen weg.\n\n"
        "## Stufe 2 — Preise rechnen\nneu: src/logik/preise.php\ninhalt: Rechnet sie.\n\n"
        "## Stufe 3 — Seite Preise\nneu: src/preise.php\ninhalt: Zeigt sie mit Stufe 2.\n", tmp_path, PHP)
    assert _folge(schnitt) == [(1, "src/logik/preise.php"), (2, "src/preise.php"), (3, "src/index.php")]
    assert schnitt[1]["inhalt"] == "Zeigt sie mit Stufe 1."


def test_ein_kopf_den_die_seiten_laden_bleibt_vor_der_neuen_seite(tmp_path):
    """Er liegt auch direkt in src/, aber die neue Seite lädt ihn und braucht, was sich an ihm ändert."""
    _schreibe(tmp_path, "src/kopf.php", "<header><a href=\"index.php\">Start</a></header>\n")
    _schreibe(tmp_path, "src/index.php", "<?php\nrequire_once __DIR__ . '/kopf.php';\n?>\n" + START)
    schnitt = planer.schnitt_lesen(
        "## Stufe 1 — Abschnitt weg\naendern: src/index.php\ninhalt: Die Preise fallen weg.\n\n"
        "## Stufe 2 — Kopf mit Titel\naendern: src/kopf.php\ninhalt: Zeigt $titel.\n\n"
        "## Stufe 3 — Seite Preise\nneu: src/preise.php\ninhalt: Lädt den Kopf.\n", tmp_path, PHP)
    assert _folge(schnitt) == [(1, "src/kopf.php"), (2, "src/preise.php"), (3, "src/index.php")]


# --- BL-796: ein angepasster Fall prüft, was nach der Stufe gilt ---------------------------------------------------------

UMZUG = ("import re\nfrom pathlib import Path\n\nSRC = Path(__file__).resolve().parents[1] / 'src'\n\n\n"
         "def _start():\n    return (SRC / 'index.html').read_text(encoding='utf-8')\n\n\n"
         "def test_ueberschrift():\n    assert '<h1>Bäckerei</h1>' in _start()\n\n\n"
         "def test_anfahrt():\n    assert 'Mit dem Bus 7 bis Marktplatz.' in _start()\n\n\n"
         "def test_link():\n    assert re.findall('href=\"([^\"]+)\"', _start()) == ['#anfahrt']\n")
OHNE = START.replace(START[START.index("<section id=\"anfahrt\""):START.index("</main>")], "")
SEITE = "<main>\n<section id=\"anfahrt\"><h2>Anfahrt</h2><p>Mit dem Bus 7 bis Marktplatz.</p></section>\n</main>\n"
HILFE = ("def _anfahrt():\n    return (SRC / 'anfahrt.html').read_text(encoding='utf-8')\n\n\n")
DORT = UMZUG.replace("Marktplatz.' in _start()", "Marktplatz.' in _anfahrt()").replace("def test_anfahrt", HILFE
                                                                                  + "def test_anfahrt")


def _umzug(repo, neu, link="#anfahrt"):
    _schreibe(repo, "src/index.html", START)
    _schreibe(repo, "tests/test_start.py", UMZUG)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "stand")
    stufen = planer._stufen([_stufe(1, "src/anfahrt.html"), _stufe(2, "src/index.html", neu=False)],
                            [f"{Z}html\n{SEITE}{Z}\n", f"{Z}html\n{OHNE.replace('#anfahrt', link)}{Z}\n"])
    return planer.bestand_lesen(f"{Z}python\n{neu}{Z}\n", repo, stufen, "tests/test_start.py", UMZUG,
                                ["test_anfahrt", "test_link"], {})


def test_der_text_steht_auf_der_neuen_seite_und_der_fall_prueft_ihn_dort(git_repo):
    neu = DORT.replace("['#anfahrt']", "['anfahrt.html']")  # vor der Stufe rot
    assert _umzug(git_repo, neu, "anfahrt.html") == neu


def test_was_ganz_wegfaellt_prueft_der_fall_als_weg(git_repo):
    neu = UMZUG.replace("Marktplatz.' in _start()", "Marktplatz.' not in _start()")
    assert _umzug(git_repo, neu) == neu


@pytest.mark.parametrize("dazu, name", [
    ("def test_preise():\n    assert True\n", "test_preise"),
    ("@pytest.fixture(autouse=True)\ndef _leer():\n    yield\n", "_leer"),
    ("def setup_module():\n    (SRC / 'index.html').write_text('x')\n", "setup_module"),
    ("def re():\n    return None\n", "re"),  # verdeckt, was die anderen Fälle laden
])
def test_ein_neuer_fall_eine_fixture_und_ein_setup_kommen_nicht_dazu(git_repo, dazu, name):
    neu = DORT.replace("import re\n", "import re\nimport pytest\n") + "\n\n" + dazu
    with pytest.raises(planer.NichtInForm, match=rf"jeder Fall bleibt mit seinem Namen \(weg: nichts; neu: {name}\)"):
        _umzug(git_repo, neu)


def test_gegen_die_vorlage_rot_gilt_weiter_nicht(git_repo):
    with pytest.raises(planer.NichtInForm, match="gegen die Vorlage der Stufe weiter rot"):
        _umzug(git_repo, DORT.replace("Bus 7", "Bus 8"))


def test_plan_nimmt_den_test_der_erst_danach_gilt(git_repo, modell, tmp_path):  # noqa: F811
    """Bis S127: „vor der Stufe rot“, und nach drei solchen Antworten hielt der Plan an."""
    a, s = _bestand(git_repo)
    alt = (git_repo / "tests/test_text.py").read_text(encoding="utf-8")
    nur_neu = alt.replace("== 'alt'", "== 'neu'")
    modell.antworten = [f"{Z}python\n{nur_neu}{Z}\n"]
    vorlage = f"**Umsetzung:** der neue Gruß.\n\n{Z}python\ndef gruss():\n    return 'neu'\n{Z}\n"
    angepasst = {}
    code, satz = planer.bestand_pruefen(git_repo, a, "http://x", tmp_path / "notizen", [s], [vorlage], s, angepasst)
    assert code == 0 and angepasst == {"tests/test_text.py": nur_neu}, satz
    anfrage, = modell.anfragen
    assert "Ein geänderter Fall prüft, was nach der Stufe gilt; der alte Code muss ihn nicht mehr bestehen." in anfrage
    assert "fällt es ganz weg, prüft er, dass es nicht mehr da ist" in anfrage
    assert "Jede Prüfung im Fall, die auch danach gilt, bleibt Zeichen für Zeichen." in anfrage


def _frage(a, schnitt, texte, s):
    return planer.anfrage_bestand(a, schnitt, texte, s, "tests/test_start.py", UMZUG, ["test_anfahrt"], "rot")


def test_die_anfrage_zeigt_die_neuen_seiten_aus_frueheren_stufen():
    """Ohne sie suchte das Modell in einer Probe einen Satz in einer Zeile, den die neue Seite über drei umbrach."""
    schnitt = [_stufe(1, "src/anfahrt.html"), _stufe(2, "src/logik/brot.js"), _stufe(3, "src/index.html", neu=False),
               _stufe(4, "src/stil/style.css", neu=False), _stufe(5, "src/preise.html")]
    texte = [f"**Umsetzung:** x.\n\n{Z}{art}\n{code}{Z}\n" for art, code in (
        ("html", SEITE), ("js", "export const a = 1;\n"), ("html", OHNE), ("css", "a {}\n"), ("html", "<p>Preise</p>\n"))]
    a = {"rumpf": "Die Anfahrt zieht um.", "sprache": JS}
    start, stil = (_frage(a, schnitt, texte, s) for s in schnitt[2:4])
    assert re.findall("=== NEU AUS EINER FRÜHEREN STUFE: (.*) ===", start) == ["src/anfahrt.html"]
    assert f"{Z}html\n{SEITE}{Z}\n" in start and "export const" not in start and "Preise" not in start
    assert "NEU AUS EINER FRÜHEREN STUFE" not in stil
    gross = [texte[0].replace("Bus 7", "Bus 7 " * 60000), *texte[1:]]
    assert _frage(a, schnitt, gross, schnitt[2]) == start.replace(start[start.index("=== NEU AUS"):start.index(
        "=== DER ALTE TEST")], ""), "passt sie nicht hinein, fragt das Kit wie bisher"


def test_auch_der_bau_fragt_mit_den_saetzen_fuer_eine_seite(git_repo):
    """nachtrag (Welle S127) kannte die Sprache nicht; in Python fehlen die Sätze über die Seite."""
    _schreibe(git_repo, "plans/team-kaskade-2-x/auftrag.md", "**Plan:** x\n\n---\nDie Anfahrt zieht um.\n")
    auftrag = SimpleNamespace(plan="plans/team-kaskade-2-x.md", abnahme=[], bestand=[])
    for stack, dabei in (("js", True), ("python", False)):
        _schreibe(git_repo, "werkbank.toml", f'[techstack]\nstack = "{stack}"\n')
        a, _ = nachtrag.genannte(git_repo, auftrag)
        assert ('assert lauf.alle("#weg") == []' in _frage(a, [], ["x"], _stufe(1, "src/index.html"))) is dabei, stack


def test_bau_baut_eine_stufe_mit_einem_test_der_erst_danach_gilt(git_repo, tmp_path):
    """bau fährt den Bestand mit der alten Fassung, legt dann die neue hin und committet sie mit der Stufe."""
    _bau_projekt(git_repo, mit_bestand=True)
    nur_neu = ALT.replace("assert add(2, 3) == -1", "assert add(2, 3) == 5")
    _schreibe(git_repo, "plans/plan/stufe-1/tests/test_alt.py", nur_neu)
    _git(git_repo, "commit", "-qam", "der angepasste Test gilt erst nach der Stufe")
    r = _bau(tmp_path, git_repo)
    assert r.returncode == 0, r.stderr[-2000:]
    assert (git_repo / "tests/test_alt.py").read_text(encoding="utf-8") == nur_neu
    assert set(_git(git_repo, "show", "--name-only", "--format=", "HEAD").split()) == {
        "src/rechner.py", "tests/test_neu.py", "tests/test_alt.py"}
    assert _git(git_repo, "status", "--short") == ""


def test_scheitert_die_stufe_liegt_der_alte_test_wieder_da(git_repo, tmp_path):
    _bau_projekt(git_repo, mit_bestand=True)
    _schreibe(git_repo, "plans/plan/stufe-1/tests/test_alt.py", ALT.replace("== -1", "== 5"))
    _git(git_repo, "commit", "-qam", "der angepasste Test gilt erst nach der Stufe")
    falsch = "datei: src/rechner.py\n<<<<<<< SEARCH\n    return a - b\n=======\n    return a * a\n>>>>>>> REPLACE\n"
    r = _bau(tmp_path, git_repo, antworten=(falsch,) * 5)
    assert r.returncode == 6, r.stderr[-2000:]
    assert (git_repo / "tests/test_alt.py").read_text(encoding="utf-8") == ALT
    assert _git(git_repo, "status", "--short") == ""


# --- mehrere alte Tests zugleich ----------------------------------------------------------------------------------------

DREI = ("tests/test_a.py", "tests/test_b.py", "tests/test_c.py")


class _Modell(zugleich_attrappe.Modell):
    def geduld(self, frage):
        return 20

    def text(self, frage):
        datei, = re.findall(r"=== DER ALTE TEST (\S+) ===", frage)
        alt, = re.findall(rf"=== DER ALTE TEST {re.escape(datei)} ===\n{Z}python\n(.*?){Z}", frage, re.S)
        return f"{Z}python\n{alt.replace('alt', 'neu')}{Z}\n"


@pytest.mark.parametrize("plaetze", [1, 3])
def test_mehrere_alte_tests_einer_stufe_zugleich(git_repo, tmp_path, monkeypatch, plaetze):
    """Jede Frage einmal, mit Plätzen alle drei auf einmal, und dasselbe Ergebnis wie nacheinander."""
    _schreibe(git_repo, "pyproject.toml", '[tool.pytest.ini_options]\npythonpath = ["src"]\n')
    _schreibe(git_repo, "src/text.py", "def gruss():\n    return 'alt'\n")
    for datei in DREI:
        _schreibe(git_repo, datei, "import text\n\n\ndef test_gruss():\n    assert text.gruss() == 'alt'\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "stand")
    rumpf = "## Lage\n\n" + "".join(f"- Geänderte Datei: {d}\n" for d in DREI)
    a = {"plan": "plans/team-kaskade-3-text.md", "text": rumpf, "rumpf": rumpf, "sprache": planer.PY}
    s = {"nr": 1, "titel": "Gruß", "datei": "src/text.py", "neu": False, "funktionen": ["gruss"]}
    modell = _Modell(dauer=0.03)  # noqa: F811
    modell.treffen, zugleich_attrappe.Sitzung.offen = plaetze, 0
    monkeypatch.setattr(lmrest, "auftrag", modell)
    monkeypatch.setattr(lmsteuerung, "Sitzung", zugleich_attrappe.Sitzung)
    monkeypatch.setenv("WERKBANK_ZUGLEICH", str(plaetze))
    vorlage, angepasst = f"**Umsetzung:** neu.\n\n{Z}python\ndef gruss():\n    return 'neu'\n{Z}\n", {}
    with zugleich.betrieb("http://x"):
        code, satz = planer.bestand_pruefen(git_repo, a, "http://x", tmp_path / "notizen", [s], [vorlage], s, angepasst)
    assert code == 0 and s["bestand"] == sorted(angepasst) == list(DREI), satz
    assert all("== 'neu'" in text for text in angepasst.values())
    assert len(modell.fragen) == 3 and modell.zugleich == plaetze
