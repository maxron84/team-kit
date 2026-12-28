"""Skizze H, Welle S95 (Kit-BL-686): Der Mensch sagt dem Berater, was ab jetzt für das ganze Projekt gilt.

DER ANLASS (2026-12-28, ein Projekt in Flutter)
    Der Owner: „Wie kann ich die Specs bearbeiten, hier als Beispiel zu Mobile First statt Web?“ und „Ich möchte es
    einfach dem Berater sagen.“ Nachgespielt mit dem lokalen Modell: Als eigener Satz stand es danach in AGENTS.md,
    hinter einem „Weiter.“ nur im Gespräch, und die nächste Aufgabe in Cline hätte nichts mehr davon gewusst.
    (1) Das Briefing sagt, wo die Vorgaben stehen, dass sie zuerst eingetragen werden und dass der Auftrag sie nennt.
    (2) Die Stellen, die es dafür nennt, gibt es in der Vorlage.
    (3) Ein Update lässt AGENTS.md stehen, wie der Mensch sie haben will.
    (4) Das Howto zeigt es mit Beispielen und sagt, was keine Vorgabe ist.
"""
import re
from pathlib import Path

import pytest

KIT = Path(__file__).resolve().parents[3]


def _text(*wo):
    datei = KIT.joinpath(*wo)
    if not datei.is_file():
        pytest.skip(f"{wo[-1]} liegt nur im Kit")
    return datei.read_text(encoding="utf-8")


def _regel():
    """Der eine Punkt des Briefings, in einer Zeile."""
    punkte = re.findall(r"(?ms)^- (.*?)(?=^- |^## )", _text("bootstrap", "consultant.md"))
    treffer = [" ".join(p.split()) for p in punkte if "Kit-BL-686" in p]
    assert len(treffer) == 1, "genau eine Regel"
    return treffer[0]


def test_das_briefing_traegt_ein_was_ab_jetzt_gilt():
    regel = _regel()
    for teil in ("„Specs“", "„Vorgaben“", "`AGENTS.md`", "ab jetzt für das ganze Projekt gilt", "neben einem „Weiter“",
                 "als Erstes", "`## Regeln`", "committest du", "in einem Satz, was jetzt dort steht", "mit A und B"):
        assert teil in regel, teil


def test_was_eine_kaskade_betrifft_steht_auch_in_ihrem_auftrag():
    regel, briefing = _regel(), " ".join(_text("bootstrap", "consultant.md").split())
    # seit Welle S98 (Kit-BL-689) gibt das Kit sie selbst mit, vorher sollte der Berater daran denken
    assert "Die Regeln dort gibt das Kit `plan`, Harry, Marv und Frank selbst mit" in regel
    assert "Im Auftrag stehen nur Entscheide dieser Kaskade." in briefing, "beide Regeln passen nur so zusammen"


def test_die_regeln_liest_nur_eine_stelle():
    """Stimmt der Satz nicht mehr, muss die Regel sich mit ändern: Bis Welle S98 las plan die Datei gar nicht."""
    werkbank = Path(__file__).resolve().parents[1]
    lesen = sorted(p.name for p in werkbank.glob("*.py") if '"AGENTS.md"' in p.read_text(encoding="utf-8"))
    assert lesen == ["diagramm.py", "handabnahme.py", "projektregeln.py"]
    nutzen = sorted(p.name for p in werkbank.glob("*.py") if "projektregeln.fuer_" in p.read_text(encoding="utf-8"))
    assert nutzen == ["frank.py", "planer.py", "sweep.py"]


def test_die_stellen_gibt_es_in_der_vorlage():
    vorlage = _text("bootstrap", "AGENTS.md.vorlage")
    assert "\n## Regeln\n" in vorlage
    for zeile in ("| Zweck |", "| Technik |", "| Auslieferung |"):
        assert zeile in vorlage, zeile


def test_ein_update_laesst_die_vorgaben_stehen():
    """kopiere() überspringt, was schon da ist, und AGENTS.md kommt nur über kopiere() ins Projekt."""
    skript = _text("bash", "install.sh")
    assert re.search(r'^\s*kopiere "\$KIT/bootstrap/AGENTS\.md\.vorlage"\s+"AGENTS\.md"$', skript, re.M)
    rumpf = skript[skript.index("\nkopiere() {"):]
    assert 'if [ -e "$ziel" ] && [ "$FORCE" -eq 0 ]; then' in rumpf[:rumpf.index("\n}")]


def test_das_howto_zeigt_es_mit_beispielen():
    howto = _text("doku", "howto-lokal-mit-cline.md")
    start = howto.index("### Deine Vorgaben ändern, auch mitten im Projekt")
    kapitel = " ".join(howto[start:howto.index("\n## ", start)].split())
    for teil in ("sagst du es dem Berater", "„Ändere die Specs: Mobile First statt Web.“",
                 "die App ist für meine Eltern", "an ein „Weiter.“ anhängen", "ändert sich dadurch nicht von selbst",
                 "keine Vorgabe, sondern die nächste Kaskade", "Von Hand geht es auch"):
        assert teil in kapitel, teil
