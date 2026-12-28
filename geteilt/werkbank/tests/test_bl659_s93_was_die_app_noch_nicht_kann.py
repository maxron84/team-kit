"""Welle S93 (Kit-BL-659): Was eine App in Flutter mit dem Kit noch nicht kann, erfährt der Mensch gleich.

DER ANLASS (2026-12-28, Gespräche der Probe mit dem Berater)
    „Ich möchte meine Liste auch auf dem Laptop haben“ und „Das Handy soll mich erinnern“: Der Berater bot beide Male
    ein weiteres Paket an und schrieb es in den Auftrag. Das Kit legt pubspec.yaml einmal an, und keine Stufe ändert sie.
    Der Mensch hätte es erst nach dem Planen erfahren, rund eine halbe Stunde später.

GEPRÜFT
    Das Gerüst hat genau die zwei Pakete, die Berater, Karte und Howto nennen; kommt eins dazu, wird das hier rot, und
    alle drei gehören nachgezogen. Der Berater sagt sofort, was nicht geht, und bietet an, was dem am nächsten kommt;
    das Howto sagt dasselbe, und die Karte, die der Bau dafür bekommt, gibt es.
"""
from pathlib import Path

import flutterprojekt
import pytest
import wissen

KIT = Path(flutterprojekt.__file__).resolve().parents[2]
PAKETE = {"material_ui", "shared_preferences"}


def _text(*wo):
    datei = KIT.joinpath(*wo)
    if not datei.is_file():
        pytest.skip(f"{wo[-1]} liegt nur im Kit")
    return " ".join(datei.read_text(encoding="utf-8").split())


def test_das_geruest_hat_genau_diese_pakete(tmp_path):
    (tmp_path / "pubspec.yaml").write_text(
        "environment:\n  sdk: ^3.14.0\n\ndependencies:\n  flutter:\n    sdk: flutter\n  material_ui: ^1.1.0\n",
        encoding="utf-8")
    text = flutterprojekt._pubspec(tmp_path, "todoliste", "Todoliste", "")
    teil = text[text.index("\ndependencies:\n"):text.index("\ndev_dependencies:\n")]
    assert {z.split(":")[0].strip() for z in teil.splitlines() if z.startswith("  ") and z[2] != " "} == {
        "flutter", *PAKETE}


def test_der_berater_sagt_es_gleich():
    briefing = _text("bootstrap", "consultant.md")
    for teil in ("Zwei Pakete stehen schon darin und reichen fast immer: `material_ui`", "und `shared_preferences`",
                 "Ein weiteres baut das Kit noch nicht ein, du schlägst auch keins vor.",
                 "Eine Datei öffnen oder ablegen, eine Meldung des Handys, solange die App zu ist, Fotos, Ton, Karten "
                 "und das Internet gehen deshalb nicht: Das sagst du dem Menschen gleich, in einem Satz und ohne "
                 "Fachwörter",
                 "die Liste kopieren und auf dem anderen Gerät einfügen (Karte `weitergeben`)",
                 "beim Öffnen steht oben, was heute fällig oder überfällig ist",
                 "kommt sein Wunsch wörtlich als Skizze in die Roadmap (Kit-BL-659)"):
        assert teil in briefing, teil
    assert "Ein weiteres Paket schlägst du nur vor" not in briefing


def test_das_howto_sagt_es_auch():
    howto = _text("doku", "howto-lokal-mit-cline.md")
    stelle = howto[howto.index("**Was mit dem Kit noch nicht geht.**"):][:1600]
    for teil in ("Weitere baut das Kit noch nicht ein.", "Ein Knopf kopiert sie als Text.",
                 "steht oben, was heute fällig oder überfällig ist",
                 "eine Datei öffnen oder ablegen, Fotos, Ton, Karten, Daten aus dem Internet"):
        assert teil in stelle, teil


def test_die_karte_dafuer_gibt_es():
    karte = (wissen.ORDNER / "flutter" / "weitergeben.md").read_text(encoding="utf-8")
    assert karte.startswith("# Weitergeben: kopieren und einfügen\n") and "`file_picker`" in karte
