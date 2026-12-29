"""Welle S108 (Kit-BL-735 bis Kit-BL-737): Was die Suite der Werkbank zeigte, als sie zum ersten Mal unter Windows lief.

DER ANLASS (2026-12-29)
    Bis dahin liefen dort nur die Tests des Kits. Die Suite der Werkbank blieb stehen: Ein Test schrieb 5000 Zeichen in
    ein Rohr, das noch niemand las; unter Windows fasst es 4096 (Kit-BL-735). Danach waren 42 Tests rot, die meisten,
    weil sie Linux erwarteten. Vier Fehler hatte die Werkbank selbst (Kit-BL-736): Die Prüfer für JavaScript, PHP und
    Dart schrieben Umlaute in cp1252 in ein Rohr, das UTF-8 las; der für Dart zählte in einer Datei mit den Zeilenenden
    von Windows die Spalten falsch; der Plan hielt denselben roten Test für einen neuen und fragte das Modell noch
    einmal; und ein Lauf, der verschwand, galt zehn Minuten lang als lebendig. Dazu nannte das Kit dem Menschen Befehle
    mit python3; unter Windows öffnet das nur den Store (Kit-BL-737).

GEPRÜFT
    Mit gestelltem cp1252 und gestellten Schreibweisen von Windows, damit es auch unter Linux rot würde. Ob ein Lauf
    lebt, prüft test_bl664_s93_laenger_als_cline_wartet.py.
"""
import ast
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import kitpfade
import planer
import wissen

WERKBANK = Path(kitpfade.__file__).resolve().parent


def _als_werkzeug(ordner, modul, *argumente, eingabe=b""):
    """Das Modul als eigener Prozess, stdout und stderr wie unter Windows in cp1252, solange es nichts anderes sagt."""
    umgebung = {k: v for k, v in os.environ.items() if k != "PYTHONUTF8"}
    umgebung.update(PYTHONIOENCODING="cp1252", WERKBANK_BERATER_PORT="9", WERKBANK_HOOK_WARTEN_S="0")
    return subprocess.run([sys.executable, "-B", str(WERKBANK / modul), *argumente], cwd=ordner, input=eingabe,
                          env=umgebung, capture_output=True, timeout=120)


# --- Kit-BL-736: UTF-8 zwischen zwei Prozessen --------------------------------------------------------------------

@pytest.mark.parametrize("modul, datei, code, satz", [
    ("jsguete.py", "a.js", "eval(text);\n", "a.js:1:1: JS05 eval und new Function führen"),
    pytest.param("phpguete.py", "a.php", "<?php\neval($text);\n", "a.php:2:1: PHP03 eval führt Text als Code aus",
                 marks=pytest.mark.skipif(shutil.which("php") is None, reason="PHP fehlt")),
    ("dartguete.py", "a.dart", "int zahl = 1;\n", "ist außerhalb des State veränderlich")])
def test_ein_befund_mit_umlauten(tmp_path, modul, datei, code, satz):
    (tmp_path / datei).write_text(code, encoding="utf-8")
    lauf = _als_werkzeug(tmp_path, modul, datei)
    assert lauf.returncode == 1 and satz in lauf.stdout.decode("utf-8"), lauf


def test_der_hook_antwortet_cline_in_utf8(tmp_path):
    aus = _als_werkzeug(tmp_path, "cline_hook.py", eingabe=b"{}").stdout.decode("utf-8")
    assert "Der Berater läuft nicht." in aus, aus


def test_jedes_programm_der_werkbank_schreibt_utf8():
    """Die Klasse statt des Falls: Wer mit if __name__ beginnt und etwas schreibt, stellt vorher UTF-8 ein."""
    ohne, gesehen = [], 0
    for datei in sorted(WERKBANK.glob("*.py")):
        for knoten in ast.parse(datei.read_text(encoding="utf-8")).body:
            if isinstance(knoten, ast.If) and "__name__" in ast.unparse(knoten.test):
                gesehen += 1
                text = ast.unparse(knoten)
                if not re.search(r"ausgabe_utf8\(\)|reconfigure\(encoding='utf-8'", text):
                    ohne.append(datei.name)
    # langlauf.py schreibt nur eine Datei; werkbank.py stellt es in main ein, weil auch die Tests main rufen
    assert gesehen > 6 and ohne == ["langlauf.py", "werkbank.py"]
    assert "    kitpfade.ausgabe_utf8()\n" in (WERKBANK / "werkbank.py").read_text(encoding="utf-8")


def test_dart_mit_den_zeilenenden_von_windows(tmp_path):
    code = "void f() {\n  print('ä');\n}\n"
    (tmp_path / "a.dart").write_bytes(code.encode("utf-8"))
    (tmp_path / "b.dart").write_bytes(code.replace("\n", "\r\n").encode("utf-8"))
    linux, windows = (_als_werkzeug(tmp_path, "dartguete.py", n).stdout.decode("utf-8") for n in ("a.dart", "b.dart"))
    assert linux.startswith("a.dart:2:3: DART02 ") and windows.splitlines() == linux.replace("a.dart", "b.dart").splitlines()


# --- Kit-BL-736: derselbe rote Test, ein zweiter Lauf -------------------------------------------------------------

@pytest.mark.parametrize("erst, dann", [
    ("E + where 2 = <function rest at 0x0000020563B051C0>()", "E + where 2 = <function rest at 0x0000026282E051C0>()"),
    (r"E FileNotFoundError: 'C:\\Users\\Eva Muster\\AppData\\Local\\Temp\\werkbank-1a\\k.db'",
     r"E FileNotFoundError: 'C:\\Users\\Eva Muster\\AppData\\Local\\Temp\\werkbank-2b\\k.db'"),
    (r"E OSError: C:\Users\EVA~1\AppData\Local\Temp\pytest-7\a", r"E OSError: C:\Users\EVA~1\AppData\Local\Temp\pytest-8\a"),
    ("E OSError: /tmp/werkbank-1a/k.db", "E OSError: /tmp/werkbank-2b/k.db")])
def test_derselbe_fehler_bleibt_derselbe(erst, dann):
    assert planer._FLUECHTIG.sub("", erst) == planer._FLUECHTIG.sub("", dann)


def test_ein_anderer_fehler_bleibt_ein_anderer():
    for erst, dann in ((r"E assert 'C:\\Daten\\a.txt' == 1", r"E assert 'C:\\Daten\\b.txt' == 1"),
                       (r"E C:\Temp\x fehlt | E assert 1 == 2", r"E C:\Temp\x fehlt | E assert 1 == 3"),
                       ("E assert 0x10 == 1", "E assert 16 == 1")):
        assert planer._FLUECHTIG.sub("", erst) != planer._FLUECHTIG.sub("", dann)


# --- Kit-BL-737: so heißt Python auf dieser Maschine --------------------------------------------------------------

def _texte(baum):
    """Die Zeichenketten eines Moduls ohne die Docstrings, je mit ihrer Zeile."""
    doku = {id(k.body[0].value) for k in ast.walk(baum)
            if isinstance(k, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and k.body
            and isinstance(k.body[0], ast.Expr)}
    return [(k.lineno, k.value) for k in ast.walk(baum)
            if isinstance(k, ast.Constant) and isinstance(k.value, str) and id(k) not in doku]


def test_kein_text_der_werkbank_nennt_python3():
    """In der Bahn bash darf es stehen: Diese Zeilen gibt es nur unter Linux."""
    funde = []
    for datei in sorted(WERKBANK.glob("*.py")):
        for zeile, text in _texte(ast.parse(datei.read_text(encoding="utf-8"))):
            for stueck in re.findall(r"[^\n]*\bpython3 [^\n]*", text):
                funde.append((datei.name, stueck.strip()))
    erlaubt = {("aushaertung.py", "export TEAM_SMOKE_TEST='python3"), ("aushaertung.py", "python3"),
               ("frankfix.py", "env -u OPENROUTER_API_KEY python3 team/werkbank/werkbank.py frankfix")}
    assert set(funde) <= erlaubt, sorted(set(funde) - erlaubt)


def test_install_sh_nennt_das_python_das_es_gefunden_hat():
    """Unter Git Bash heißt es python. Fest stand python3 in den Zeilen zum Abtippen, im vorgeschlagenen Prüfbefehl und
    in der Auslieferung."""
    sh = WERKBANK.parents[1] / "bash" / "install.sh"
    if not sh.is_file():
        pytest.skip("install.sh liegt nur im Kit")
    zeilen = [z for z in sh.read_text(encoding="utf-8").splitlines() if not z.lstrip().startswith("#")]
    assert not [z for z in zeilen if re.search(r"python3 (?:team/|-m )", z)]
    genannt = {v for z in zeilen for v in re.findall(r" \$PYTHON team/werkbank/werkbank\.py (\w+)", z)}
    assert genannt == {"datenbank", "app", "consultant", "android"}


def test_die_karten_nennen_python_wie_es_hier_heisst(monkeypatch):
    monkeypatch.setattr(kitpfade, "PYTHON", "python")
    assert kitpfade.fuer_hier("`python3 a.py`, python3.12, python3") == "`python a.py`, python3.12, python3"
    karten = [(s, k) for s in wissen.sprachen() for k in wissen.index(s)]
    texte = [wissen.lesen(s, k) for s, k in karten]
    assert any("`python team/werkbank/werkbank.py datenbank`" in t for t in texte)
    assert not [k.datei for (_, k), t in zip(karten, texte) if "python3 " in t]
    monkeypatch.setattr(kitpfade, "PYTHON", "python3")
    assert any("`python3 team/werkbank/werkbank.py datenbank`" in wissen.lesen(s, k) for s, k in karten)
