"""Skizze H, Welle S76c (Kit-BL-538): Der Aufbau im Diagramm für jede Sprache des Kits, nicht nur für Python.

DER ANLASS (2026-12-23)
    Nach Kaskade 1 in `Feld M` (das erste Projekt in JavaScript) stand in plans/diagramm.md unter Aufbau nur: „Kein
    Python-Code im Produktivcode; den Aufbau zeigt das Diagramm bisher nur für Python (Kit-BL-538).“ Der Owner:
    „/…/plans/diagramm.md darfst du gleich mal untersuchen und ein entsprechendes Update fahren, vor allen Dingen
    ausrüsten für alle unterstützten Sprachen und Frameworks.“

WAS HIER GEPRUEFT WIRD
    (1) JavaScript: Funktionen, Klassen und Zuweisungen einer Funktion je Modul, Aufrufe auch über imports mit Alias,
        Namensraum und export default, der Start im Code oberster Ebene; die Seite lädt ihre Module und ihren Stil, wer
        das DOM anfasst, geht zur Seite; fetch und localStorage nach außen. Die Beispiele der Karten ergeben das Bild.
    (2) Bash: Funktionen und Startblock, Aufrufe über Skripte hinweg; Kommentare, Zeichenketten, heredoc, Muster im
        case und Tests in [[ ]] sind keine Befehle; Datenbank, REST, Terminal, Dateien und Programme nach außen.
    (3) Dart und Flutter: Klassen und Funktionen, main als Start, runApp und jedes Widget zeichnen den Bildschirm;
        Speicher auf dem Gerät, REST über das Paket http, Dateien, Programme und Terminal nach außen.
    (4) Gemischt: Python und JavaScript in einem Projekt; Python bleibt, wie es war. Eine Datei, die sich nicht
        zerlegen lässt, steht unter fehler und hält nichts auf.
    (5) diagramm.md: der Aufbau für ein Projekt in JavaScript (wie `Feld M` nach Kaskade 1), der neue Hinweis ohne
        Code, die neuen Quellen und Knoten zählen beim nächsten Diagramm als bekannt.
"""
from pathlib import Path

import pytest

import aufbau_sprachen
import diagramm
import wissen
from test_bl487_s43_handabnahme import _kaskade
from test_bl536_s58_das_diagramm import _commit, _schreibe

# Welle S79 (Kit-BL-587): die Beispiele der Karten in den Ordnern nach Aufgabe
ORT = {("zustand.md", 0): "src/logik/regeln.js", ("dom.md", 0): "src/oberflaeche/ansicht.js",
       ("geruest.md", 0): "src/oberflaeche/spiel.js", ("geruest.md", 1): "src/main.js", ("seite.md", 0): "src/index.html",
       ("css.md", 0): "src/stil/style.css", ("tests.md", 0): "tests/test_karten.py", ("stil.md", 0): "src/logik/zuege.js",
       ("fehler.md", 0): "src/oberflaeche/fehler.js", ("fallen.md", 0): "src/logik/fallen.js",
       ("speicher.md", 0): "src/daten/partien.js"}  # seit Welle S106


def _karten_projekt(wurzel):
    for k in wissen.index("js"):
        for i, (_, code) in enumerate(wissen.codebloecke(wissen.lesen("js", k))):
            _schreibe(wurzel, ORT[(k.datei, i)], code)
    return Path(wurzel)


# --- (1) JavaScript -------------------------------------------------------------------------------------------------

def test_die_beispiele_der_karten_ergeben_das_bild(tmp_path):
    _karten_projekt(tmp_path)
    _schreibe(tmp_path, "src/oberflaeche/spiel.test.js", "export function pruefe() {\n  return 1;\n}\n")
    _schreibe(tmp_path, "src/node_modules/paket/index.js", "export function fremd() {\n  return 1;\n}\n")
    knoten, gruppen, kanten, fehler = diagramm.aufbau(tmp_path)
    assert fehler == []
    sp, re_, an = "f__oberflaeche_spiel_js", "f__logik_regeln_js", "f__oberflaeche_ansicht_js"
    for kante in (("p__index_html", "s__main_js"), ("p__index_html", "c__stil_style_css"),
                  ("s__main_js", f"{sp}__starte"), (f"{sp}__starte", f"{re_}__anfang"),
                  (f"{sp}__starte", f"{an}__zeichne"), (f"{re_}__anfang", f"{re_}__leeresBrett"),
                  (f"{an}__zeichne", "p__index_html")):
        assert kante in kanten, (kante, kanten)
    assert knoten["p__index_html"] == ("Seite: src/index.html", '[/"{}"/]', None)
    assert knoten["c__stil_style_css"] == ("Stil: src/stil/style.css", '[["{}"]]', None)
    assert knoten["s__main_js"] == ("Start: src/main.js", '(["{}"])', None)
    assert gruppen["m__logik_regeln_js"] == "src/logik/regeln.js"
    assert knoten["f__logik_regeln_js__imBrett"][2] == "m__logik_regeln_js"
    assert not any("test" in k or "fremd" in k for k in knoten), "Tests und Pakete sind kein Teil des Programms"


def test_imports_mit_alias_namensraum_und_export_default(tmp_path):
    _schreibe(tmp_path, "src/werte.js", "export const GROESSE = 8;\n\nexport const doppelt = (x) => x * 2;\n\n"
              "export function dreifach(x) {\n  return x * 3;\n}\n\n"
              "export default function standard() {\n  return 1;\n}\n\nexport class Zaehler {\n  plus() {\n"
              "    return doppelt(1);\n  }\n}\n")
    _schreibe(tmp_path, "src/app.js", 'import standard, { dreifach as dreimal } from "./werte.js";\n'
              'import * as w from "./werte.js";\n\nexport function rechne() {\n  const z = new w.Zaehler();\n'
              "  return dreimal(standard()) + w.doppelt(2);\n}\n\nexport async function lade() {\n"
              '  const antwort = await fetch("/api/stand");\n  localStorage.setItem("stand", "1");\n'
              "  return antwort.json();\n}\n\nrechne();\n")
    knoten, _, kanten, _ = diagramm.aufbau(tmp_path)
    assert "f__werte_js__GROESSE" not in knoten and knoten["f__werte_js__doppelt"][0] == "doppelt"
    assert knoten["f__werte_js__Zaehler"][0] == "Zaehler (Klasse)"
    for kante in (("f__app_js__rechne", "f__werte_js__doppelt"), ("f__app_js__rechne", "f__werte_js__standard"),
                  ("f__app_js__rechne", "f__werte_js__dreifach"),
                  ("f__werte_js__Zaehler", "f__werte_js__doppelt"), ("f__app_js__lade", "q__rest"),
                  ("f__app_js__lade", "q__speicher"), ("s__app_js", "f__app_js__rechne")):
        assert kante in kanten, (kante, kanten)
    assert knoten["q__speicher"] == ("Speicher im Browser", '[("{}")]', None)
    assert not any(n == "q__dom" for _, n in kanten), "ohne document und Elemente kein DOM"


def test_ohne_seite_geht_das_dom_nach_aussen(tmp_path):
    _schreibe(tmp_path, "src/zeichne.js", 'export function zeichne(wurzel) {\n  wurzel.replaceChildren();\n'
              '  document.title = "x";\n}\n')
    knoten, _, kanten, _ = diagramm.aufbau(tmp_path)
    assert ("f__zeichne_js__zeichne", "q__dom") in kanten and knoten["q__dom"][0] == "Seite im Browser (DOM)"


def test_was_in_kommentaren_und_zeichenketten_steht_zaehlt_nicht(tmp_path):
    _schreibe(tmp_path, "src/a.js", 'export function a() {\n  // b(); document.title\n  return "b() fetch(x)";\n}\n\n'
              "export function b() {\n  return 1;\n}\n")
    _, _, kanten, _ = diagramm.aufbau(tmp_path)
    assert kanten == [], kanten


# --- (2) Bash -------------------------------------------------------------------------------------------------------

SKRIPT = '''#!/usr/bin/env bash
# werkzeug: der Stand der Maschine
set -euo pipefail

APT="${WERKZEUG_APT:-apt}"

zaehle_updates() {
  # mkdir steht nur im Kommentar
  "$APT" list --upgradable 2>/dev/null | tail -n +2 | wc -l
}

notiz() {
  cat <<'TEXT'
mysql steht nur im heredoc
TEXT
}

zeige_stand() {
  local n
  n=$(zaehle_updates)
  echo "updates: $n; rm -rf / ist nur Text"
  if [[ -f "$DATEI" ]]; then
    cat <<TEXT
git push und sqlite3 stehen nur im heredoc
TEXT
  fi
  merke "$n" > "$HOME/.stand"
  sqlite3 "$DB" "SELECT 1"
  curl -s https://x.test >/dev/null
}

hilfe() { echo "Aufruf: werkzeug.sh status; curl nie"; }

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
  case "${1:-}" in
    status) zeige_stand ;;
    *)
      hilfe
      exit 2
      ;;
  esac
fi
'''


def test_bash_funktionen_start_und_quellen(tmp_path):
    _schreibe(tmp_path, "src/werkzeug.sh", SKRIPT)
    _schreibe(tmp_path, "src/lib.sh", 'merke() {\n  printf "%s\\n" "$1"  # git hier nicht\n}\n')
    knoten, gruppen, kanten, fehler = diagramm.aufbau(tmp_path)
    assert fehler == [] and gruppen == {"m__lib_sh": "src/lib.sh", "m__werkzeug_sh": "src/werkzeug.sh"}
    erwartet = {("s__werkzeug_sh", "f__werkzeug_sh__zeige_stand"), ("s__werkzeug_sh", "f__werkzeug_sh__hilfe"),
                ("f__werkzeug_sh__zeige_stand", "f__werkzeug_sh__zaehle_updates"),
                ("f__werkzeug_sh__zeige_stand", "f__lib_sh__merke"), ("f__werkzeug_sh__zeige_stand", "q__dateien"),
                ("f__werkzeug_sh__zeige_stand", "q__db"), ("f__werkzeug_sh__zeige_stand", "q__rest"),
                ("f__werkzeug_sh__zeige_stand", "q__terminal"), ("f__werkzeug_sh__zeige_stand", "q__programme"),
                ("f__werkzeug_sh__zaehle_updates", "q__programme"), ("f__werkzeug_sh__hilfe", "q__terminal"),
                ("f__lib_sh__merke", "q__terminal"), ("f__werkzeug_sh__notiz", "q__programme")}
    assert set(kanten) == erwartet, set(kanten) ^ erwartet
    assert knoten["s__werkzeug_sh"] == ("Start: src/werkzeug.sh", '(["{}"])', None)


def test_bash_befehle_an_ihrer_stelle():
    maske = aufbau_sprachen.bash_maske('if [[ -f "$x" ]]; then a; fi\nfor x in b c; do d "$x"; done\n'
                                       'case "$1" in\n  e) f ;;\nesac\n$APT g\nX=1 h | i && j || k\nl=$(m)\n'
                                       "echo 'n; o' \"p $(q) r\"\n")
    assert aufbau_sprachen.bash_befehle(maske) == ["a", "d", "f", "h", "i", "j", "k", "m", "echo", "q"]


def test_ein_skript_das_nicht_endet_steht_unter_fehler(tmp_path):
    _schreibe(tmp_path, "src/kaputt.sh", "f() {\n  echo x\n")
    _schreibe(tmp_path, "src/gut.sh", "g() {\n  echo y\n}\n")
    knoten, _, _, fehler = diagramm.aufbau(tmp_path)
    assert fehler == ["src/kaputt.sh"] and "f__gut_sh__g" in knoten


# --- (3) Dart und Flutter -------------------------------------------------------------------------------------------

MAIN = '''import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:http/http.dart' as http;
import 'ansicht/liste.dart';

/// Der Start der App.
void main() {
  runApp(const TodoApp());
}

class TodoApp extends StatelessWidget {
  const TodoApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(home: TodoListe(eintraege: ladeEintraege()));
  }
}

List<String> ladeEintraege() {
  // speichere() hier nicht
  return ['speichere()', "print(x)"];
}

Future<void> speichere(List<String> eintraege) async {
  final prefs = await SharedPreferences.getInstance();
  await prefs.setStringList('todos', eintraege);
  await http.post(Uri.parse('https://x.test/todos'));
  await File('todos.txt').writeAsString('x');
  await Process.run('sync', []);
  print('gespeichert');
}
'''
LISTE = '''import 'package:flutter/material.dart';
import '../main.dart';

class TodoListe extends StatefulWidget {
  const TodoListe({super.key, required this.eintraege});
  final List<String> eintraege;

  @override
  State<TodoListe> createState() => _TodoListeZustand();
}

class _TodoListeZustand extends State<TodoListe> {
  void hinzu(String text) {
    setState(() => widget.eintraege.add(text));
    speichere(widget.eintraege);
  }
}
'''


def test_flutter_start_widgets_und_quellen(tmp_path, monkeypatch):
    monkeypatch.setenv("TEAM_PRODUKTIVCODE", "lib")
    _schreibe(tmp_path, "lib/main.dart", MAIN)
    _schreibe(tmp_path, "lib/ansicht/liste.dart", LISTE)
    _schreibe(tmp_path, "test/widget_test.dart", "void main() {}\n")
    knoten, gruppen, kanten, fehler = diagramm.aufbau(tmp_path)
    assert fehler == [] and set(gruppen.values()) == {"lib/main.dart", "lib/ansicht/liste.dart"}
    erwartet = {("s__main_dart", "f__main_dart__TodoApp"), ("s__main_dart", "q__bildschirm"),
                ("f__main_dart__TodoApp", "f__ansicht_liste_dart__TodoListe"),
                ("f__main_dart__TodoApp", "f__main_dart__ladeEintraege"), ("f__main_dart__TodoApp", "q__bildschirm"),
                ("f__ansicht_liste_dart__TodoListe", "f__ansicht_liste_dart___TodoListeZustand"),
                ("f__ansicht_liste_dart__TodoListe", "q__bildschirm"),
                ("f__ansicht_liste_dart___TodoListeZustand", "q__bildschirm"),
                ("f__ansicht_liste_dart___TodoListeZustand", "f__main_dart__speichere"),
                ("f__main_dart__speichere", "q__geraet"), ("f__main_dart__speichere", "q__rest"),
                ("f__main_dart__speichere", "q__dateien"), ("f__main_dart__speichere", "q__programme"),
                ("f__main_dart__speichere", "q__terminal")}
    assert set(kanten) == erwartet, set(kanten) ^ erwartet
    assert knoten["f__main_dart__TodoApp"][0] == "TodoApp (Klasse)" and knoten["s__main_dart"][0].startswith("Start")
    assert knoten["q__geraet"] == ("Speicher auf dem Gerät", '[("{}")]', None)
    assert knoten["q__bildschirm"] == ("Bildschirm (Flutter)", '[/"{}"/]', None)


def test_dart_mit_offener_klammer_steht_unter_fehler(tmp_path):
    _schreibe(tmp_path, "src/kaputt.dart", "void main() {\n  print('x');\n")
    _, _, _, fehler = diagramm.aufbau(tmp_path)
    assert fehler == ["src/kaputt.dart"]


def test_die_maske_von_dart():
    text = "var a = 'x { y'; // z {\nvar b = r'\\d'; /* c /* d */ e */ var f = '''g\nh''';\n"
    maske = aufbau_sprachen.c_maske(text)
    assert len(maske) == len(text) and maske.count("\n") == text.count("\n")
    assert "{" not in maske and "z" not in maske and "d" not in maske.replace("\n", "") and "var f" in maske


# --- (4) gemischt ---------------------------------------------------------------------------------------------------

def test_python_und_javascript_in_einem_projekt(tmp_path):
    _schreibe(tmp_path, "src/server.py", '"""server."""\nimport http.server\n\n\ndef starte():\n    """S."""\n'
              "    http.server.ThreadingHTTPServer(('', 8000), None).serve_forever()\n")
    _schreibe(tmp_path, "src/app.js", "export function zeige() {\n  document.title = 'x';\n}\n")
    knoten, gruppen, kanten, _ = diagramm.aufbau(tmp_path)
    assert {"m__server", "m__app_js"} <= set(gruppen) and ("f__server__starte", "q__http") in kanten
    assert ("f__app_js__zeige", "q__dom") in kanten and "f__server__starte" in knoten


# --- (5) diagramm.md ------------------------------------------------------------------------------------------------

def test_ein_projekt_in_javascript_wie_feld_m_nach_kaskade_1(git_repo):
    _kaskade(git_repo, 1)
    (git_repo / "src" / "werkzeug.sh").unlink()
    _schreibe(git_repo, "src/gitter.js", '// gitter.js\nexport function leeresGitter(reihen, spalten, zeichen = ".") {'
              "\n  return Array.from({ length: reihen }, () => Array(spalten).fill(zeichen));\n}\n")
    _commit(git_repo, "feat: das leere Gitter")
    text = (git_repo / diagramm.schreiben(git_repo, 1)["pfad"]).read_text(encoding="utf-8")
    assert "bisher nur für Python" not in text and text.count("```mermaid") == 2, text
    assert 'subgraph m__gitter_js["src/gitter.js"]' in text and 'f__gitter_js__leeresGitter["leeresGitter"]' in text
    assert "in JavaScript die Seite mit ihren Modulen und ihrem Stil, in Flutter der Bildschirm" in text


def test_ohne_code_der_neue_hinweis(git_repo):
    _kaskade(git_repo, 1)
    (git_repo / "src" / "werkzeug.sh").unlink()
    _commit(git_repo, "ohne Code")
    text = (git_repo / diagramm.schreiben(git_repo, 1)["pfad"]).read_text(encoding="utf-8")
    assert ("Noch kein Code im Produktivcode, in keiner Sprache, die das Diagramm liest: Python, Bash, PowerShell, "
            "JavaScript mit Seite und Stil, PHP, Dart und Flutter (Kit-BL-538).") in text


def test_neue_knoten_und_quellen_sind_beim_naechsten_diagramm_bekannt(git_repo):
    _kaskade(git_repo, 1)
    _karten_projekt(git_repo)
    _schreibe(git_repo, "src/speicher.js", 'export function merke() {\n  localStorage.setItem("a", "1");\n}\n')
    _commit(git_repo, "die Seite")
    diagramm.schreiben(git_repo, 1)
    _commit(git_repo, "docs(plan): Diagramm")
    alt_k, alt_e = diagramm.bestand((git_repo / diagramm.pfad()).read_text(encoding="utf-8"))
    assert {"p__index_html", "c__stil_style_css", "s__main_js", "q__speicher"} <= alt_k
    assert ("p__index_html", "s__main_js") in alt_e
    zweites = diagramm.schreiben(git_repo, 1)
    assert zweites["neu"] == [], zweites
    _schreibe(git_repo, "src/netz.js", 'export function hole() {\n  return fetch("/x");\n}\n')
    drittes = diagramm.schreiben(git_repo, 1)
    assert "hole in src/netz.js" in drittes["neu"] and "nach außen: REST-Dienst" in drittes["neu"], drittes
    _schreibe(git_repo, "src/druck.css", "main { color: black; }\n")
    assert "Stil: src/druck.css" in diagramm.schreiben(git_repo, 1)["neu"]


@pytest.mark.parametrize("quelle", ["dom", "speicher", "geraet", "bildschirm"])
def test_jede_neue_quelle_hat_beschriftung_und_form(quelle):
    beschriftung, form = diagramm.QUELLEN[quelle]
    zeile = "    " + f"q__{quelle}" + form.format(beschriftung)
    assert diagramm.bestand(zeile)[0] == {f"q__{quelle}"}
