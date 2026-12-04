#!/usr/bin/env python3
"""BL-330, der spaetere Befehl: `vollautomatik --pruefen` — die Startpruefung
ohne Start.

WAS FEHLTE
    Die gemeinsame Startpruefung (`BL-330`, `BL-333`, `BL-336`) lief nur als
    erster Schritt eines Laufs. Der „Konsistenz-Check" der Scharfschalt-
    Sequenz war darum kein Befehl: Im Feld (`Feld G`) war er eine stille
    `&&`-Kette, die an der fehlenden Buchung anhielt, ohne etwas zu sagen —
    und gestartet wurde trotzdem, ohne Fokus.

WAS GEBAUT IST (Entscheid des Owners, 2026-12-04)
    `./vollautomatik.sh --pruefen` und `.\\vollautomatik.cmd --pruefen`
    fahren dieselbe Pruefung wie der Start, ohne zu starten: keine Rolle,
    kein Lauf-Log, und ein Stub aus `BL-326` wird NICHT als gesichtet
    vermerkt — sonst verbrauchte die Probe das eine Anhalten, und der echte
    Start liesse die halbe Arbeit durch. Den Phasen-Zeiger liest sie, wie der
    Start ihn laese, verwirft aber nichts. Exit wie `startpruefung.py`:
    0 nichts zu melden, 3 Warnungen, 2 ein Start hielte an. Der Schritt
    „Konsistenz-Check" der Sequenz ruft ihn — mit derselben Umgebung wie der
    Start, darum steht er jetzt hinter Budget und Fokus.
"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_bl326_abgebrochener_rollenaufruf as h326  # noqa: E402
import test_bl330_333_336_startpruefung as h330  # noqa: E402
from conftest import BASH, entrypoint_pfad, kit_pfad  # noqa: E402

BAHNEN = ("bash", "pwsh")
PLAN = "plans/ralph-kaskade-1-produkt.md"


def _pruefe(repo, bahn, *args, **zusatz):
    """Wie `_starte` in test_bl330_333_336, mit Argumenten."""
    import subprocess
    umgebung = h330._umgebung(TEAM_BUDGET_USD="99", **zusatz)
    if bahn == "bash":
        befehl = [BASH, "./vollautomatik.sh", *args]
    else:
        befehl = ["pwsh", "-NoProfile", "-NonInteractive", "-File",
                  "./vollautomatik.ps1", *args]
    r = subprocess.run(befehl, cwd=repo, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=umgebung,
                       timeout=300)
    return r.returncode, r.stdout + r.stderr


def _lauf_logs(repo):
    return sorted((repo / ".team-logs").glob("vollautomatik-*.log"))


@pytest.mark.parametrize("bahn", BAHNEN)
def test_pruefen_startet_nichts_und_schreibt_kein_lauf_log(tmp_path, bahn):
    """Vorher: „Unbekannte Option: --pruefen", Exit 2."""
    repo = h330._vollautomatik(tmp_path, bahn)
    rc, aus = _pruefe(repo, bahn, "--pruefen", TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 0, aus
    assert "STUB" not in aus, f"{bahn}: --pruefen hat eine Rolle gestartet:\n{aus}"
    assert "Red-Team-Fokus beim Start: gesetzt" in aus, aus
    assert "nichts zu melden" in aus and "Phase 1 (Ralph)" in aus, aus
    assert _lauf_logs(repo) == [], (
        f"{bahn}: --pruefen hat ein Lauf-Log geschrieben — team-status hielte "
        f"es fuer den letzten Lauf: {_lauf_logs(repo)}")


@pytest.mark.parametrize("bahn", BAHNEN)
def test_pruefen_ohne_fokus_endet_mit_2(tmp_path, bahn):
    """Dieselbe Pruefung wie der Start: ohne Fokus hielte er an."""
    repo = h330._vollautomatik(tmp_path, bahn)
    rc, aus = _pruefe(repo, bahn, "--pruefen")
    assert rc == 2, aus
    assert "Kein Red-Team-Fokus" in aus and "Ein Start hielte an" in aus, aus
    assert "STUB" not in aus, aus


@pytest.mark.parametrize("bahn", BAHNEN)
def test_pruefen_warnt_mit_3(tmp_path, bahn):
    repo = h330._vollautomatik(tmp_path, bahn)
    (repo / "notiz-herum.md").write_text("liegt herum\n", encoding="utf-8")
    rc, aus = _pruefe(repo, bahn, "--pruefen", TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 3, aus
    assert "notiz-herum.md" in aus and "ein Start liefe trotzdem" in aus, aus
    assert "STUB" not in aus and _lauf_logs(repo) == [], aus


@pytest.mark.parametrize("bahn", BAHNEN)
def test_pruefen_laesst_den_stub_ungesichtet(tmp_path, bahn):
    """Stub aus BL-326 und halbe Arbeit im Baum: Die Pruefung sagt, dass ein
    Start anhielte — und vermerkt nichts. Der echte Start haelt danach
    trotzdem an; haette die Probe den Stub vermerkt, liefe er durch."""
    repo = h330._vollautomatik(tmp_path, bahn)
    stub = h326._stub_datei(repo / ".ralph-logs", "stufe-5-20261010-214712.json")
    (repo / "src").mkdir(exist_ok=True)
    (repo / "src" / "halbe-arbeit.py").write_text("x = 1\n", encoding="utf-8")
    rc, aus = _pruefe(repo, bahn, "--pruefen", TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 2, aus
    assert "Kit-BL-326" in aus and "src/" in aus, aus
    assert "Ein Start hielte vor der ersten Rolle an" in aus, aus
    daten = json.loads(stub.read_text(encoding="utf-8"))
    assert not daten.get("team_gesichtet"), (
        f"{bahn}: --pruefen hat den Stub als gesichtet vermerkt: {daten}")
    rc, aus = _pruefe(repo, bahn, TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 42, (
        f"{bahn}: Nach der Probe haelt der echte Start nicht mehr an:\n{aus}")


@pytest.mark.parametrize("bahn", BAHNEN)
def test_pruefen_mit_stub_und_sauberem_baum_meldet_3(tmp_path, bahn):
    """Ein Start ginge weiter und nennte die Kostenluecke — fuer die Probe
    ist das etwas zu melden, kein „nichts"."""
    repo = h330._vollautomatik(tmp_path, bahn)
    stub = h326._stub_datei(repo / ".team-logs",
                            "frank-HM-3-v1-20261010-214712.json", rolle="frank")
    rc, aus = _pruefe(repo, bahn, "--pruefen", TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 3, aus
    assert "UNBEKANNT" in aus and "Kit-BL-326" in aus, aus
    assert not json.loads(stub.read_text(encoding="utf-8")).get("team_gesichtet")


@pytest.mark.parametrize("bahn", BAHNEN)
def test_pruefen_liest_den_zeiger_wie_der_start(tmp_path, bahn):
    """Nach einer Pause in Phase 3: Der Start nahme den Faden und den Fokus
    des Laufs auf — die Probe sagt das, ohne den Zeiger anzufassen."""
    repo = h330._vollautomatik(tmp_path, bahn)
    zeiger = repo / ".vollautomatik-state"
    inhalt = f"3\n{PLAN}|5\nNaht B\n"
    zeiger.write_text(inhalt, encoding="utf-8")
    rc, aus = _pruefe(repo, bahn, "--pruefen")
    assert rc == 0, aus
    assert "aus dem unterbrochenen Lauf übernommen" in aus, aus
    assert "Phase Red Team (marv)" in aus, aus
    assert zeiger.read_text(encoding="utf-8") == inhalt


@pytest.mark.parametrize("bahn", BAHNEN)
@pytest.mark.parametrize("fall", ("von-vorn", "alte-lage"))
def test_pruefen_verwirft_den_zeiger_nicht(tmp_path, bahn, fall):
    """Wo der Start den Zeiger verwuerfe (`--von-vorn`, geaenderte Lage),
    prueft die Probe ab Phase 1 und laesst ihn liegen."""
    repo = h330._vollautomatik(tmp_path, bahn)
    zeiger = repo / ".vollautomatik-state"
    lage = f"{PLAN}|5" if fall == "von-vorn" else "plans/anderer-plan.md|9"
    inhalt = f"3\n{lage}\nNaht B\n"
    zeiger.write_text(inhalt, encoding="utf-8")
    args = ("--von-vorn", "--pruefen") if fall == "von-vorn" else ("--pruefen",)
    rc, aus = _pruefe(repo, bahn, *args, TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 0, aus
    assert "Phase 1 (Ralph)" in aus and "verworfen" not in aus, aus
    assert zeiger.is_file() and zeiger.read_text(encoding="utf-8") == inhalt, (
        f"{bahn}: --pruefen hat den Phasen-Zeiger veraendert")


# --- Kopf, Briefing, Regel 4 --------------------------------------------------

@pytest.mark.parametrize("name", ("vollautomatik.sh", "vollautomatik.ps1"))
def test_kopf_und_zurueckweisung_nennen_pruefen(name):
    pfad = Path(entrypoint_pfad(name))
    if not pfad.is_file():
        pytest.skip(f"{name} liegt in dieser Ablage nicht")
    text = pfad.read_text(encoding="utf-8-sig")
    kopf = text.split("set -uo pipefail")[0] if name.endswith(".sh") \
        else text.split("#>")[0]
    assert "--pruefen" in kopf, f"{name}: Der Kopf (--hilfe) nennt --pruefen nicht"
    assert "erlaubt: --von-vorn, --pruefen, --hilfe" in text, name


def test_der_konsistenz_check_der_sequenz_ist_der_befehl():
    """Der Schritt ruft den Befehl, steht hinter dem Fokus und haengt den
    Start mit `&&` an — auf beiden Bahnen der Gegenueberstellung."""
    pfad = kit_pfad("prompts", "rolle-architekt.md")
    if not pfad.is_file():
        pytest.skip("rolle-architekt.md liegt hier nicht")
    text = " ".join(pfad.read_text(encoding="utf-8-sig").split())
    ruf = "".join(("{" * 2, "RUF", "}" * 2, "vollautomatik",
                   "{" * 2, "ENDUNG", "}" * 2))
    marke = "{" * 2  # in einer installierten Ablage ist die Marke ersetzt
    assert "Red-Team-Fokus → Konsistenz-Check → Start" in text, text[:200]
    if marke in text:
        assert f"{ruf} --pruefen" in text
    assert "./vollautomatik.sh --pruefen && ./vollautomatik.sh" in text
    assert ".\\vollautomatik.cmd --pruefen && .\\vollautomatik.cmd" in text


def test_regel_4_nennt_den_befehl():
    vorlage = Path(__file__).resolve().parents[2] / "bootstrap" / "CLAUDE.md.vorlage"
    if not vorlage.is_file():
        pytest.skip("die Vorlage liegt nur im Kit")
    text = " ".join(vorlage.read_text(encoding="utf-8").split())
    assert "Red-Team-Fokus → Konsistenz-Check → Start" in text
    assert "vollautomatik" in text and "--pruefen" in text


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
