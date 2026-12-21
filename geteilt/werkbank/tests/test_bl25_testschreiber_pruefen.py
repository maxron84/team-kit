"""Abnahme K22, Stufe 4 (BL-25): test_schreiben nimmt eine eigene Vorlage für den Gegenleser und eine Prüfung
pruefen, die nach Form, Importen und Gegenleser im selben Versuch läuft; ein Grund daraus gibt einen neuen
Versuch. Ohne Karte: Server-Attrappe."""
import abnahmetest
import abschluss
from attrappe_server import Attrappe, stueck
from modellwahl import MODELL_TURBO

ANFRAGE = "Schreib den Reproducer-Test.\n"
AUFGABE = "`f()` liefert 1."
GUT = "import modul\n\n\ndef test_eins():\n    assert modul.f() == 1\n"
SELBST = "import modul\n\n\ndef test_eins():\n    assert modul.f() / 'x' == 1\n"
GEGENLESER = "EIGENER GEGENLESER"
EINWAND = 'test_eins: "`f()` liefert 1." Grund'


def _strom(text):
    return [stueck({"content": text}), stueck({}, finish="stop"),
            stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                          "completion_tokens_details": {"reasoning_tokens": 5}}),
            b"data: [DONE]\n\n"]


def _wurzel(tmp_path):
    w = tmp_path / "w"
    (w / "src").mkdir(parents=True)
    (w / "src" / "modul.py").write_text("def f():\n    return 0\n", encoding="utf-8")
    (w / "pyproject.toml").write_text('[tool.pytest.ini_options]\npythonpath = ["src"]\n',
                                      encoding="utf-8")  # S63 (Kit-BL-550): wie die Karte tests.md
    return w


def _schreiben(antworten, **extra):
    with Attrappe("drehbuch", drehbuch=[_strom(t) for t in antworten]) as a:
        erg = abnahmetest.test_schreiben(a.url, MODELL_TURBO, ANFRAGE, **extra)
        anfragen = list(a.anfragen)
    return erg, [x["koerper"]["messages"][0]["content"][0]["text"] for x in anfragen]


def test_eigene_vorlage_fuer_den_gegenleser(tmp_path):
    erg, texte = _schreiben([GUT, "OK"], aufgabe=AUFGABE, wurzel=_wurzel(tmp_path), gegenleser=GEGENLESER)
    assert (erg["text"], erg["versuche"]) == (GUT, 1)
    assert texte[1] == abnahmetest.anfrage_gegenleser(AUFGABE, GUT, GEGENLESER)


def test_grund_aus_pruefen_gibt_einen_neuen_versuch(tmp_path):
    gesehen = []

    def pruefen(test):
        gesehen.append(test)
        return ["Der Test scheitert an sich selbst"] if test == SELBST else []

    erg, texte = _schreiben([SELBST, "OK", GUT, "OK"], aufgabe=AUFGABE, wurzel=_wurzel(tmp_path), pruefen=pruefen)
    assert (erg["text"], erg["versuche"], len(texte)) == (GUT, 2, 4)
    assert gesehen == [SELBST, GUT]
    assert texte[2] == abschluss.wiederholung_menschen(ANFRAGE, SELBST.strip(), ["Der Test scheitert an sich selbst"],
                                                       MODELL_TURBO)


def test_pruefen_laeuft_erst_nach_dem_gegenleser(tmp_path):
    gesehen = []
    erg, _ = _schreiben([GUT, EINWAND, GUT, "OK"], aufgabe=AUFGABE, wurzel=_wurzel(tmp_path),
                        pruefen=lambda test: gesehen.append(test) or [])
    assert (erg["text"], erg["versuche"], gesehen) == (GUT, 2, [GUT])


def test_drei_mal_nicht_rot_ist_kein_test(tmp_path):
    erg, _ = _schreiben([SELBST, "OK"] * 3, aufgabe=AUFGABE, wurzel=_wurzel(tmp_path),
                        pruefen=lambda test: ["nicht rot"])
    assert (erg["text"], erg["fehler"], erg["versuche"]) == (None, ["nicht rot"], 3)


def test_ohne_pruefen_wie_bisher(tmp_path):
    erg, texte = _schreiben([SELBST, "OK"], aufgabe=AUFGABE, wurzel=_wurzel(tmp_path))
    assert (erg["text"], erg["versuche"], len(texte)) == (SELBST, 1, 2)
    assert texte[1] == abnahmetest.anfrage_gegenleser(AUFGABE, SELBST)
