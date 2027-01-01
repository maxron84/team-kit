"""Skizze H, Welle S9a (BL-397): Wissen je Sprache — kurze Karten, die Berater und Planer gezielt nachschlagen.

DER ANLASS (2026-12-08)
    Der Owner, wörtlich: „Kannst du für alle Sprachen die in Frage kommen die Dokumentationen in "Markdown-Datei-
    Clustern" für das lokale Teamkit integrieren zum Abrufen bei der jeweiligen Installation, so aufbereitet dass der
    dortige Consultant bzw. Planer möglichst zweckbezogen und Kontextreduziert nachschlägt?“ Und, korrigiert:
    „Mindestens eine gute bis sehr gute Programmierqualität gewährleisten können.“ Die Werkbank gibt einem kleinen
    Modell eng geschnittene Aufgaben; wie es Code schreibt, hing bisher am Modell. Die Karten legen es fest:
    eigene Spickzettel, auf Deutsch, Bash und Python zuerst (Entscheid vor S9).

WAS HIER GEPRUEFT WIRD
    (1) Jede Karte jeder Sprache: im Index genau einmal, unter der Grenze an Token, mit Regel, Beispiel und dem, was
        man nicht tut; jedes Codebeispiel besteht die Syntaxprüfung seiner Sprache (bash -n, Python übersetzt, seit
        Welle S75d node --check für javascript, für html und css schließt jede Klammer, seit Welle S92 dart format für
        dart, seit Welle S112 der Parser von PowerShell für powershell). Für Bash die zehn Themen der Welle.
    (2) Die Auswahl: Stichworte der Stufe zählen doppelt, die des Auftrags einfach; höchstens drei Karten unter einer
        festen Grenze; ein Stichwort zählt nur am Anfang eines Worts; ohne Karten der Sprache keine.
    (3) plan: Die Anfrage nach der Vorlage trägt die Karten gleich nach der Vorgabe; ohne Karten ist sie Zeichen für
        Zeichen wie vorher; passt sie mit ihnen nicht ins Fenster, fallen Karten weg, nicht der Plan; die Annahmen
        des Plans nennen die Karten je Stufe.
    (4) Das Verb: wissen, wissen <sprache>, wissen <sprache> <thema>; Unbekanntes endet mit Exit 2 und nennt, was es
        gibt.
"""
import os
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

import pytest

import bashteile
import bauauftrag
import dartteile
import jsteile
import kitpfade
import phpteile
import planer
import pwshteile
import wege
import wissen

WERKBANK = Path(__file__).resolve().parents[1]
BASH = wege.SPRACHEN["bash"]
S = chr(0x2014)
MIT_BASH = pytest.mark.skipif(shutil.which("bash") is None, reason="bash fehlt")
# Die Themen der Welle S9a für Bash (Übergabe von Skizze H, „S9 — Wissen je Sprache“).
THEMEN_BASH = ("geruest", "quoting", "fehler", "eingaben", "umgebung", "dateien", "kopieren", "tests", "stil", "fallen")
AUFTRAG = ("**Plan:** Kaskade 1 " + S + " Systemstand\n**Typ:** Produkt\n**Auftrag:** zeigt den Systemstand.\n"
           "**Vorbild:** keins\n---\n\n## Schnittstelle\n\n"
           "- src/status.sh (neu) liest die Version aus /etc/os-release und zählt die wartenden Updates (apt).\n"
           "- Was sudo braucht, gibt status.sh nur als Zeile zum Kopieren aus.\n"
           "- Die Quellen sind über Umgebungsvariablen überschreibbar, damit die Tests Attrappen setzen können.\n")
SCHNITT = [{"nr": 1, "titel": "Status", "datei": "src/status.sh", "neu": True, "funktionen": [],
            "inhalt": "liest die Version aus der Datei, zählt Updates über apt; sudo nur als Zeile zum Kopieren."}]


def _alle_karten():
    return [(sprache, k) for sprache in wissen.sprachen() for k in wissen.index(sprache)]


# --- (1) die Karten -----------------------------------------------------------------------------------------------

def test_bash_hat_die_zehn_themen_der_welle():
    assert "bash" in wissen.sprachen(), "Die Karten liegen nicht neben der Werkbank (install --lokal: wissen/)."
    assert sorted(k.datei for k in wissen.index("bash")) == sorted(f"{t}.md" for t in THEMEN_BASH)


@pytest.mark.parametrize("sprache", wissen.sprachen())
def test_jede_datei_ist_eine_karte_im_index_und_der_index_ist_kurz(sprache):
    ordner = wissen.ORDNER / sprache
    karten = wissen.index(sprache)
    assert len({k.datei for k in karten}) == len(karten), "Jede Karte steht genau einmal im Index."
    assert sorted(p.name for p in ordner.iterdir()) == sorted([k.datei for k in karten] + [wissen.INDEX])
    index = (ordner / wissen.INDEX).read_text(encoding="utf-8")
    assert bauauftrag.schaetze(index) <= wissen.GRENZE_KARTE_TOKEN
    assert all(k.thema and k.stichworte for k in karten)


@pytest.mark.parametrize("sprache, karte", _alle_karten(), ids=lambda x: getattr(x, "datei", x))
def test_jede_karte_hat_regel_beispiel_und_was_man_nicht_tut_unter_der_grenze(sprache, karte):
    text = (wissen.ORDNER / sprache / karte.datei).read_text(encoding="utf-8")
    assert bauauftrag.schaetze(text) <= wissen.GRENZE_KARTE_TOKEN, f"{karte.datei}: {bauauftrag.schaetze(text)} Token"
    assert text.startswith(f"# {karte.thema}\n"), "Die erste Zeile nennt das Thema wie der Index."
    stellen = [text.find(f"\n## {teil}\n") for teil in wissen.TEILE]
    assert -1 not in stellen and stellen == sorted(stellen), f"{karte.datei}: {wissen.TEILE} in dieser Folge"
    assert "\r" not in text and text.endswith("\n") and not text.endswith("\n\n")


class _Tags(HTMLParser):
    """Welle S75d: ob jedes Element einer Seite schließt, in der richtigen Folge (ohne die leeren wie meta)."""
    LEER = frozenset(("area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track",
                      "wbr"))

    def __init__(self):
        super().__init__()
        self.offen, self.fehler = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in self.LEER:
            self.offen.append(tag)

    def handle_endtag(self, tag):
        if not self.offen or self.offen.pop() != tag:
            self.fehler.append(f"</{tag}> schließt nicht, was offen ist")


def _syntax_der_seite(code):
    tags = _Tags()
    tags.feed(code)
    tags.close()
    return tags.fehler + [f"<{t}> schließt nicht" for t in tags.offen]


def _syntax_des_stils(code):
    ohne = re.sub(r"/\*.*?\*/", "", code, flags=re.S)
    tiefe, fehler = 0, []
    for zeichen in ohne:
        tiefe += {"{": 1, "}": -1}.get(zeichen, 0)
        if tiefe < 0 or tiefe > 2:
            fehler.append("die Klammern { } passen nicht")
            break
    return fehler + (["eine Klammer { schließt nicht"] if tiefe > 0 and not fehler else [])


@MIT_BASH
@pytest.mark.parametrize("sprache, karte", _alle_karten(), ids=lambda x: getattr(x, "datei", x))
def test_jedes_codebeispiel_besteht_die_syntaxpruefung(sprache, karte):
    text = (wissen.ORDNER / sprache / karte.datei).read_text(encoding="utf-8")
    bloecke = wissen.codebloecke(text)
    assert bloecke, f"{karte.datei}: kein Codebeispiel"
    beispiel = text[text.find("\n## Beispiel\n"):]
    assert wissen.codebloecke(beispiel[:beispiel.find("\n## ", 1)]), "Das Beispiel steht unter ## Beispiel."
    erlaubt = {"js": ("javascript", "html", "css", "python"),
               "php": ("php", "css", "python"),  # Welle S84a
               "pwsh": ("powershell", "python"),  # Welle S112
               "deutsch": ("text", "html", "javascript", "python", "php"),  # Welle S130: text prüft test_bl468_s130
               "web": ("html", "css", "javascript"),  # Welle S131: jedes Beispiel läuft in test_bl802_s131 in Firefox
               "flutter": ("dart", "python")}.get(sprache, ("bash", "python"))  # Welle S92
    for zaun, code in bloecke:
        assert zaun in erlaubt, f"{karte.datei}: Codeblock {zaun or 'ohne Sprache'}"
        if zaun == "php":  # Welle S84a (Kit-BL-582): ein Stück ohne <?php oben gilt als PHP
            if shutil.which("php") is None:
                pytest.skip("PHP fehlt")
            stueck = code if code.lstrip().startswith("<?") else "<?php " + code
            assert phpteile.syntaxfehler(stueck) is None, f"{karte.datei}: {phpteile.syntaxfehler(stueck)}"
        elif zaun == "dart":  # Welle S92 (Kit-BL-396)
            if dartteile.dart() is None:
                pytest.skip("Flutter fehlt")
            assert dartteile.syntaxfehler(code) is None, f"{karte.datei}: {dartteile.syntaxfehler(code)}"
        elif zaun == "powershell":  # Welle S112 (Kit-BL-387)
            if shutil.which("pwsh") is None:
                pytest.skip("pwsh fehlt")
            assert pwshteile.syntaxfehler(code) is None, f"{karte.datei}: {pwshteile.syntaxfehler(code)}"
        elif zaun == "bash":
            assert bashteile.syntaxfehler(code) == "", f"{karte.datei}: {bashteile.syntaxfehler(code)}"
        elif zaun == "javascript":  # Welle S75d (Kit-BL-395)
            if shutil.which("node") is None:
                pytest.skip("Node.js fehlt")
            assert jsteile.syntaxfehler(code) is None, f"{karte.datei}: {jsteile.syntaxfehler(code)}"
        elif zaun == "html":
            assert _syntax_der_seite(code) == [], karte.datei
        elif zaun == "css":
            assert _syntax_des_stils(code) == [], karte.datei
        elif zaun == "text":
            assert code.strip(), karte.datei
        else:
            compile(code, karte.datei, "exec")


def test_die_pruefung_von_seite_und_stil_findet_offenes():
    assert _syntax_der_seite("<main><p>a</main>") == ["</main> schließt nicht, was offen ist", "<main> schließt nicht"]
    assert _syntax_der_seite('<p>a<br><img src="x"></p>') == []
    assert _syntax_des_stils(".a { b: c; }\n@media (x) { .d { e: f; } }") == []
    assert _syntax_des_stils(".a { b: c;") == ["eine Klammer { schließt nicht"]
    assert _syntax_des_stils(".a } b {") == ["die Klammern { } passen nicht"]


# --- (2) die Auswahl ------------------------------------------------------------------------------------------------

def _ordner(tmp_path, karten):
    """Ein Ordner wissen/ mit der Sprache test; karten: je (datei, thema, stichworte, text)."""
    ordner = tmp_path / "wissen" / "test"
    ordner.mkdir(parents=True)
    zeilen = ["# Wissen test", "", "| Thema | Stichworte | Datei |", "|---|---|---|"]
    for datei, thema, stichworte, text in karten:
        zeilen.append(f"| {thema} | {stichworte} | `{datei}` |")
        (ordner / datei).write_text(f"# {thema}\n\n{text}\n", encoding="utf-8")
    (ordner / wissen.INDEX).write_text("\n".join(zeilen) + "\n", encoding="utf-8")
    return tmp_path / "wissen"


def test_die_stufe_zaehlt_doppelt_der_auftrag_einfach_hoechstens_drei(tmp_path, monkeypatch):
    monkeypatch.setattr(wissen, "ORDNER", _ordner(tmp_path, [
        ("a.md", "A", "apt, sudo", "a"), ("b.md", "B", "Exit, stderr", "b"), ("c.md", "C", "Datei", "c"),
        ("d.md", "D", "Kopieren", "d"), ("e.md", "E", "nirgends", "e")]))
    auftrag = "Der Auftrag nennt apt, sudo, eine Datei und Kopieren."
    stufe = "## Stufe 1 — Status\nneu: src/status.sh\ninhalt: Exit 1 mit Meldung auf stderr; liest eine Datei.\n"
    assert [k.datei for k, _ in wissen.auswahl("test", auftrag, stufe)] == ["b.md", "c.md", "a.md"]
    assert wissen.HOECHSTENS == 3


def test_ein_stichwort_zaehlt_nur_am_anfang_eines_worts():
    assert wissen.trifft("apt", "apt list") and wissen.trifft("Version", "die Debian-Version")
    assert wissen.trifft("exit", "endet mit Exit 2") and wissen.trifft("Datei", "die Dateipfade")
    assert wissen.trifft("neu:", "## Stufe 1\nneu: src/a.sh") and wissen.trifft("set -e", "set -euo pipefail")
    assert not wissen.trifft("apt", "der Adapter") and not wissen.trifft("test", "pytest")


def test_die_feste_grenze_laesst_eine_karte_aus_die_nicht_mehr_passt(tmp_path, monkeypatch):
    gross = "x" * (3 * (wissen.GRENZE_ANFRAGE_TOKEN // 2))
    monkeypatch.setattr(wissen, "ORDNER", _ordner(tmp_path, [
        ("a.md", "A", "apt", gross), ("b.md", "B", "apt", gross), ("c.md", "C", "apt", "klein")]))
    karten = wissen.auswahl("test", "apt", "")
    assert [k.datei for k, _ in karten] == ["a.md", "c.md"]
    assert bauauftrag.schaetze(wissen.abschnitt(karten, "test")) <= wissen.GRENZE_ANFRAGE_TOKEN


def test_ohne_karten_der_sprache_keine_und_kein_abschnitt(tmp_path, monkeypatch):
    monkeypatch.setattr(wissen, "ORDNER", tmp_path / "leer")
    assert wissen.sprachen() == [] and wissen.auswahl("bash", "apt", "apt") == []
    assert wissen.abschnitt([], "bash") == ""


def test_ein_index_mit_einer_fehlenden_karte_ist_wissenfalsch(tmp_path, monkeypatch):
    ordner = _ordner(tmp_path, [("a.md", "A", "apt", "a")])
    (ordner / "test" / "a.md").unlink()
    monkeypatch.setattr(wissen, "ORDNER", ordner)
    with pytest.raises(wissen.WissenFalsch, match="a.md"):
        wissen.index("test")


# --- (3) plan -------------------------------------------------------------------------------------------------------

def test_die_anfrage_nach_der_vorlage_traegt_die_karten_gleich_nach_der_vorgabe(tmp_path):
    a = {"text": AUFTRAG, "dateien": [], "sprache": BASH}
    text = planer.anfrage_vorlage(a, tmp_path, SCHNITT, [], SCHNITT[0])
    karten = wissen.auswahl("bash", AUFTRAG, planer.schnitt_text([SCHNITT[0]]), titel=SCHNITT[0]["titel"])
    assert 1 <= len(karten) <= wissen.HOECHSTENS
    assert text.startswith(planer.vorgaben(BASH, tmp_path)["vorlage"]  # Welle S11c: mit dem Präfix des Projekts
                           + wissen.abschnitt(karten, "bash", wissen.praefix(tmp_path)) + "\n=== AUFTRAG ===\n")
    assert "\n=== WISSEN ===\n" in text and text.index("=== WISSEN ===") < text.index("=== AUFTRAG ===")
    assert all(wissen.mit_praefix(inhalt, wissen.praefix(tmp_path)).rstrip() in text for _, inhalt in karten)
    assert "umgebung.md" in [k.datei for k, _ in karten], "Umgebungsvariablen und Attrappen stehen in der Stufe."


def test_die_karten_nennen_die_ordner_des_projekts(tmp_path, monkeypatch):
    monkeypatch.setenv("TEAM_PRODUKTIVCODE", "app/")
    monkeypatch.setenv("TEAM_TEST_ORDNER", "pruefungen")
    stufe = dict(SCHNITT[0], datei="app/werkzeug.sh", titel="Einstieg",
                 inhalt="das Gerüst des Einstiegs mit Startblock; dazu der Abnahmetest in pytest mit tmp_path.")
    text = planer.anfrage_vorlage({"text": "Auftrag.", "dateien": [], "sprache": BASH}, tmp_path, [stufe], [], stufe)
    teil = text[text.index("=== WISSEN ==="):text.index("=== AUFTRAG ===")]
    assert "Ein Skript unter `app/`" in teil and "Die Tests liegen unter `pruefungen/`" in teil, teil[:600]
    assert "`src/" not in teil and "`tests/" not in teil


def test_ohne_karten_ist_die_anfrage_zeichen_fuer_zeichen_wie_vorher(tmp_path, monkeypatch):
    monkeypatch.setattr(wissen, "ORDNER", tmp_path / "leer")
    a = {"text": AUFTRAG, "dateien": [], "sprache": BASH}
    text = planer.anfrage_vorlage(a, tmp_path, SCHNITT, [], SCHNITT[0])
    assert text == (f"{planer.vorgaben(BASH, tmp_path)['vorlage']}\n=== AUFTRAG ===\n{AUFTRAG}\n=== SCHNITT ===\n"
                    f"{planer.schnitt_text(SCHNITT)}\n=== DIESE STUFE ===\n{planer.schnitt_text(SCHNITT)}"
                    f"\n=== FRÜHERE STUFEN ===\nkeine\n\n=== DATEIEN ===\n")


def test_passt_die_anfrage_mit_karten_nicht_ins_fenster_fallen_die_karten_weg(tmp_path, monkeypatch):
    a = {"text": AUFTRAG, "dateien": [], "sprache": BASH}
    echt = wissen.ORDNER
    monkeypatch.setattr(wissen, "ORDNER", tmp_path / "leer")
    ohne = planer.anfrage_vorlage(a, tmp_path, SCHNITT, [], SCHNITT[0])
    monkeypatch.setattr(wissen, "ORDNER", echt)
    monkeypatch.setitem(bauauftrag.GRENZE, planer.MODELL, bauauftrag.schaetze(ohne) + 10)
    assert planer.anfrage_vorlage(a, tmp_path, SCHNITT, [], SCHNITT[0]) == ohne
    monkeypatch.setitem(bauauftrag.GRENZE, planer.MODELL, bauauftrag.schaetze(ohne) - 10)
    with pytest.raises(planer.PlanFalsch, match="Anfrage Stufe 1 zu groß"):
        planer.anfrage_vorlage(a, tmp_path, SCHNITT, [], SCHNITT[0])


def test_die_annahmen_des_plans_nennen_die_karten_je_stufe(tmp_path, monkeypatch):
    kopf = {"Plan": "Kaskade 1 " + S + " Systemstand", "Typ": "Produkt", "Auftrag": "zeigt den Systemstand.",
            "Vorbild": "keins"}
    a = {"text": AUFTRAG, "kopf": kopf, "rumpf": "## Schnittstelle\n\n- status.\n", "sprache": BASH,
         "pfad": "plans/team-kaskade-1-systemstand/auftrag.md"}
    vorlage = "**Umsetzung:** neu.\n\n```bash\n#!/usr/bin/env bash\nset -euo pipefail\n\nv() {\n    :\n}\n\nv\n```"
    fokus = ["naht: status.v: v sagt nichts."]
    text = planer.plan_text(a, SCHNITT, [vorlage], fokus)
    namen = ", ".join(Path(k.datei).stem for k, _ in wissen.auswahl("bash", AUFTRAG, planer.schnitt_text(SCHNITT),
                                                                    titel=SCHNITT[0]["titel"]))
    assert ("\n- Wissen in der Anfrage nach der Vorlage (werkbank.py wissen bash <thema>): "
            f"Stufe 1: {namen}.\n") in text, text[text.find("## Annahmen"):]
    monkeypatch.setattr(wissen, "ORDNER", tmp_path / "leer")
    ohne = planer.plan_text(a, SCHNITT, [vorlage], fokus)
    assert "Wissen in der Anfrage" not in ohne and ohne.endswith("mit demselben Modell.\n"), ohne[-300:]


# --- (4) das Verb ---------------------------------------------------------------------------------------------------

def _wissen(cwd, *werte):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("TEAM_", "CLAUDE", "WERKBANK_"))}
    env.update(PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    return subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "wissen", *werte], cwd=cwd,
                          capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, timeout=60)


def _datei(sprache, name):
    return (wissen.ORDNER / sprache / name).read_text(encoding="utf-8")


def test_das_verb_nennt_die_sprachen_den_index_und_eine_karte(tmp_path):
    r = _wissen(tmp_path)
    assert r.returncode == 0, r.stderr
    assert "bash" in r.stdout and "wissen <sprache>" in r.stdout, r.stdout
    r = _wissen(tmp_path, "bash")
    assert (r.returncode, r.stdout) == (0, kitpfade.fuer_hier(_datei("bash", wissen.INDEX))), r.stderr
    for thema in ("quoting", "quoting.md", "QUOTING"):
        r = _wissen(tmp_path, "bash", thema)
        assert (r.returncode, r.stdout) == (0, _datei("bash", "quoting.md")), r.stderr
    r = _wissen(tmp_path, "bash", "Fehler und Exit-Codes")
    assert (r.returncode, r.stdout) == (0, _datei("bash", "fehler.md")), r.stderr


def test_unbekanntes_endet_mit_exit_2_und_nennt_was_es_gibt(tmp_path):
    r = _wissen(tmp_path, "cobol")
    assert r.returncode == 2 and "bash" in r.stderr and not r.stdout, r.stderr
    r = _wissen(tmp_path, "bash", "sudo")
    assert r.returncode == 2 and "kopieren" in r.stderr and "umgebung" in r.stderr, r.stderr
    assert "wissen bash" in r.stderr, "Die Meldung nennt den Index."
    r = _wissen(tmp_path, "bash", "quoting", "mehr")
    assert r.returncode == 2, r.stdout + r.stderr


def test_die_hilfe_nennt_das_verb(tmp_path):
    r = subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "--hilfe"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=60)
    assert "  wissen [<sprache> [<thema>]]" in r.stdout, r.stdout[-3000:]
