"""Skizze H, Welle S74 (Kit-BL-394): die Probe einer Sprache mit dem lokalen Modell.

DER ANLASS
    Der Owner nach Welle S8 zum Vorschlag, vor jeder neuen Sprache fünf bis zehn typische Aufgaben über die Werkbank
    laufen zu lassen, wörtlich: „Vorschlag angenommen.“ Am 2026-12-22 nach `Feld L`: „Ich denke als nächstes kommt das
    Frontend lastige dran oder was meinst du?“ und, nach der Installation von Node.js, „Du darfst jetzt anfangen und
    der PC bleibt an.“ Die Probe für HTML, CSS und JS (Kit-BL-395) ist die erste.
"""
import contextlib
import json
import shutil
from pathlib import Path
from types import SimpleNamespace

import pytest

import openrouter
import probe
import werkbank

NODE = pytest.mark.skipif(shutil.which("node") is None, reason="Node.js fehlt (die Probe für JS braucht es)")
JS = probe.aufgaben("js")
LOESUNGEN = probe.PROBEN / "js" / "loesungen"


def test_die_aufgaben_fuer_js():
    assert [a["name"] for a in JS] == ["01-gitter", "02-nachbarn", "03-setze", "04-zaehle", "05-zeichne", "06-klick",
                                       "07-seite", "08-stil", "09-test-schreiben", "10-fehler-beheben"]
    for a in JS:
        assert a["titel"] and a["ziel"] and a["befehl"] and a["auftrag"], a["name"]
        assert a["pruefungen"] or a["ziel"] not in a["dateien"] or a["name"] == "10-fehler-beheben", a["name"]
    assert probe.sprachen() == ["flutter", "js", "php", "pwsh"]  # S80 (Kit-BL-582): dazu PHP; S92: Flutter; S109: PowerShell


@NODE
@pytest.mark.parametrize("aufgabe", JS, ids=[a["name"] for a in JS])
def test_jede_aufgabe_ist_mit_ihrer_loesung_gruen_und_ohne_rot(aufgabe):
    loesung = next(LOESUNGEN.glob(aufgabe["name"] + ".*")).read_text(encoding="utf-8")
    ort = probe._ort(aufgabe)
    try:
        gruen, ausgabe = probe.pruefen(aufgabe, loesung, ort)
        assert gruen, ausgabe[-1500:]
        rot, _ = probe.pruefen(aufgabe, aufgabe["dateien"].get(aufgabe["ziel"], ""), ort)
        assert not rot, "ohne Lösung (oder mit dem Code von vorher) muss die Prüfung rot sein"
    finally:
        shutil.rmtree(ort, ignore_errors=True)


def test_eine_aufgabe_in_form(tmp_path):
    (tmp_path / "x").mkdir()
    (tmp_path / "x" / "01-a.md").write_text(
        "# Titel\nZiel: src/a.js\nBefehl: node --test t.js\n\n## Auftrag\n\nTu es.\n\n## Datei src/b.js\n\n"
        "```javascript\nexport const b = 1;\n```\n\n## Prüfung t.js\n\n```javascript\nimport './src/a.js';\n```\n",
        encoding="utf-8")
    a = probe.aufgaben("x", tmp_path)[0]
    assert a == {"name": "01-a", "titel": "Titel", "ziel": "src/a.js", "befehl": "node --test t.js",
                 "auftrag": "Tu es.", "dateien": {"src/b.js": "export const b = 1;\n"},
                 "pruefungen": {"t.js": "import './src/a.js';\n"}}
    (tmp_path / "x" / "02-b.md").write_text("# Ohne Ziel\nBefehl: true\n\n## Auftrag\n\nx\n", encoding="utf-8")
    with pytest.raises(probe.ProbeFalsch, match="es fehlt ziel"):
        probe.aufgaben("x", tmp_path)
    ohne_zaun = "# T\nZiel: a\nBefehl: true\n\n## Auftrag\n\nx\n\n## Datei a\n\nkein Zaun\n"
    (tmp_path / "x" / "02-b.md").write_text(ohne_zaun, encoding="utf-8")
    with pytest.raises(probe.ProbeFalsch, match="ohne Codezaun"):
        probe.aufgaben("x", tmp_path)
    with pytest.raises(probe.ProbeFalsch, match="keine Aufgaben"):
        probe.aufgaben("fehlt", tmp_path)


def test_die_anfrage_zeigt_die_pruefung_nicht():
    a = next(x for x in JS if x["name"] == "09-test-schreiben")
    text = probe.anfrage(a, "js")
    assert text.startswith(probe.EINLEITUNG.format(sprache=probe.SPRACHEN["js"]))
    assert "=== AUFTRAG ===\nSchreibe `tests/punkte.test.js`" in text
    assert "=== DATEIEN ===\n--- src/punkte.js ---\n```javascript\nexport function punkte(gitter) {" in text
    assert text.endswith("=== ZIEL ===\nSchreibe den ganzen Inhalt von tests/punkte.test.js. Antworte nur mit einem "
                         "Codezaun ```javascript, ohne Text davor oder danach.\n")
    assert "pruefe-test.mjs" not in text and "spawnSync" not in text, "die Prüfung erst, wenn sie rot ist"
    assert probe.zaun("index.html") == "html" and probe.zaun("style.css") == "css" and probe.zaun("x.txt") == "text"


def test_genau_ein_codezaun():
    assert probe.code("Hier:\n```javascript\nexport const a = 1;\n```\n") == "export const a = 1;\n"
    for falsch in ("export const a = 1;", "```js\na\n```\n```js\nb\n```"):
        with pytest.raises(probe.NichtGeloest, match="Codezäune"):
            probe.code(falsch)


def _antworten(monkeypatch, *texte):
    gesehen = []
    folge = list(texte)

    def auftrag(url, modell, text, **werte):
        gesehen.append((modell, text, werte.get("denkstufe")))
        return SimpleNamespace(text=folge.pop(0), prompt_token=100, ausgabe_token=50, denk_token=20, einlesen_s=1.0,
                               erzeugen_s=2.0)
    monkeypatch.setattr(openrouter, "auftrag", auftrag)
    return gesehen


RICHTIG = (LOESUNGEN / "01-gitter.js").read_text(encoding="utf-8")
FALSCH = "export function leeresGitter(z, s, w) {\n  return [];\n}\n"


@NODE
def test_eine_zweite_anfrage_mit_der_roten_pruefung(monkeypatch, tmp_path):
    gesehen = _antworten(monkeypatch, f"```javascript\n{FALSCH}```", f"```javascript\n{RICHTIG}```")
    a = JS[0]
    erg = probe.loese("http://127.0.0.1:9", a, "js", tmp_path)
    assert erg["geloest"] and erg["versuche"] == 2 and erg["grund"] == "", erg
    assert erg["ausgabe_token"] == 100 and erg["denk_token"] == 40
    assert [m for m, _, _ in gesehen] == [probe.MODELL] * 2 and {d for _, _, d in gesehen} == {"medium"}
    zweite = gesehen[1][1]
    assert "=== DEIN VORIGER TEXT ===" in zweite and "Die Prüfung ist rot (node --test tests/gitter.test.js)" in zweite
    assert "=== PRÜFUNG tests/gitter.test.js ===" in zweite and "falsche Größen werfen RangeError" in zweite
    zeilen = [json.loads(z) for z in (tmp_path / "protokoll.jsonl").read_text(encoding="utf-8").splitlines()]
    assert [(z["art"], z["quelle"], z["ergebnis"], z["versuch"]) for z in zeilen] == [
        ("probe", "probe/js/01-gitter", "fehler", 1), ("probe", "probe/js/01-gitter", "ok", 2)]


@NODE
def test_nach_drei_versuchen_nicht_geloest(monkeypatch, tmp_path):
    _antworten(monkeypatch, "kein Code", f"```javascript\n{FALSCH}```", f"```javascript\n{FALSCH}```")
    erg = probe.loese("http://127.0.0.1:9", JS[0], "js", tmp_path)
    assert not erg["geloest"] and erg["versuche"] == probe.VERSUCHE and erg["grund"].startswith("Die Prüfung ist rot")


@NODE
def test_der_lauf_und_der_bericht(monkeypatch, tmp_path):
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path / "notizen"))

    class _Sitzung:
        def modell(self, schluessel):
            return 0.0

    @contextlib.contextmanager
    def sitzung(url, wurzel=None):
        yield _Sitzung()
    monkeypatch.setattr(openrouter, "sitzung", sitzung)
    _antworten(monkeypatch, f"```javascript\n{RICHTIG}```")
    code, pfad = probe.probe("js", "gitter")
    assert code == 0 and Path(pfad).parent == tmp_path / "notizen" / "probe", pfad
    text = Path(pfad).read_text(encoding="utf-8")
    assert f"# Probe js mit {probe.MODELL}" in text and "| 01-gitter | gelöst | 1 |" in text
    assert "Gelöst: 1 von 1; im ersten Versuch: 1;" in text
    with pytest.raises(probe.ProbeFalsch, match="keine Aufgabe gibt-es-nicht"):
        probe.probe("js", "gibt-es-nicht")


def test_aufruf(capsys):
    assert probe.main([]) == 2 and "Sprachen: flutter, js" in capsys.readouterr().err
    assert probe.main(["cobol"]) == 2 and "keine Aufgaben" in capsys.readouterr().err
    assert werkbank.main(["probe"]) == 2


def test_die_anleitung_sagt_es():
    howto = Path(probe.__file__).resolve().parents[2] / "doku" / "howto-lokal-mit-cline.md"
    if not howto.is_file():
        pytest.skip("die Anleitung liegt hier nicht (Installation des Projekts)")
    text = " ".join(howto.read_text(encoding="utf-8").split())
    assert "python3 team/werkbank/werkbank.py probe js" in text
