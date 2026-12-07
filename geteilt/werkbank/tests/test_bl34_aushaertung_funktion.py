"""Abnahme K26, Stufe 3: funktion_pruefen meldet je Stufe einen Namen in funktion, der weder oberster Ebene in einer
.py-Datei aus aendern steht noch in einer Python-Vorlage des Plans mit def, class oder name = beginnt (Fehler), und eine
Stufe, die eine .py-Datei ändert und keine Zeile funktion hat (Hinweis). Unter tmp_path."""
import aushaertung

PLAN = "plans/team-kaskade-9-probe.md"
KOPF = ("# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n**Typ:** Bau\n**Stufen:** 1–3\n"
        "**Auftrag:** Probe\n**Vorbild:** keins\nRALPH_CAP=3\nBUDGET_EMPFEHLUNG_USD=10\n\n---\n")
STUFE = "\n## Stufe {n} — Titel {n}\n\n{text}\n\n```bauauftrag\n{zaun}```\n"
MODUL = "import os\n\nGRENZE = 3\n\n\ndef f():\n    pass\n\n\nclass K:\n    def m(self):\n        pass\n"
VORLAGE = "```python\ndef neu(x):\n    return x\n\n\nWERT = 1\n```"


def _plan(wurzel, zaeune, texte=("Text.", "Text.", "Text.")):
    (wurzel / "plans").mkdir(exist_ok=True)
    (wurzel / "src").mkdir(exist_ok=True)
    (wurzel / "src" / "modul.py").write_text(MODUL, encoding="utf-8")
    (wurzel / "doku.md").write_text("x\n", encoding="utf-8")
    teile = [STUFE.format(n=n, text=t, zaun=z) for n, (t, z) in enumerate(zip(texte, zaeune), 1)]
    (wurzel / PLAN).write_text(KOPF + "".join(teile), encoding="utf-8")


def test_bekannte_namen_aus_datei_und_vorlage(tmp_path):
    _plan(tmp_path, ["aendern: src/modul.py\nfunktion: f\nfunktion: K\nfunktion: GRENZE\nabnahme: tests/test_a.py\n",
                     "aendern: src/modul.py\nfunktion: neu\nfunktion: WERT\nabnahme: tests/test_b.py\n",
                     "aendern: doku.md\nabnahme: tests/test_c.py\n"],
          texte=("Text.", VORLAGE, "Text."))
    assert aushaertung.funktion_pruefen(tmp_path, PLAN) == ([], [])


def test_unbekannter_name_ist_ein_fehler_auch_eine_methode(tmp_path):
    _plan(tmp_path, ["aendern: src/modul.py\nfunktion: g\nabnahme: tests/test_a.py\n",
                     "aendern: src/modul.py\nfunktion: m\nabnahme: tests/test_b.py\n",
                     "aendern: src/modul.py\nfunktion: f\nabnahme: tests/test_c.py\n"])
    fehler, hinweise = aushaertung.funktion_pruefen(tmp_path, PLAN)
    assert fehler == ["Stufe 1: funktion g steht in keiner Datei aus aendern und in keiner Vorlage",
                      "Stufe 2: funktion m steht in keiner Datei aus aendern und in keiner Vorlage"]
    assert hinweise == []


def test_py_ohne_funktion_ist_ein_hinweis(tmp_path):
    _plan(tmp_path, ["aendern: src/modul.py\nabnahme: tests/test_a.py\n",
                     "aendern: src/modul.py\nfunktion: f\nabnahme: tests/test_b.py\n",
                     "aendern: doku.md\nabnahme: tests/test_c.py\n"])
    assert aushaertung.funktion_pruefen(tmp_path, PLAN) == (
        [], ["Stufe 1: ändert src/modul.py ohne Zeile funktion (kein Zaun, keine Teile)"])
