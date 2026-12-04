#!/usr/bin/env python3
r"""BL-365: Die Steuerzeichen-Pruefung meldete ein Byte, das schon am
Startstand in der Datei stand, als "Ergebnis dieses Laufs".

WAS IM FELD PASSIERT IST (`Feld H`, 2026-11-02)
    Fix-Phase einer Vollautomatik mit vielen kleinen Funden. Franks
    CHANGELOG-Eintrag zu einem Fund schrieb ein `\r` aus dem Text als echtes
    CR; die Pruefung aus `BL-327` stoppte zu Recht mit Exit 45. Der Mensch
    startete neu, ohne zu reparieren. Der naechste Frank behob seinen Fund
    sauber, schrieb seinen Eintrag - und stoppte an demselben alten Byte, jetzt
    `CHANGELOG.md:54`; der dritte ebenso (`:55`). Ursache: `--seit` nahm die
    Dateien, die die Commits anfassen, und las jede GANZ aus dem Commit.

WAS GEBAUT IST
    `steuerzeichen.py pruefen --seit REV` ermittelt je beruehrter Datei die
    Funde an REV und an HEAD und gleicht sie ueber den Zeileninhalt ab (mit
    dem Byte und seiner Spalte; die Nummer wandert). Was schon dastand, ist
    ein Hinweis "stand schon vor diesem Lauf da", kein Exit 3. Gezaehlt als
    Multimenge, und nicht ueber die Zeilen des Diffs: Eine Datei mit einem
    einzelnen CR fuehrt git als `-text`. Die Modi ohne `--seit` bleiben.

WIE DIE STEUERZEICHEN IN DIESE DATEI KOMMEN: GAR NICHT
    Wie in `test_bl327`: Jedes Byte entsteht zur Laufzeit aus seiner Zahl -
    sonst waere der Kit-Test ueber die versionierten Dateien an dieser Datei
    rot.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_bl327_steuerzeichen_im_ergebnis as h  # noqa: E402

LF, CR = h.LF, h.CR

ALT = b"- Fix HM-3: Aufruf `." + CR + b"un.cmd` (alter Eintrag)" + LF
KOPF = b"# Changelog" + LF + LF + b"## [Unreleased]" + LF + LF


def _funde(ausgabe):
    """Die Fundzeilen (Datei:Zeile: ...), ohne Hinweise und Nachsatz."""
    return [z for z in ausgabe.splitlines()
            if z and not z.startswith((" ", "✗", "✓"))]


def _hinweise(ausgabe):
    return [z for z in ausgabe.splitlines()
            if "stand schon vor diesem Lauf da" in z]


def _commit(repo, nachricht):
    h._git(repo, "add", "-A")
    h._git(repo, "commit", "-qm", nachricht)


def test_ein_altes_cr_unter_einem_neuen_eintrag_haelt_nicht_an(tmp_path):
    """Der Feldfall, nachgestellt wie bei der Triage: ein CR in einem alten
    Eintrag, der Startstand, dann ein sauberer Eintrag darueber. Vorher:
    Exit 3 unter der um eins verschobenen Zeile - "im Ergebnis dieses Laufs".
    Der Modus ohne `--seit` meldet dasselbe Byte weiter: Er urteilt ueber den
    Stand, nicht ueber einen Lauf."""
    repo = h._repo(tmp_path, {"CHANGELOG.md": KOPF + ALT})
    start = h._git(repo, "rev-parse", "HEAD")
    (repo / "CHANGELOG.md").write_bytes(
        KOPF + b"- Fix HM-4: sauber" + LF + ALT)
    _commit(repo, "docs: HM-4")
    r = h._pruefe(repo, "pruefen", "--seit", start)
    assert r.returncode == 0, (
        f"Ein Byte vom Startstand haelt den Lauf an - jeder weitere Lauf "
        f"stoppte daran (Exit {r.returncode}, BL-365).\n{r.stdout}\n{r.stderr}")
    hinweise = _hinweise(r.stdout)
    assert len(hinweise) == 1 and "CHANGELOG.md:6:" in hinweise[0], (
        f"Das alte Byte steht nicht als Hinweis mit Datei und Zeile da."
        f"\n{r.stdout}")
    assert "0x0D" in hinweise[0], hinweise[0]
    voll = h._pruefe(repo, "pruefen", "--versioniert")
    assert voll.returncode == 3 and "CHANGELOG.md:6:" in voll.stdout, (
        f"`--versioniert` urteilt ueber den Stand und muss das Byte weiter "
        f"melden.\n{voll.stdout}")


def test_ein_neues_cr_im_neuen_eintrag_haelt_an_das_alte_bleibt_hinweis(
        tmp_path):
    """Ein neues Byte stoppt wie bisher, mit SEINER Zeile; das alte daneben
    ist kein Fund dieses Laufs. Vorher: beide als Fund."""
    repo = h._repo(tmp_path, {"CHANGELOG.md": KOPF + ALT})
    start = h._git(repo, "rev-parse", "HEAD")
    (repo / "CHANGELOG.md").write_bytes(
        KOPF + b"- Fix HM-4: `." + CR + b"est.cmd`" + LF + ALT)
    _commit(repo, "docs: HM-4")
    r = h._pruefe(repo, "pruefen", "--seit", start)
    assert r.returncode == 3, f"{r.stdout}\n{r.stderr}"
    funde = _funde(r.stdout)
    assert funde and all(f.startswith("CHANGELOG.md:5:") for f in funde), (
        f"Gemeldet werden muss genau die Zeile des neuen Eintrags (5), nicht "
        f"die des alten (6).\n{r.stdout}")
    hinweise = _hinweise(r.stdout)
    assert len(hinweise) == 1 and "CHANGELOG.md:6:" in hinweise[0], (
        f"Das alte Byte fehlt als Hinweis.\n{r.stdout}")


def test_dieselbe_zeile_ein_zweites_mal_ist_neu(tmp_path):
    """Gezaehlt wird als Multimenge, nicht als Menge: Kopiert ein Lauf eine
    Zeile mit Byte, ist das zweite Exemplar neu - sonst ginge jedes kopierte
    Byte durch."""
    repo = h._repo(tmp_path, {"liste.md": ALT})
    start = h._git(repo, "rev-parse", "HEAD")
    (repo / "liste.md").write_bytes(ALT + ALT)
    _commit(repo, "kopie")
    r = h._pruefe(repo, "pruefen", "--seit", start)
    assert r.returncode == 3, (
        f"Ein kopiertes Byte geht durch.\n{r.stdout}\n{r.stderr}")
    assert len(_funde(r.stdout)) == 1, (
        f"Genau ein Exemplar ist neu.\n{r.stdout}")
    assert len(_hinweise(r.stdout)) == 1, (
        f"Genau ein Exemplar stand schon da.\n{r.stdout}")


def test_ein_neues_einzelnes_cr_zaehlt_auch_wenn_git_die_datei_nicht_als_text_fuehrt(
        tmp_path):
    """Darum nicht ueber die Zeilen des Diffs: Ein einzelnes CR laesst git die
    Datei als `-text` fuehren (`git ls-files --eol`). Das neue Byte stoppt
    trotzdem; das alte in der anderen Datei ist ein Hinweis."""
    repo = h._repo(tmp_path, {"CHANGELOG.md": KOPF + ALT,
                              "notiz.md": b"sauber" + LF})
    start = h._git(repo, "rev-parse", "HEAD")
    (repo / "CHANGELOG.md").write_bytes(KOPF + b"- Fix HM-4" + LF + ALT)
    (repo / "notiz.md").write_bytes(b"sauber" + LF + b"neu" + CR + b"er" + LF)
    _commit(repo, "lauf")
    eol = h._git(repo, "ls-files", "--eol", "notiz.md")
    assert "i/-text" in eol, f"Die Vorbedingung haelt nicht: {eol}"
    r = h._pruefe(repo, "pruefen", "--seit", start)
    assert r.returncode == 3, f"{r.stdout}\n{r.stderr}"
    assert _funde(r.stdout) and all(
        f.startswith("notiz.md:2:") for f in _funde(r.stdout)), r.stdout
    assert len(_hinweise(r.stdout)) == 1, r.stdout


def test_eine_datei_ohne_startstand_ist_ganz_neu(tmp_path):
    """Fehlt die Datei an REV, ist alles an ihr neu - auch eine Zeile, die
    woanders schon stand."""
    repo = h._repo(tmp_path, {"CHANGELOG.md": KOPF + ALT})
    start = h._git(repo, "rev-parse", "HEAD")
    (repo / "CHANGELOG.md").write_bytes(KOPF + b"- Fix HM-4" + LF + ALT)
    (repo / "kopie.md").write_bytes(ALT)
    _commit(repo, "lauf")
    r = h._pruefe(repo, "pruefen", "--seit", start)
    assert r.returncode == 3, f"{r.stdout}\n{r.stderr}"
    assert [f[:10] for f in _funde(r.stdout)] == ["kopie.md:1"], r.stdout
    assert len(_hinweise(r.stdout)) == 1 and "CHANGELOG.md" in _hinweise(
        r.stdout)[0], r.stdout


def test_frank_stoppt_nicht_mehr_an_einem_alten_byte(tmp_path, schale):
    """Der Feldfall ueber die Rolle: Das CHANGELOG traegt am Startstand ein
    altes CR, Frank behebt seinen Fund sauber und schreibt seinen Eintrag
    darueber. Vorher: Exit 45 an dem alten Byte, bei jedem Lauf. Jetzt:
    "Dreisatz verifiziert", und der Hinweis nennt das alte Byte."""
    stub = h._stub(tmp_path, schale, h.FRANK_BASH, h.FRANK_PWSH,
                   "FRANK_FIX_COMPLETE")
    repo = h._projekt(tmp_path, schale, "frank", stub)
    fixes = KOPF + b"### Fixes" + LF + LF
    (repo / "CHANGELOG.md").write_bytes(fixes + ALT)
    _commit(repo, "altlast")
    arbeit = h._arbeit(tmp_path, mit_steuerzeichen=False)
    (arbeit / "CHANGELOG.md").write_bytes(
        fixes + b"- **Ton repariert** (HM-1)." + LF + ALT)
    r = h._fahre(repo, schale, "frank", tmp_path, stub, arbeit)
    ausgabe = r.stdout + r.stderr
    assert r.returncode == 0, (
        f"{schale.name}: Frank stoppt an einem Byte, das vor seinem Lauf "
        f"dastand (Exit {r.returncode}, BL-365).\n{ausgabe}")
    assert "Dreisatz verifiziert" in r.stdout, ausgabe
    assert "stand schon vor diesem Lauf da" in ausgabe \
        and "CHANGELOG.md:8:" in ausgabe, (
            f"Der Hinweis auf das alte Byte fehlt.\n{ausgabe}")
