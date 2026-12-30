"""Welle S117 (Kit-BL-751): Ein Test für einen Fund verlangt nur, was der Code erfüllen kann, und er ist kurz.

DER ANLASS
    Zwei Funde in der ersten Kaskade eines Programms in PowerShell (Kit-BL-636). Im einen suchte der Test die Farbe einer
    Meldung als Steuerzeichen im Text; die Brücke gibt nie welche aus, also war er mit jedem Fix rot, und vier Versuche
    von Frank kosteten eine Viertelstunde. Der andere schachtelte seine Eingabe so tief, dass er 21 Sekunden brauchte,
    und seitdem dauert jeder Lauf aller Tests siebenmal so lang.

WAS HIER GEPRUEFT WIRD
    (1) Steuerzeichen für Farben in einem Test mit pwshbruecke gehen ohne Lauf zurück, mit dem Weg über lauf.rot.
    (2) Der Testschreiber und sein Gegenleser kennen lauf.rot.
    (3) Ein roter Test, der zu lange braucht, geht einmal zurück; kommt kein schnellerer, gilt er.
"""
import shutil
import subprocess

import pytest

import abnahmetest
import bausteine
import frank
import pwshteile
from attrappe_server import Attrappe, stueck
from modellwahl import MODELL_TURBO

FARBE_IM_TEXT = ("from pwshbruecke import bediene\n\n\ndef test_a():\n    lauf = bediene('src/oberflaeche/m.ps1', 'Start-M', "
                 "eingabe=['x'])\n    assert {} in lauf.ausgabe\n")
GUT = ("from pwshbruecke import bediene\n\n\ndef test_a():\n    lauf = bediene('src/oberflaeche/m.ps1', 'Start-M', "
       "eingabe=['x'])\n    assert 'geht nicht' in lauf.rot\n")


# --- (1) Farben ------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("text", [r"'\033[31m'", r"'\x1b[31mgeht nicht\x1b[0m'", r"'\x1b[1;91m'", "'[31m'", r"r'\[31m'[2:]"])
def test_steuerzeichen_gehen_zurueck(text):
    assert abnahmetest.farbfehler(FARBE_IM_TEXT.format(text)) == [abnahmetest.FARBE]


@pytest.mark.parametrize("test", [
    GUT, FARBE_IM_TEXT.format("'[31]'"), FARBE_IM_TEXT.format("'Platz 31m'"),
    FARBE_IM_TEXT.format(r"'\x1b[31m'").replace("pwshbruecke", "phpbruecke"),
    FARBE_IM_TEXT.format(r"'\x1b[31m'").replace("def ", "def def "),
], ids=["lauf.rot", "Klammern", "Meter", "andere Bruecke", "kein Python"])
def test_sonst_nichts(test):
    assert abnahmetest.farbfehler(test) == []


def _strom(text):
    return [stueck({"content": text}), stueck({}, finish="stop"),
            stueck(usage={"prompt_tokens": 100, "completion_tokens": 20, "completion_tokens_details": {"reasoning_tokens": 5}}),
            b"data: [DONE]\n\n"]


def test_der_testschreiber_erfaehrt_es_ohne_lauf(tmp_path):
    (tmp_path / "src/oberflaeche").mkdir(parents=True)
    (tmp_path / "src/oberflaeche/m.ps1").write_text("function Start-M { }\n", encoding="utf-8")
    (tmp_path / "werkbank.toml").write_text('[techstack]\nstack = "pwsh"\n', encoding="utf-8")
    (tmp_path / "tests").mkdir()
    shutil.copy(pwshteile.HELFER.parent / "pwshbruecke.py", tmp_path / "tests")
    falsch, gelaufen = FARBE_IM_TEXT.format(r"'\x1b[31mgeht nicht'"), []
    with Attrappe("drehbuch", drehbuch=[_strom(t) for t in (falsch, GUT, "OK")]) as a:
        erg = abnahmetest.test_schreiben(a.url, MODELL_TURBO, "Schreib den Test.\n", aufgabe="Es zeigt „geht nicht“ in Rot.",
                                         wurzel=tmp_path, pruefen=lambda t: gelaufen.append(t) or [])
        zweite = a.anfragen[1]["koerper"]["messages"][0]["content"][0]["text"]
    assert (erg["text"], erg["versuche"], gelaufen) == (GUT, 2, [GUT])
    assert "Was rot dasteht, ist lauf.rot" in zweite, "der Grund steht in der zweiten Anfrage"


# --- (2) wer lauf.rot kennt ------------------------------------------------------------------------------------------

def test_testschreiber_und_gegenleser_kennen_lauf_rot():
    for text in (abnahmetest.REGELN_PWSH, frank.TESTSCHREIBER_PWSH):
        assert "Was rot dasteht, ist lauf.rot" in text and "Einen englischen Satz verlangt er nie" in text
        assert "Keine Eingabe des Menschen beendet das Programm, nur der Punkt dafür" in text
    satz = abnahmetest.anfrage_gegenleser("Es zeigt „x“ in Rot.", GUT, frank.GEGENLESER)
    assert "Wer dort einen Text prüft, hat die Farbe geprüft" in satz
    assert "die Farbe geprüft" not in abnahmetest.anfrage_gegenleser("x", GUT.replace("pwshbruecke", "phpbruecke"), "V")


# --- (3) Tests, die zu lange brauchen ----------------------------------------------------------------------------------

BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Frank übergeben\n"
        "- **Erwartung**: 5.\n- **Ort des Fixes**: `src/rechner.py` (`add`)\n"
        "- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
ZIEL, QUELLE = "tests/test_hm7_add.py", "plans/frank/hm-7/stufe-1/tests/test_hm7_add.py"
LANG = "import rechner\n\n\ndef test_add():\n    # lang\n    assert rechner.add(2, 3) == 5\n"
KURZ = LANG.replace("lang", "kurz")


@pytest.fixture
def projekt(git_repo):
    for name, inhalt in {"pyproject.toml": '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n',
                         "src/rechner.py": "def add(a, b):\n    return a - b\n", "plans/beutebuch.md": BUCH}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "projekt"], check=True, capture_output=True)
    return git_repo


def test_die_abnahme_nennt_die_sekunden_je_test(projekt):
    (projekt / "tests").mkdir()
    (projekt / ZIEL).write_text("import time\n\n\ndef test_a():\n    time.sleep(0.3)\n\n\ndef test_b():\n    pass\n",
                                encoding="utf-8")
    dauer = bausteine.abnahme(projekt, [ZIEL])["dauer"]
    assert set(dauer) == {"test_a", "test_b"} and 0.3 <= dauer["test_a"] < 5 and dauer["test_b"] < 0.3


def test_die_grenze():
    assert frank.zu_langsam({"dauer": {"test_a": frank.LANGSAM_S}}) is None and frank.zu_langsam({}) is None
    satz = frank.zu_langsam({"dauer": {"test_a": 0.1, "test_b": 21.4}})
    assert satz.startswith("test_b ist rot, wie er soll, braucht aber 21 Sekunden") and "kleineren Wert" in satz


def _langsam(monkeypatch, **sekunden):
    """Jeder Lauf dauert, was der Kommentar im Test sagt."""
    echt = frank._laufen

    def laufen(wurzel, inhalt, ziel):
        erg = echt(wurzel, inhalt, ziel)
        wort = next(w for w in sekunden if f"# {w}".encode() in inhalt)
        return {**erg, "dauer": {"test_add": sekunden[wort]}}
    monkeypatch.setattr(frank, "_laufen", laufen)


def test_ein_langsamer_test_geht_einmal_zurueck(projekt, monkeypatch):
    _langsam(monkeypatch, lang=21, kurz=1)
    pruefen = frank._pruefer(projekt, ZIEL)
    assert "braucht aber 21 Sekunden" in pruefen(LANG)[0] and pruefen.langsam == LANG
    assert pruefen(LANG) == [], "beim zweiten Mal gilt er"
    pruefen = frank._pruefer(projekt, ZIEL)
    assert pruefen(KURZ) == [] and pruefen.langsam is None
    gruen = LANG.replace("== 5", "== -1")
    assert "Sekunden" not in frank._pruefer(projekt, ZIEL)(gruen)[0], "zuerst zählt, ob er rot ist"


def test_flutter_baut_erst_die_app(projekt, monkeypatch):
    _langsam(monkeypatch, lang=45)
    (projekt / "werkbank.toml").write_text('[techstack]\nstack = "flutter"\n', encoding="utf-8")
    assert frank._pruefer(projekt, ZIEL)(LANG) == []


@pytest.mark.parametrize("danach, gilt", [(KURZ, KURZ), (None, LANG)], ids=["ein schnellerer", "keiner"])
def test_kommt_kein_schnellerer_gilt_der_langsame(projekt, monkeypatch, danach, gilt):
    _langsam(monkeypatch, lang=21, kurz=1)

    def schreibe(wurzel, plan, stufe, pruefen=None, **_):
        assert pruefen(LANG)
        if danach is None:
            return {"code": 7, "geschrieben": [], "uebersprungen": [], "fehler": ["der Gegenleser lehnt ihn ab"]}
        assert pruefen(danach) == []
        (wurzel / QUELLE).parent.mkdir(parents=True, exist_ok=True)
        (wurzel / QUELLE).write_text(danach, encoding="utf-8", newline="\n")
        return {"code": 0, "geschrieben": [QUELLE], "uebersprungen": [], "fehler": []}
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", schreibe)
    f = frank.fund(BUCH, "HM-7")
    code, meldung = frank.auftrag_anlegen(projekt, f, *frank.pruefe(f, projekt))
    assert (code, meldung) == (0, "") and (projekt / QUELLE).read_text(encoding="utf-8") == gilt
    assert bausteine.unsauber(projekt) == []


def test_ein_anderer_fehler_nimmt_nicht_den_langsamen(projekt, monkeypatch):
    """Exit 4 heißt: LM Studio ist weg. Dann hält der Lauf an, wie bisher."""
    _langsam(monkeypatch, lang=21)
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", lambda *a, pruefen=None, **k: pruefen(LANG) and {
        "code": 4, "geschrieben": [], "uebersprungen": [], "fehler": ["keine Antwort"]})
    f = frank.fund(BUCH, "HM-7")
    code, meldung = frank.auftrag_anlegen(projekt, f, *frank.pruefe(f, projekt))
    assert code == 4 and "keine Antwort" in meldung and not (projekt / QUELLE).exists()
