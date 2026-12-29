#!/usr/bin/env python3
"""Skizze H, Welle S7e: eine Verantwortung je Kaskade (BL-388) und die Lehren aus dem ersten Gespräch mit dem Berater
in `Feld J` (BL-389).

DER HERGANG (2026-12-08)
    Der Berater legte für Kaskade 1 eine Frage mit drei nummerierten Antworten vor: Systemstand, Beratung, Setup. Der
    Owner antwortete auf jede Nummer, und der Berater schrieb einen Auftrag mit allen drei. Darauf der Owner, wörtlich:
    „K1 baut nur Systemstand, Beratung und Setup werden jeweils eigene Kaskaden. Das lokale Teamkit muss lernen,
    Projektschritte möglichst granular zu gestalten. SRP Prinzip. An den Teamkitverwalter, das so festhalten und
    künftig einplanen!“ Das Gegenlesen des Mitschnitts fand dazu: Englisch zwischen den Werkzeugaufrufen, gleichzeitige
    Befehle in Cline (der Commit lief, bevor die Datei geschrieben war), Lesen außerhalb des Projekts, den eigenen
    Mitschnitt und Clines Bitte um eine Verdichtung, geführt als „Mensch“. Und ein geändertes Briefing des Kits
    erreichte ein Projekt nie: install --lokal legt es nur an, wenn es fehlt.

WAS HIER GEPRUEFT WIRD
    (1) install --lokal legt das Briefing mit der Regel: ein Auftrag, eine Verantwortung, jede weitere eine Skizze in
        der Roadmap; die Antworten einer Frage mit A, B und C; Deutsch; aufeinander aufbauende Befehle mit &&; das Kit
        nur über kit-melden; den Mitschnitt nie. Die CLAUDE.md und das Briefing des Architekten tragen die Regel auch.
    (2) Der Vermittler führt Clines Bitte um eine Verdichtung im Mitschnitt unter eigenem Namen.
    (3) install --update --lokal hebt ein Briefing, das seit einer früheren Fassung des Kits unverändert ist, auf die
        jetzige. Ein geändertes bleibt, und das Update legt einen Vorschlag daneben, mit den Regeln des Kits und der
        Anpassung des Projekts.
"""
import re
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_bl354_s5a_die_werkbank_im_kit as h5a  # noqa: E402

VORLAGE = "bootstrap/consultant.md"
REGEL = "**Eine Kaskade baut eine Sache,**"


def _briefing(ziel):
    return (ziel / ".clinerules" / "consultant.md").read_text(encoding="utf-8")


def _erste_fassung_gerendert(jetzt_gerendert):
    """Die erste Fassung des Briefings aus der Geschichte des Kits, mit den Werten des Projekts gefüllt — so, wie
    ein Projekt sie damals bekam. Ohne Geschichte (kein Git-Klon) übersprungen."""
    def git(*args):
        return subprocess.run(["git", "-C", str(h5a.WURZEL), *args], capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
    erster = git("log", "--diff-filter=A", "--format=%h", "--", VORLAGE).stdout.split()
    if not erster:
        pytest.skip("Das Kit ist kein Git-Klon mit Geschichte.")
    alt = git("show", f"{erster[-1]}:{VORLAGE}").stdout.replace("\r\n", "\n")
    sys.path.insert(0, str(h5a.WURZEL / "geteilt" / "tools"))
    import kit_basis
    werte = kit_basis._werte((h5a.WURZEL / VORLAGE).read_text(encoding="utf-8"), jetzt_gerendert)
    for name, wert in werte.items():
        alt = alt.replace("{{" + name + "}}", wert)
    assert alt != jetzt_gerendert, "Die erste Fassung gleicht der jetzigen: Der Test prüfte nichts."
    return alt


def _committe(ziel, text):
    (ziel / ".clinerules" / "consultant.md").write_text(text, encoding="utf-8")
    h5a._git(ziel, "add", "-A")
    h5a._git(ziel, "commit", "-qm", "Briefing")


def test_das_briefing_schneidet_je_verantwortung_und_die_regeln_tragen_es_mit(tmp_path):
    h5a._nur_im_kit()
    ziel = h5a._ziel(tmp_path)
    rc, aus = h5a._installiere(ziel, "--lokal")
    assert rc == 0, aus
    text = _briefing(ziel)
    flach = " ".join(text.split())
    for satz in (REGEL, "jede weitere wird eine Skizze in `plans/roadmap-skizzen.md`",
                 "<nur, was der Mensch zu dieser Kaskade gesagt hat, in seinen Worten>",
                 "Ist seine Antwort mehrdeutig, fragst du nach.",
                 "Du schreibst Deutsch mit ä, ö, ü und ß, in Dateien und auch zwischen deinen Werkzeugaufrufen, und duzt",
                 "Befehle, die aufeinander aufbauen, verbindest du mit `&&`",
                 "einen Fehler des Kits meldet der Mensch mit `./kit-melden.sh`",
                 "den Mitschnitt unter `consultant/` nie"):
        assert satz in flach, satz
    assert "{{" not in text, [z for z in text.splitlines() if "{{" in z][:3]
    # Kit-BL-420 (Welle S15a): mit --lokal steht die Regel in AGENTS.md, die CLAUDE.md-Vorlage trägt sie weiter
    regeln = (ziel / "AGENTS.md").read_text(encoding="utf-8")
    assert "**Eine Kaskade, eine Verantwortung:**" in regeln and not (ziel / "CLAUDE.md").exists()
    vorlage = (h5a.WURZEL / "bootstrap" / "CLAUDE.md.vorlage").read_text(encoding="utf-8")
    assert "**Eine Kaskade, eine Verantwortung**" in vorlage
    architekt = (ziel / "team" / "prompts" / "rolle-architekt.md").read_text(encoding="utf-8")
    assert "je Verantwortung eine Kaskade" in architekt


def test_der_mitschnitt_fuehrt_clines_verdichtung_unter_eigenem_namen():
    h5a._nur_im_kit()  # in einer Installation liegt die Werkbank unter team/, nicht unter geteilt/
    sys.path.insert(0, str(h5a.WURZEL / "geteilt" / "werkbank"))
    import consultant
    bitte = "Summarize this session for continuation. Be concise and factual.\n\n## Goal\nOne sentence"
    assert "**Cline (Verdichtung):** Summarize this session" in consultant.eintrag("t", "user", bitte, "x")
    assert "**Mensch:** Kaskade 1" in consultant.eintrag("t", "user", "Kaskade 1: der Auftrag", "x")


def test_das_update_hebt_ein_unveraendertes_briefing_auf_die_jetzige_fassung(tmp_path):
    h5a._nur_im_kit()
    ziel = h5a._ziel(tmp_path)
    rc, aus = h5a._installiere(ziel, "--lokal")
    assert rc == 0, aus
    jetzt = _briefing(ziel)
    _committe(ziel, _erste_fassung_gerendert(jetzt))
    rc, aus = h5a._installiere(ziel, "--update", "--lokal")
    assert rc == 0, aus
    assert _briefing(ziel) == jetzt, aus[-2000:]
    assert "auf die jetzige Fassung gehoben" in aus, aus[-2000:]


def test_ein_geaendertes_briefing_bleibt_und_das_update_legt_einen_vorschlag(tmp_path):
    h5a._nur_im_kit()
    ziel = h5a._ziel(tmp_path)
    rc, aus = h5a._installiere(ziel, "--lokal")
    assert rc == 0, aus
    projekt = _erste_fassung_gerendert(_briefing(ziel)) + "\nEigene Regel des Projekts.\n"
    _committe(ziel, projekt)
    rc, aus = h5a._installiere(ziel, "--update", "--lokal")
    assert rc == 0, aus
    assert _briefing(ziel) == projekt, "Ein geändertes Briefing gehört dem Projekt."
    assert ".clinerules/consultant.md liegt schon" in aus, aus[-2000:]
    m = re.search(r"cp \"([^\"]+consultant\.md\.vorschlag)\"", aus)
    assert m, aus[-2000:]
    vorschlag = Path(m.group(1)).read_text(encoding="utf-8")
    assert REGEL in vorschlag and vorschlag.rstrip().endswith("Eigene Regel des Projekts."), vorschlag[-600:]
    # Kit-BL-710: Das Kit hat den Text ganz neu geschrieben; eine reine Ergänzung kommt ohne Konfliktmarken mit
    assert "<<<<<<<" not in vorschlag and "Konflikt" not in aus.split("consultant.md.vorschlag")[0][-400:], aus[-2000:]


def test_nur_eine_reine_ergaenzung_kommt_ans_ende():
    h5a._nur_im_kit()
    sys.path.insert(0, str(h5a.WURZEL / "geteilt" / "tools"))
    import kit_basis
    basis = "# A\n\n- eins\n- zwei\n"
    assert kit_basis.nur_ergaenzt("# A\n\n- eins\n- meins\n- zwei\n\nNoch eins.\n", basis) == "- meins\n\nNoch eins."
    assert kit_basis.nur_ergaenzt("# A\n\n- eins\n- anders\n", basis) is None, "geändert ist nicht ergänzt"
    assert kit_basis.nur_ergaenzt("# A\n\n- eins\n", basis) is None, "gelöscht ist nicht ergänzt"
    assert kit_basis.nur_ergaenzt(basis, basis) is None


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
