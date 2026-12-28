"""Welle S93 (Kit-BL-668, Kit-BL-669): Ein Beweis, den kein Fix grün machen kann, ist keiner.

DER ANLASS (2026-12-28, nachts, dritte Kaskade der Probe-Todoliste)
    Marv behauptete, wer schnell zweimal auf „Anlegen“ tippt, bekomme zwei Listen. Sein Test drückte zweimal
    hintereinander. Die Brücke wartet nach jedem Druck, bis die App ruhig ist: Der Dialog war da schon zu, wie gewollt,
    und der zweite Druck fand den Knopf nicht mehr. Der Test war also rot, weil die App das Richtige tat. Frank
    probierte es drei Mal. Axel nannte den Test als Ursache und legte dann denselben Test noch einmal hin; das Kit nahm
    ihn an, weil er mit einem Versuch grün war, der den Dialog offen ließ und vier andere Tests brach.

WAS DER OWNER SAGTE
    „Vor allem was erheblich Verzögerungen wie heute angeht, und allgemeine unnötige Verzögerungen, das ist
    selbstredend zu beheben.“

GEPRÜFT
    BL-668: Die Werkbank zählt so einen Test nicht als rot, und der Testschreiber liest, wie es geht (mal=2). Was die
        Brücke dabei tut, prüft test_bl396_s92_flutterbruecke.py an einer echten App.
    BL-669: Axels neuer Test zählt nur, wenn er mit einem von Franks Versuchen grün ist, den der alte Test ablehnte.
"""
import subprocess
from types import SimpleNamespace

import abnahmetest
import axel
import bauauftrag
import bausteine
import frank
import pytest

ZU = ("„Anlegen“ stand in einem Dialog oder auf einer Seite, und die hat der Druck davor geschlossen; ein zweiter "
      'Druck prüft so nichts. Zweimal schnell hintereinander, wie ein Mensch doppelt tippt: '
      'a.druecke("Anlegen", mal=2)')
MARVS_TEST = """from flutterbruecke import merker, zeige


def test_doppeltippen():
    with zeige("src/oberflaeche/neue_liste.dart", "NeueListe", onAnlegen=merker("anlegen")) as a:
        a.druecke("Anlegen")
        a.druecke("Anlegen")
        assert a.aufrufe["anlegen"] == [["Test"]]
"""
# Eine Brücke ohne Flutter: Sie sagt beim zweiten Druck, was die echte sagt.
ATTRAPPE = '''"""Attrappe."""
from contextlib import contextmanager


class BrueckenFehler(ValueError):
    pass


def merker(name):
    return name


class _App:
    def __init__(self):
        self.aufrufe, self.offen = {"anlegen": []}, True

    def druecke(self, was, mal=1):
        if not self.offen:
            raise FEHLER
        self.offen = False
        self.aufrufe["anlegen"].append(["Test"])


@contextmanager
def zeige(datei, name, **teile):
    yield _App()
'''


def _sichern(ordner, dateien):
    for name, inhalt in dateien.items():
        (ordner / name).parent.mkdir(parents=True, exist_ok=True)
        (ordner / name).write_text(inhalt, encoding="utf-8", newline="\n")
    for zeile in (["add", "-A"], ["commit", "-q", "-m", "projekt"]):
        subprocess.run(["git", "-C", str(ordner), *zeile], check=True, capture_output=True)
    return ordner


# --- BL-668 ----------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("fehler, rot", [
    (f"BrueckenFehler({ZU!r})", False),
    ("AssertionError('„Anlegen“ ist nicht zu sehen; zu sehen: „noch 0“')", True)])
def test_ein_druck_ins_leere_ist_kein_beweis(git_repo, fehler, rot):
    """Hat sich der Dialog geschlossen, liegt es am Test; ist der Knopf auf derselben Seite weg, zählt er wie bisher."""
    projekt = _sichern(git_repo, {"src/main.dart": "void main() {} // Anlegen\n", "tests/conftest.py": "",
                                  "tests/flutterbruecke.py": ATTRAPPE.replace("FEHLER", fehler)})
    ziel = "tests/test_hm2_neue_liste.py"
    erg = frank._laufen(projekt, MARVS_TEST.encode("utf-8"), ziel)
    grund = frank.nicht_rot(projekt, MARVS_TEST, erg, "- **Realität**: „Anlegen“ zählt doppelt.")
    assert erg["code"] == 1
    if rot:
        assert grund is None
    else:
        assert "scheitert an sich selbst" in grund and "mal=2" in grund, "der nächste Versuch weiß, wie es geht"


def test_der_testschreiber_kennt_das_doppeltippen():
    regel = abnahmetest.REGELN_FLUTTER
    assert "mal=2" in regel and "doppelt tippt" in regel
    assert "mal=2" in frank.testschreiber(["src/oberflaeche/neue_liste.dart"])


# --- BL-669 ----------------------------------------------------------------------------------------------------------

ZIEL = "tests/test_hm2_tuer.py"
TUER = "def druecke(zustand):\n    zustand['aufrufe'] += 1\n    zustand['offen'] = False\n"
KASKADE = "from tuer import druecke\n\n\ndef test_zu():\n    z = {'aufrufe': 0, 'offen': True}\n    druecke(z)\n" \
          "    assert not z['offen']\n"


def _test(*zeilen):
    return ("from tuer import druecke\n\n\ndef test_doppelt():\n    z = {'aufrufe': 0, 'offen': True}\n"
            + "".join(f"    {z}\n" for z in zeilen))


# verlangt, dass die Tür für einen zweiten Druck noch offen ist
ALT = _test("druecke(z)", "assert z['offen'], 'Anlegen ist nicht zu sehen'", "druecke(z)", "assert z['aufrufe'] == 1")
OFFEN = ("datei: src/tuer.py\n<<<<<<< SEARCH\n    zustand['aufrufe'] += 1\n    zustand['offen'] = False\n=======\n"
         "    zustand['aufrufe'] = 1\n>>>>>>> REPLACE")  # Franks Versuch, der die Tür nie schließt
SPERRE = ("datei: src/tuer.py\n<<<<<<< SEARCH\n    zustand['aufrufe'] += 1\n=======\n    if zustand['offen']:\n"
          "        zustand['aufrufe'] += 1\n>>>>>>> REPLACE")  # der richtige
RICHTIG = _test("druecke(z)", "druecke(z)", "assert z['aufrufe'] == 1", "assert not z['offen']")
ANDERS = ALT.replace("Anlegen ist nicht zu sehen", "der Knopf fehlt")


@pytest.fixture
def projekt(git_repo):
    ini = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
    return _sichern(git_repo, {"pyproject.toml": ini, "src/tuer.py": TUER, "tests/test_k1_stufe1.py": KASKADE})


def _pruefe(projekt, test, versuche, alt=ALT):
    pruefen, treffer = axel.pruefer(projekt, ZIEL, None, versuche, ["src/tuer.py"], [], alt=alt)
    fehler = pruefen(test)
    assert bausteine.unsauber(projekt) == [] and not (projekt / ZIEL).exists()
    assert (projekt / "src/tuer.py").read_text(encoding="utf-8") == TUER
    return fehler, treffer


@pytest.mark.parametrize("test", [ALT, ANDERS], ids=["derselbe Test", "anders geschrieben, prüft dasselbe"])
def test_ein_neuer_test_der_nichts_neues_annimmt(projekt, test):
    fehler, treffer = _pruefe(projekt, test, [(1, SPERRE, ""), (2, OFFEN, "")])
    assert len(fehler) == 1 and "nur mit Franks Versuch 2 grün, und mit dem war es schon der alte Test" in fehler[0]
    assert "laut Akte" in fehler[0] and treffer == {}


def test_ein_neuer_test_der_den_richtigen_versuch_annimmt(projekt):
    assert _pruefe(projekt, RICHTIG, [(1, OFFEN, ""), (2, SPERRE, "")]) == ([], {"versuch": 2})


def test_ein_versuch_den_beide_annehmen_verdeckt_keinen_spaeteren(projekt):
    """Der neue Test ist mit Versuch 1 grün, wie der alte, und mit Versuch 2, den der alte ablehnte: Der zählt."""
    locker = _test("druecke(z)", "druecke(z)", "assert z['aufrufe'] == 1")
    assert _pruefe(projekt, locker, [(1, OFFEN, ""), (2, SPERRE, "")]) == ([], {"versuch": 2})


def test_axel_legt_denselben_test_nicht_noch_einmal_hin(projekt, monkeypatch):
    """Der ganze Weg: Die Akte nennt den Test, der Testschreiber liefert ihn wieder. So geht der Fund an den Menschen
    statt noch einmal an Frank."""
    buch = ("# Beutebuch\n\n## Funde\n\n### HM-2 — `druecke`: doppelt\n- **Status**: an Axel übergeben\n"
            "- **Reproschritte**: `src/tuer.py` `druecke` zweimal.\n- **Erwartung**: einmal gezählt.\n"
            f"- **Reproducer-Test**: `{ZIEL}`\n")
    f, plan = frank.fund(buch, "HM-2"), frank.plan_pfad("HM-2")
    _sichern(projekt, {frank.BEUTEBUCH: buch, plan: frank.plan_text(f, ["src/tuer.py"], []),
                       frank.quelle_pfad("HM-2", ZIEL): ALT})
    akte = axel.lies_akte(f"### Ursache\nTest {ZIEL}: Er verlangt eine offene Tür.\n### Warum Franks Versuche "
                          "scheiterten\nx\n### Fix-Plan\n1. y\n")
    leer = dict.fromkeys(("prompt_token", "ausgabe_token", "denk_token", "einlesen_s", "erzeugen_s"), 0)
    runden = []

    def schreiben(*_, pruefen, **__):
        runden.append(pruefen(ALT))
        return {"text": None if runden[-1] else ALT, "fehler": runden[-1], "versuche": 1, **leer}

    monkeypatch.setattr(abnahmetest, "test_schreiben", schreiben)
    sitzung = SimpleNamespace(modell=lambda name: 0.0)
    ziel, text, zeile = axel.neuer_test(projekt, "http://x", sitzung, f, bauauftrag.lies(projekt, plan, 1), akte, ALT,
                                        [(1, SPERRE, ""), (2, OFFEN, "")])
    assert (ziel, text) == (None, None) and len(runden) == axel.TEST_RUNDEN
    assert zeile.startswith("kein neuer Test: Der Test ist nur mit Franks Versuch 2 grün"), zeile


def test_ohne_den_alten_test_gilt_was_vorher_galt(projekt):
    assert _pruefe(projekt, ALT, [(1, OFFEN, "")], alt="") == ([], {"versuch": 1})
