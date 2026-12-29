"""Skizze H, Welle S15a (Kit-BL-420): install --lokal legt AGENTS.md statt CLAUDE.md an.

DER ANLASS (2026-12-11)
    Nach Kaskade 1 in `Feld J` bemerkte der Owner, wörtlich: „wir haben standardmäßig eine CLAUDE.md auch für lokale
    Modelle angelegt. Wollen wir das ändern?“ Die CLAUDE.md trägt 850 Zeilen Regeln für Claude Code; im local kit
    liest sie niemand. Die Rollen laufen über die Werkbank mit eigenen Vorgaben, und Cline (4.1.28) lädt nur
    .clinerules/ und AGENTS.md des Projekts. Sein Entscheid: „Keine CLAUDE.md, Projekt in AGENTS.md“.

WAS HIER GEPRUEFT WIRD
    (1) install --lokal legt AGENTS.md an, gefüllt, mit Technik, Produktivcode, Tests, Prüfbefehl, der Regel „Eine
        Kaskade, eine Verantwortung“ und dem Verweis auf das Briefing des Beraters und TEAM.md; eine CLAUDE.md legt
        es nicht an, und die Schlussmeldung nennt AGENTS.md. Ohne --lokal bleibt es bei CLAUDE.md, ohne AGENTS.md.
    (2) Ein Update mit --lokal legt keine CLAUDE.md an und lässt AGENTS.md, wie das Projekt sie hat.
    (3) Die CLAUDE.md eines Bestandsprojekts bleibt bei install --lokal unangetastet.
    (4) Das Briefing des Beraters und die Werkbank (interview) nennen AGENTS.md; die pwsh-Bahn hat dieselben
        Stellen (am Quelltext, solange pwsh auf der Maschine fehlt).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_bl354_s5a_die_werkbank_im_kit as h5a  # noqa: E402

WURZEL = h5a.WURZEL
VORLAGE = WURZEL / "bootstrap" / "AGENTS.md.vorlage"
REGEL = "**Eine Kaskade, eine Verantwortung:**"


# --- (1) install --lokal ----------------------------------------------------------------------------------------------

def test_lokal_legt_agents_md_statt_claude_md_an(tmp_path):
    h5a._nur_im_kit()
    ziel = h5a._ziel(tmp_path)
    rc, aus = h5a._installiere(ziel, "--lokal")
    assert rc == 0, aus
    assert not (ziel / "CLAUDE.md").exists(), "Im local kit liest niemand eine CLAUDE.md."
    agents = (ziel / "AGENTS.md").read_text(encoding="utf-8")
    assert "{{" not in agents, [z for z in agents.splitlines() if "{{" in z][:3]
    assert agents.startswith(f"# AGENTS.md — {ziel.name}\n")
    for teil in ("| Technik | TODO: in AGENTS.md nachtragen |", "| Produktivcode | `src/` |", "| Tests | `tests/` |",
                 "| Prüfbefehl |", "`.clinerules/consultant.md`", "`TEAM.md`", REGEL, "`./kit-melden.sh`",
                 "`plans/roadmap-skizzen.md`"):
        assert teil in agents, teil
    assert len(agents.splitlines()) <= 40, "Kurz: Cline lädt die Datei in jede Anfrage."
    # Welle S56 (Kit-BL-421, Kit-BL-531): Mit --lokal endet der Installer kurz, ohne die Schritte fuer Claude Code;
    # ohne Zweck nennt er AGENTS.md mit dem Befehl, sie zu oeffnen.
    schluss = aus.split("Fertig — ")[-1]
    assert f'codium "{h5a.bash_pfad(ziel)}/AGENTS.md"' in schluss and "CLAUDE.md" not in schluss, aus


def test_ohne_lokal_bleibt_es_bei_claude_md(tmp_path):
    h5a._nur_im_kit()
    ziel = h5a._ziel(tmp_path)
    rc, aus = h5a._installiere(ziel)
    assert rc == 0, aus
    assert (ziel / "CLAUDE.md").is_file() and not (ziel / "AGENTS.md").exists()
    assert f'$EDITOR "{h5a.bash_pfad(ziel)}/CLAUDE.md"' in aus, aus


# --- (2) das Update ---------------------------------------------------------------------------------------------------

def test_ein_update_mit_lokal_legt_keine_claude_md_an_und_laesst_agents_md(tmp_path):
    h5a._nur_im_kit()
    ziel = h5a._ziel(tmp_path)
    assert h5a._installiere(ziel, "--lokal")[0] == 0
    agents = ziel / "AGENTS.md"
    agents.write_text(agents.read_text(encoding="utf-8").replace(
        "TODO: in AGENTS.md nachtragen — ein Satz, wofür es das Projekt gibt", "Ein Werkzeug für den Systemstand."),
        encoding="utf-8")
    vorher = agents.read_bytes()
    h5a._git(ziel, "add", "-A")
    h5a._git(ziel, "commit", "-qm", "eingerichtet")
    rc, aus = h5a._installiere(ziel, "--update", "--lokal")
    assert rc == 0, aus
    assert not (ziel / "CLAUDE.md").exists()
    assert agents.read_bytes() == vorher, "AGENTS.md gehört dem Projekt."


# --- (3) ein Bestandsprojekt ------------------------------------------------------------------------------------------

def test_die_claude_md_eines_bestandsprojekts_bleibt(tmp_path):
    h5a._nur_im_kit()
    ziel = h5a._ziel(tmp_path)
    (ziel / "CLAUDE.md").write_text("# Eigene Regeln\n", encoding="utf-8")
    h5a._git(ziel, "add", "-A")
    h5a._git(ziel, "commit", "-qm", "bestand")
    rc, aus = h5a._installiere(ziel, "--lokal")
    assert rc == 0, aus
    assert (ziel / "CLAUDE.md").read_text(encoding="utf-8") == "# Eigene Regeln\n"
    assert (ziel / "AGENTS.md").is_file()


# --- (4) Briefing, Werkbank, pwsh -------------------------------------------------------------------------------------

def test_briefing_werkbank_und_pwsh_nennen_agents_md():
    h5a._nur_im_kit()
    briefing = " ".join((WURZEL / "bootstrap" / "consultant.md").read_text(encoding="utf-8").split())
    assert "auf ein Wort des Menschen `AGENTS.md`" in briefing
    assert "`AGENTS.md` steht gleich unter diesem Text: was das Projekt ist, wo was liegt, sein Prüfbefehl." in briefing
    assert "CLAUDE.md" not in briefing
    interview = (WURZEL / "geteilt" / "werkbank" / "interview.py").read_text(encoding="utf-8")
    assert "Für AGENTS.md, Zeile Technik:" in interview and "Für CLAUDE.md" not in interview
    ps1 = (WURZEL / "pwsh" / "install.ps1").read_text(encoding="utf-8")
    for stelle in ("$Regeln = if ($Lokal) { 'AGENTS.md' } else { 'CLAUDE.md' }",
                   "Kopiere (Join-Path $KIT 'bootstrap\\AGENTS.md.vorlage') 'AGENTS.md'",
                   "'TODO: in ' + $Regeln + ' nachtragen'",
                   'notepad "$Ziel\\$Regeln"'):
        assert stelle in ps1, stelle
    assert VORLAGE.is_file()
