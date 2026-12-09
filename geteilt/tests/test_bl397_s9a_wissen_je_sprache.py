#!/usr/bin/env python3
"""Skizze H, Welle S9a (BL-397): Wissen je Sprache — der Installer legt die Karten, das Update hält sie aktuell, und
der Berater weiß, wie er nachschlägt.

DER ENTSCHEID (Owner, 2026-12-08, vor S9)
    Wörtlich: „Kannst du für alle Sprachen die in Frage kommen die Dokumentationen in "Markdown-Datei-Clustern" für das
    lokale Teamkit integrieren zum Abrufen bei der jeweiligen Installation, so aufbereitet dass der dortige Consultant
    bzw. Planer möglichst zweckbezogen und Kontextreduziert nachschlägt?“ Korrigiert: „Mindestens eine gute bis sehr
    gute Programmierqualität gewährleisten können.“ Entschieden wie empfohlen: eigene Spickzettel, Deutsch, Python
    und Bash zuerst. Je Sprache ein Ordner geteilt/werkbank/wissen/<sprache>/ mit index.md und Karten.

WAS HIER GEPRUEFT WIRD
    (1) install --lokal legt jede Karte jeder Sprache byte-gleich nach team/werkbank/wissen/<sprache>/, der Kit-Stand
        kennt sie, und das Briefing des Beraters sagt, wie er nachschlägt: erst der Index, dann eine Karte, nie der
        ganze Ordner.
    (2) Das Update holt eine gelöschte Karte zurück und setzt einen geänderten Index auf die Fassung des Kits; die
        Änderung nennt es und sichert sie (Kit-BL-270).
    (3) Die pwsh-Bahn legt den Ordner ebenso (blind geschrieben; der Nachweis steht in plans/windows-nachweis.md).
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_bl354_s5a_die_werkbank_im_kit as h5a  # noqa: E402

WISSEN = h5a.WURZEL / "geteilt" / "werkbank" / "wissen"


def _karten():
    """Je Datei unter geteilt/werkbank/wissen/<sprache>/ der Pfad relativ zu wissen/, mit /."""
    return sorted(p.relative_to(WISSEN).as_posix() for p in WISSEN.glob("*/*.md"))


def test_lokal_legt_jede_karte_und_das_briefing_nennt_den_weg(tmp_path):
    h5a._nur_im_kit()
    karten = _karten()
    assert "bash/index.md" in karten and len(karten) > 1, karten
    ziel = h5a._ziel(tmp_path)
    rc, aus = h5a._installiere(ziel, "--lokal")
    assert rc == 0, aus
    stand = (ziel / "team" / ".kit-stand").read_text(encoding="utf-8")
    for rel in karten:
        assert (ziel / "team" / "werkbank" / "wissen" / rel).read_bytes() == (WISSEN / rel).read_bytes(), rel
        assert f"team/werkbank/wissen/{rel}" in stand, rel
    briefing = (ziel / ".clinerules" / "consultant.md").read_text(encoding="utf-8")
    flach = " ".join(briefing.split())  # der Wortlaut zählt, nicht der Umbruch
    for satz in (" team/werkbank/werkbank.py wissen <sprache>`",
                 "erst der Index, dann die eine Karte, die passt; nie den ganzen Ordner",
                 "Für die Schnittstelle schlägst du im Wissen der Sprache nach"):
        assert satz in flach, satz
    assert "{{" not in briefing


def test_das_update_holt_eine_karte_zurueck_und_setzt_den_index_auf_das_kit(tmp_path):
    h5a._nur_im_kit()
    ziel = h5a._ziel(tmp_path)
    rc, aus = h5a._installiere(ziel, "--lokal")
    assert rc == 0, aus
    h5a._git(ziel, "add", "-A")
    h5a._git(ziel, "commit", "-qm", "Installation")
    ordner = ziel / "team" / "werkbank" / "wissen" / "bash"
    (ordner / "quoting.md").unlink()
    (ordner / "index.md").write_text("# im Projekt geaendert\n", encoding="utf-8")
    h5a._git(ziel, "add", "-A")
    h5a._git(ziel, "commit", "-qm", "Karten im Projekt geaendert")
    rc, aus = h5a._installiere(ziel, "--update", "--lokal")
    assert rc == 0, aus
    for name in ("quoting.md", "index.md"):
        assert (ordner / name).read_bytes() == (WISSEN / "bash" / name).read_bytes(), name
    assert "  ! team/werkbank/wissen/bash/index.md" in aus, aus[-3000:]


def test_die_pwsh_bahn_legt_den_ordner_ebenso():
    h5a._nur_im_kit()
    installer = (h5a.WURZEL / "pwsh" / "install.ps1").read_text(encoding="utf-8-sig")
    rumpf = installer[installer.index("function Kopiere-Werkbank"):installer.index("function Werkbank-Berater")]
    assert "'geteilt\\werkbank\\wissen'" in rumpf, "Kopiere-Werkbank legt die Karten nicht."
    assert 'team/werkbank/wissen/$($sprache.Name)/$($f.Name)' in rumpf, rumpf[-1500:]


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
