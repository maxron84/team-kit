#!/usr/bin/env python3
"""BL-344 und BL-367: die Basis nach dem Update — was `kit_basis.py` nach
einem Update weiss, und was es daraus macht.

BL-344 (`Feld B`, 2026-10-26)
    Nach einer Handaufloesung rueckte die Basis der CLAUDE.md nie vor. Das
    erste Update mit `BL-311` legte einen Vorschlag mit neun Konfliktstellen
    vor; der Mensch loeste sie auf und uebernahm. Beim naechsten Update kamen
    elf Stellen — zehn davon seine Entscheidungen vom ersten Mal —, und weil
    bei einem Konflikt die ganze Datei stehen bleibt, trug das Update ab der
    ersten bewussten Abweichung nie wieder eine Regel selbst ein.
    Gebaut (Entscheid des Owners, 2026-12-04, wie empfohlen): Neben jedem
    Vorschlag liegt die gerenderte Kit-Fassung als ausstehende Basis, dazu
    die Pruefsumme der CLAUDE.md. Das naechste Update macht sie zur Basis,
    wenn die Datei seither geaendert ist, keine Konfliktmarken traegt und der
    Abgleich mit `--ours` sie unveraendert laesst. Dazu nennt der Vorschlag
    den Weg von Hand (`kit_basis.py schreiben --claude`).

BL-367 (`Feld I`, 2026-10-29)
    `backups/` im Fragment griff in jeder Tiefe — `src/<projekt>/backups/`
    wurde still nie versioniert. Und ein geaenderter Fragmenteintrag erreichte
    kein Bestandsprojekt: Das Update trug nur neue Zeilen nach, die alte blieb
    und griff weiter. Gebaut: `/backups/` im Fragment, und das Update entfernt
    eine Zeile der alten Basis, die die Kit-Fassung nicht mehr traegt, aus dem
    Kit-Block des Projekts, wenn sie dort unveraendert steht.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import kit_pfad

REPO_ROOT = Path(__file__).resolve().parents[2]
for _tools in (REPO_ROOT / "geteilt" / "tools", kit_pfad("tools")):
    if Path(_tools).is_dir():
        sys.path.insert(0, str(_tools))
        break
import kit_basis  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_bl311_update_traegt_nach as h311  # noqa: E402

# --- BL-344: die CLAUDE.md ------------------------------------------------------

B0 = ("# CLAUDE.md\n\n## Regeln\n\nRegel 1.\n\nRegel 2: so.\n\nRegel 3.\n\n"
      "## Ende\n")
# Das Kit formuliert Regel 2 um (der Konflikt) und bringt Regel 3a (sauber).
K1 = B0.replace("Regel 2: so.", "Regel 2: anders, sagt das Kit.").replace(
    "Regel 3.\n", "Regel 3.\n\nRegel 3a, neu im Kit.\n")
# Das naechste Kit bringt nur Regel 4.
K2 = K1.replace("Regel 3a, neu im Kit.\n", "Regel 3a, neu im Kit.\n\nRegel 4, neu.\n")
P0 = B0.replace("Regel 2: so.", "Regel 2: wie wir es halten.")
# Aufgeloest zugunsten des Projekts, Regel 3a uebernommen.
P1 = P0.replace("Regel 3.\n", "Regel 3.\n\nRegel 3a, neu im Kit.\n")


def _lage(tmp_path, projekt_text, basis=B0):
    projekt = tmp_path / "projekt"
    projekt.mkdir()
    (projekt / "CLAUDE.md").write_text(projekt_text, encoding="utf-8")
    h311._basis(projekt, "CLAUDE.md", basis)
    return projekt


def _update(tmp_path, projekt, kit_text, nr):
    """Ein Update mit der gerenderten Kit-Fassung `kit_text`."""
    neu = tmp_path / f"abgleich-{nr}" / "CLAUDE.md"
    neu.parent.mkdir()
    neu.write_text(kit_text, encoding="utf-8")
    rc = kit_basis.claude(str(projekt), str(tmp_path / "kein-kit"), str(neu),
                          str(projekt / "backups" / f"update-{nr}"),
                          str(neu.parent), "sh")
    return rc, neu


def _basis_text(projekt, name="CLAUDE.md"):
    pfad = projekt / "team" / ".kit-basis" / name
    return pfad.read_text(encoding="utf-8") if pfad.is_file() else None


def _ausstehend(projekt):
    return _basis_text(projekt, "CLAUDE.md.ausstehend")


def test_die_aufgeloeste_uebernahme_wird_basis(tmp_path, capsys):
    """Der Feldfall. Vorher: Exit 10, eine Konfliktstelle (die alte
    Entscheidung), Regel 4 nur im Vorschlag, die Datei unveraendert."""
    projekt = _lage(tmp_path, P0)
    rc, _ = _update(tmp_path, projekt, K1, 1)
    assert rc == kit_basis.OFFEN
    assert _basis_text(projekt) == B0, "die Basis bleibt beim Konflikt stehen"
    assert _ausstehend(projekt) == K1, "die Fassung des Vorschlags liegt bereit"
    # Der Mensch loest zugunsten des Projekts auf und uebernimmt.
    (projekt / "CLAUDE.md").write_text(P1, encoding="utf-8")
    capsys.readouterr()
    rc, _ = _update(tmp_path, projekt, K2, 2)
    aus = capsys.readouterr().out
    assert rc == 0, aus
    text = (projekt / "CLAUDE.md").read_text(encoding="utf-8")
    assert "Regel 4, neu." in text, f"Regel 4 ist nicht eingearbeitet:\n{aus}"
    assert "Regel 2: wie wir es halten." in text and "sagt das Kit" not in text, (
        "Die bewusst andere Regel 2 muss bleiben")
    assert "Kit-BL-344" in aus and "aufgenommen" in aus, aus
    assert _basis_text(projekt) == K2
    assert _ausstehend(projekt) is None, "die ausstehende Fassung ist erledigt"


def test_crlf_aus_dem_editor_haelt_die_uebernahme_nicht_auf(tmp_path):
    """Das Feld ist Windows: Der Editor schreibt die Datei mit CRLF zurueck.
    Verglichen wird der Text (`lesen` trennt das Zeilenende ab)."""
    projekt = _lage(tmp_path, P0.replace("\n", "\r\n"))
    assert _update(tmp_path, projekt, K1, 1)[0] == kit_basis.OFFEN
    (projekt / "CLAUDE.md").write_bytes(P1.replace("\n", "\r\n").encode("utf-8"))
    assert _update(tmp_path, projekt, K2, 2)[0] == 0
    roh = (projekt / "CLAUDE.md").read_bytes().decode("utf-8")
    assert "Regel 4, neu." in roh and "\n" not in roh.replace("\r\n", "")


def test_anders_bearbeitet_ist_keine_uebernahme(tmp_path):
    """Gegenfall aus der Uebergabe: Die Datei wurde nach dem Vorschlag nur an
    anderer Stelle geaendert, Regel 3a fehlt. Die Basis bleibt, der Vorschlag
    kommt wieder — und die Fassung bleibt fuer den naechsten Versuch liegen
    (vorher gab es keine)."""
    projekt = _lage(tmp_path, P0)
    assert _update(tmp_path, projekt, K1, 1)[0] == kit_basis.OFFEN
    (projekt / "CLAUDE.md").write_text(P0 + "\nEigene Regel, spaeter.\n",
                                       encoding="utf-8")
    rc, neu = _update(tmp_path, projekt, K2, 2)
    assert rc == kit_basis.OFFEN
    assert _basis_text(projekt) == B0
    assert _ausstehend(projekt) == K2
    vorschlag = (neu.parent / "CLAUDE.md.vorschlag").read_text(encoding="utf-8")
    assert "Regel 3a, neu im Kit." in vorschlag, "der Vorschlag bringt 3a wieder"


def test_konfliktmarken_halten_die_uebernahme_auf(tmp_path):
    """Kopiert, aber nicht aufgeloest: keine Uebernahme."""
    projekt = _lage(tmp_path, P0)
    rc, neu = _update(tmp_path, projekt, K1, 1)
    assert rc == kit_basis.OFFEN
    vorschlag = (neu.parent / "CLAUDE.md.vorschlag").read_text(encoding="utf-8")
    assert "<<<<<<< Projekt" in vorschlag
    (projekt / "CLAUDE.md").write_text(vorschlag, encoding="utf-8")
    assert _update(tmp_path, projekt, K2, 2)[0] == kit_basis.OFFEN
    assert _basis_text(projekt) == B0 and _ausstehend(projekt) == K2


def test_unveraendert_seit_dem_vorschlag_ist_keine_uebernahme(tmp_path):
    projekt = _lage(tmp_path, P0)
    assert _update(tmp_path, projekt, K1, 1)[0] == kit_basis.OFFEN
    assert _update(tmp_path, projekt, K2, 2)[0] == kit_basis.OFFEN
    assert _basis_text(projekt) == B0 and _ausstehend(projekt) == K2


def test_der_vorschlag_nennt_den_weg_von_hand(tmp_path, capsys):
    """Hinweis (2) der Uebergabe — und `schreiben --claude` raeumt die
    ausstehende Fassung ab, sonst ueberstimmte sie spaeter die Basis."""
    projekt = _lage(tmp_path, P0)
    rc, neu = _update(tmp_path, projekt, K1, 1)
    aus = capsys.readouterr().out
    assert rc == kit_basis.OFFEN
    zeile = [z for z in aus.splitlines() if " schreiben --ziel " in z]
    assert zeile and "--claude" in zeile[0] and "kit_basis.py" in zeile[0], aus
    assert str(neu.name) in zeile[0], zeile
    kit = h311._kit(tmp_path, "# leer\n")
    assert kit_basis.basis_schreiben(str(projekt), str(kit), str(neu)) == 0
    assert _basis_text(projekt) == K1 and _ausstehend(projekt) is None


def test_die_geschaetzte_basis_rueckt_nach_der_uebernahme_vor(tmp_path, capsys):
    """Der Weg, den das Feld genommen hat: erstes Update mit geschaetzter
    Basis (nur ein Vorschlag, auch ohne Konflikt), uebernommen — das zweite
    Update arbeitet die neue Regel ein, statt wieder vorzuschlagen."""
    kit = tmp_path / "kit"
    (kit / "bootstrap").mkdir(parents=True)
    h311._git(kit, "init", "-q")
    vorlage = kit / "bootstrap" / "CLAUDE.md.vorlage"
    vorlage.write_text(B0, encoding="utf-8")
    h311._git(kit, "add", "-A")
    h311._git(kit, "commit", "-q", "-m", "alt")
    projekt = tmp_path / "projekt"
    projekt.mkdir()
    eigen = B0 + "\nEigene Regel.\n"
    (projekt / "CLAUDE.md").write_text(eigen, encoding="utf-8")
    neu = tmp_path / "abgleich-1" / "CLAUDE.md"
    neu.parent.mkdir()
    neu.write_text(K1, encoding="utf-8")
    rc = kit_basis.claude(str(projekt), str(kit), str(neu),
                          str(projekt / "backups" / "update-1"), str(neu.parent), "sh")
    assert rc == kit_basis.OFFEN
    vorschlag = (neu.parent / "CLAUDE.md.vorschlag").read_text(encoding="utf-8")
    assert "<<<<<<<" not in vorschlag, "hier ohne Konflikt: nur geschaetzt"
    (projekt / "CLAUDE.md").write_text(vorschlag, encoding="utf-8")
    capsys.readouterr()
    rc, _ = _update(tmp_path, projekt, K2, 2)
    aus = capsys.readouterr().out
    assert rc == 0, aus
    text = (projekt / "CLAUDE.md").read_text(encoding="utf-8")
    assert "Regel 4, neu." in text and "Eigene Regel." in text, aus
    assert _basis_text(projekt) == K2


# --- BL-367: das Fragment und der Ersetzungsweg --------------------------------

FRAGMENT = REPO_ROOT / "bootstrap" / "gitignore.fragment"
# Ordnerzeilen, die in jeder Tiefe greifen duerfen — mit Grund (BL-367).
TIEFE_ERLAUBT = {
    ".ralph-logs/": "Punkt-Ordner des Kits; kein Projekt nennt einen eigenen so",
    ".team-logs/": "Punkt-Ordner des Kits",
    ".team-loop.lock.d/": "Punkt-Ordner des Kits (Ersatzsperre, BL-190)",
    ".team-protokolle/": "Punkt-Ordner des Kits (BL-242)",
}


def _fragment():
    if not FRAGMENT.is_file():
        pytest.skip("das Fragment liegt nur im Kit")
    return FRAGMENT.read_text(encoding="utf-8")


def _ignoriert(repo, pfad):
    r = subprocess.run(["git", "-C", str(repo), "check-ignore", "-q", "--no-index",
                        pfad], capture_output=True)
    return r.returncode == 0


def test_das_fragment_bindet_backups_an_die_wurzel(tmp_path):
    """Der Feldfall, nachgestellt wie in der Triage. Vorher: Zeile 22 traf
    `src/x/backups/a`."""
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
    (repo / ".gitignore").write_text(_fragment(), encoding="utf-8")
    assert not _ignoriert(repo, "src/x/backups/stand.xml"), (
        "Ein Ordner backups/ im Produktivcode wird still nie versioniert")
    assert _ignoriert(repo, "backups/update-1/CLAUDE.md"), (
        "Die Sicherung des Updates in der Wurzel bleibt ignoriert")


def test_keine_ordnerzeile_greift_ohne_grund_in_jeder_tiefe():
    """Die Gattung: Eine Ordnerzeile ohne Schraegstrich am Anfang oder in der
    Mitte trifft auch `src/<x>/<zeile>`."""
    funde = []
    for zeile in h311.kit_basis.fragment_zeilen(_fragment()):
        z = zeile.strip()
        if not z.endswith("/") or "/" in z[:-1] or z in TIEFE_ERLAUBT:
            continue
        funde.append(z)
    assert not funde, (
        f"Diese Ordnerzeilen greifen in jeder Tiefe, auch im Produktivcode: "
        f"{funde} — an die Wurzel binden (`/name/`) oder mit Grund in "
        f"TIEFE_ERLAUBT (BL-367)")


ALT = ("\n# --- T.E.A.M.-Loop-Laufzeitartefakte (T.E.A.M.-Starterkit) ---\n"
       ".team-logs/\n.budget-ledger.lock\nbackups/\n.team-protokolle/\n")
NEU = ALT.replace("backups/\n", "/backups/\n")


def _gitignore_lage(tmp_path, projekt_text, basis=ALT, kit=NEU):
    kit_ordner = h311._kit(tmp_path, kit)
    projekt = tmp_path / "projekt"
    projekt.mkdir()
    (projekt / ".gitignore").write_text(projekt_text, encoding="utf-8")
    h311._basis(projekt, "gitignore.fragment", basis)
    return projekt, kit_ordner


def test_das_update_ersetzt_die_alte_zeile_im_kit_block(tmp_path, capsys):
    """Vorher: `/backups/` kam dazu, `backups/` blieb und griff weiter."""
    projekt, kit = _gitignore_lage(tmp_path, "node_modules/\n" + ALT)
    assert kit_basis.gitignore(str(projekt), str(kit)) == 0
    zeilen = (projekt / ".gitignore").read_text(encoding="utf-8").split("\n")
    assert "backups/" not in zeilen, zeilen
    assert "/backups/" in zeilen and "node_modules/" in zeilen, zeilen
    aus = capsys.readouterr().out
    assert "Kit-BL-367" in aus and "backups/" in aus, aus


def test_eine_eigene_zeile_vor_dem_block_bleibt(tmp_path):
    projekt, kit = _gitignore_lage(tmp_path, "# eigen\nbackups/\n" + ALT)
    kit_basis.gitignore(str(projekt), str(kit))
    text = (projekt / ".gitignore").read_text(encoding="utf-8")
    eigen, block = text.split("T.E.A.M.-Loop-Laufzeitartefakte")
    assert "backups/" in eigen.split("\n"), "die eigene Zeile des Projekts bleibt"
    assert "backups/" not in block.split("\n"), "die im Kit-Block geht"


def test_eine_geaenderte_zeile_im_block_bleibt(tmp_path):
    """Unveraendert heisst wortgleich — `backups/  # unsere` hat das Projekt
    angefasst, sie bleibt."""
    eigen = ALT.replace("backups/\n", "backups/  # unsere\n")
    projekt, kit = _gitignore_lage(tmp_path, eigen)
    kit_basis.gitignore(str(projekt), str(kit))
    assert "backups/  # unsere" in (projekt / ".gitignore").read_text(encoding="utf-8")


def test_der_projektfix_ueberlebt_das_update(tmp_path):
    """Gegenprobe (`Feld I` hat von Hand `/backups/` gesetzt): Die neue Zeile
    steht schon, die alte nicht mehr — nichts zu tun, die Datei bleibt."""
    vorher = NEU
    projekt, kit = _gitignore_lage(tmp_path, vorher)
    kit_basis.gitignore(str(projekt), str(kit))
    assert (projekt / ".gitignore").read_text(encoding="utf-8") == vorher


@pytest.mark.parametrize("bahn", ("bash", "pwsh"))
def test_das_update_eines_bestandsprojekts(tmp_path, bahn):
    """Durch den Installer: ein Projekt mit der alten Zeile in Basis und
    Block. Danach steht `/backups/` da, `backups/` nicht mehr, gemeldet."""
    ziel = tmp_path / "projekt"
    ziel.mkdir()
    for args in (("init", "-q"), ("config", "user.email", "t@l"),
                 ("config", "user.name", "T")):
        subprocess.run(["git", "-C", str(ziel), *args], check=True, capture_output=True)
    rc, aus = h311._installer(bahn, ziel)
    assert rc == 0, aus[-2000:]
    basis = ziel / "team" / ".kit-basis" / "gitignore.fragment"
    for pfad in (ziel / ".gitignore", basis):
        text = pfad.read_text(encoding="utf-8")
        assert re.search(r"^/backups/\r?$", text, re.M), (pfad, text)
        pfad.write_bytes(re.sub(r"^/backups/(\r?)$", r"backups/\1", text,
                                flags=re.M).encode("utf-8"))
    subprocess.run(["git", "-C", str(ziel), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(ziel), "commit", "-qm", "alt"],
                   check=True, capture_output=True)
    rc, aus = h311._installer(bahn, ziel, "--update" if bahn == "bash" else "-Update")
    assert rc == 0, aus[-3000:]
    zeilen = (ziel / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert "/backups/" in zeilen and "backups/" not in zeilen, zeilen
    assert "Kit-BL-367" in aus, aus[-3000:]
    assert not _ignoriert(ziel, "src/x/backups/a.txt")


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
