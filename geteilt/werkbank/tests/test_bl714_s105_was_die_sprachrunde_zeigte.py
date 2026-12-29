"""Welle S105 (Kit-BL-714): Was ein kleines neues Projekt je Sprache mit dem echten Modell zeigte, vom Wunsch bis zur
abgenommenen Kaskade 1."""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import abnahmetest
import aushaertung
import bashteile
import consultant
import datenbank
import frank
import guete
import lmrest
import phpguete
import planer
import protokoll
import pytest
import stand
import sweep
import test_bl463_s37_der_berater_faehrt as s37
import test_bl576_bl577_s77a_nan_ueber_die_bruecke as s77
import verschreiber
import wege
import wissen
from attrappe_server import Attrappe
from modellwahl import MODELL_TURBO
from test_bl28_schreiben import _strom
from test_bl507_bl512_s50_was_die_handabnahme_von_k11_zeigte import MIT_TEXT, _gespraech
from test_bl507_bl512_s50_was_die_handabnahme_von_k11_zeigte import _strom as _ereignisse
from test_bl494_bl495_s46_die_frage_mit_ihrem_satz import AUFTRAG, IN_FORM, _stand
from test_bl494_bl495_s46_die_frage_mit_ihrem_satz import _auftrag as _auftrag3
from test_bl549_bl551_s63_was_kaskade_3_zeigte import KOPF
from test_bl568_bl569_s71_was_kaskade_6_zeigte import PLAN as SWEEP_PLAN
from test_bl568_bl569_s71_was_kaskade_6_zeigte import _modell as _sweep_modell
from test_bl568_bl569_s71_was_kaskade_6_zeigte import _punkt, repo  # noqa: F401
from test_bl582_s84a_php_und_mariadb import PHP

# --- (1) Python: der Pfad zu einem Modul, das es noch nicht gibt ------------------------------------------------------

TEST = "import logik\n\n\ndef test_summe():\n    assert logik.summe(1, 2) == 3\n"


@pytest.mark.parametrize("import_, neu", [
    ("import logik", ["src/logik.py"]), ("from logik import summe", ["src/daten.py", "src/logik.py"]),
    ("from kern import regeln", ["src/kern/regeln.py"]), ("import kern.regeln as r", ["src/kern/regeln.py"])])
def test_ein_modul_das_die_stufe_erst_anlegt(git_repo, import_, neu):
    """In drei von vier Stufen ging der Test eine ganze Runde zurück, weil src/ beim Planen noch leer war."""
    text = f"{import_}\n\n\ndef test_x():\n    pass\n"
    assert abnahmetest.mit_suchpfad(text, git_repo, "tests/test_k1_stufe1.py") == text, "ohne neu wie bisher"
    assert abnahmetest.mit_suchpfad(text, git_repo, "tests/test_k1_stufe1.py", neu) == KOPF.format(1) + text


@pytest.mark.parametrize("neu", [[], ["lib/logik.py"], ["tests/logik.py"], ["src/andere.py"], ["src/js/logik.js"]])
def test_was_nicht_aus_dem_produktivcode_kommt_bleibt(git_repo, neu):
    assert abnahmetest.mit_suchpfad(TEST, git_repo, "tests/test_k1_stufe1.py", neu) == TEST


def test_der_testschreiber_gibt_die_neuen_dateien_weiter(git_repo):
    anfrage = "Schreib den Abnahmetest.\n\n=== TESTDATEI ===\ntests/test_k1_stufe1.py\n"
    with Attrappe("drehbuch", drehbuch=[_strom(TEST)]) as a:
        erg = abnahmetest.test_schreiben(a.url, MODELL_TURBO, anfrage, wurzel=git_repo, neu=["src/logik.py"])
    assert erg["fehler"] == [] and erg["text"] == KOPF.format(1) + TEST, erg


# --- (2) der Auftrag ohne Umlaute -------------------------------------------------------------------------------------

OHNE = "- „Eingetragen“ meldet das Programm fuer jede Sache, „Zurueckgegeben“ beim Abhaken, „Geloescht“ beim Loeschen.\n"


def test_welche_woerter_es_sind():
    assert verschreiber.ohne_umlaute(OHNE) == [("fuer", "für"), ("Zurueckgegeben", "Zurückgegeben"),
                                               ("Geloescht", "Gelöscht"), ("Loeschen", "Löschen")]


@pytest.mark.parametrize("so, richtig", [
    ("„Keine Rezepte gefunden für ‘{suchbegriff}‘“", "„Keine Rezepte gefunden für '{suchbegriff}'“"),
    ("„Rezept ‚{titel}‘ löschen?“", "„Rezept '{titel}' löschen?“"), ("‘a’ und ‚b’", "'a' und 'b'"),
    ("„Hans’ Liste ist Peters’ Liste“", None), ("„Wie geht’s?“ und „a“, „b“", None)])
def test_einfache_anfuehrungszeichen_stehen_gerade(tmp_path, so, richtig):
    """Das Modell hält sie nicht auseinander: Vorlage, Test und Urteil lasen im Auftrag gerade Zeichen."""
    assert verschreiber.im_projekt(tmp_path, so) == (richtig or so)
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.php").write_text("<?php\necho 'Weg mit ‚x‘';\n", encoding="utf-8")
    assert verschreiber.im_projekt(tmp_path, so) == so, "das Projekt schreibt sie selbst so"


@pytest.mark.parametrize("text", [
    "Neue Quellen, aktuelle Steuer, Michael, Mueller, Goethe, genauer, zuerst, manuell, Poesie, Queue, Museum, Bauer",
    "Die Befehle `loeschen`, `zurueck` und `aendern` nehmen eine Nummer.",
    "```\npython3 src/main.py loeschen 1\npython3 src/main.py zurueck 1\npython3 src/main.py aendern 1\n```\n",
    "src/loeschen.py, daten/eintraege.json, zurueck(nr), aendern_alle und eintraege[0] sind Namen",
    "Das Feld fuer Mueller gehoert dazu", "Löschen, zurück, für, ändern",
    "blueberry congruence shoehorn congruent"], ids=range(7))
def test_was_kein_verschreiber_ist(text):
    assert verschreiber.ohne_umlaute(text) == []


def _auftrag(wurzel, dazu):
    ort = wurzel / "plans/team-kaskade-1-leihen/auftrag.md"
    ort.parent.mkdir(parents=True)
    ort.write_text("**Plan:** Kaskade 1 — Leihen\n**Typ:** Bau\n**Auftrag:** eine Liste\n**Vorbild:** keins\n\n---\n"
                   "## Lage\nNeu.\n\n## Entscheide\n- A\n\n## Schnittstelle\n" + dazu, encoding="utf-8")
    return "plans/team-kaskade-1-leihen/auftrag.md"


def test_der_auftrag_geht_vor_dem_plan_zurueck(git_repo):
    """In einem neuen Projekt meldete das Programm am Ende „zurueckgegeben“."""
    pfad = _auftrag(git_repo, OHNE)
    with pytest.raises(planer.PlanFalsch, match="fuer → für, Zurueckgegeben → Zurückgegeben, .*Kit-BL-714"):
        planer.auftrag_lesen(git_repo, pfad)
    text = (git_repo / pfad).read_text(encoding="utf-8").replace("fuer", "für").replace("Loeschen", "Löschen")
    (git_repo / pfad).write_text(text, encoding="utf-8")
    with pytest.raises(planer.PlanFalsch, match="Umlaute fehlen: Zurueckgegeben → Zurückgegeben"):
        planer.auftrag_lesen(git_repo, pfad)  # das läse der Mensch im Programm (Kit-BL-723)
    (git_repo / pfad).write_text(text.replace("„Zurueckgegeben“", "Zurueckgegeben").replace("„Geloescht“", "Geloescht"),
                                 encoding="utf-8")
    assert planer.auftrag_lesen(git_repo, pfad)["n"] == 1, "zwei Wörter können Namen sein"


def test_stand_nennt_den_schritt(git_repo, capsys, monkeypatch):
    _auftrag3(git_repo, IN_FORM + OHNE)
    aus = _stand(git_repo, capsys, monkeypatch)
    schritt = aus.split("Nächster Schritt laut Briefing: ", 1)[1].split("\n", 1)[0]
    assert schritt.startswith("Schritt 2: den Auftrag mit Umlauten schreiben (") and "Geloescht → Gelöscht" in schritt
    assert "**Plan:**" not in schritt and schritt.endswith(f"architekt plan {AUFTRAG}."), schritt
    assert "Befehl für den Menschen" not in aus, "fahren hat nichts zu fahren"


# --- (3) sein A gilt für die ganze Kaskade ----------------------------------------------------------------------------

nur_linux = pytest.mark.skipif(sys.platform == "win32", reason="fahren gibt es nur unter Linux (Kit-BL-387)")


@pytest.mark.parametrize("text, ja", [("Weiter.", True), ("ok, weiter", True), ("Mach weiter!", True), ("", False),
                                      ("Weiter mit K8.", False), ("Wie geht es weiter?", False), ("nicht weiter", False)])
def test_was_weiter_heisst(text, ja):
    assert consultant.sagt_weiter(text) is ja and consultant.freigabe(text) is None


def _nach(verlauf, frage, text):
    return [*verlauf, {"role": "assistant", "content": frage}, {"role": "user", "content": s37._cline(text)}]


@nur_linux
def test_weiter_zaehlt_wie_sein_a_in_derselben_kaskade(git_repo, monkeypatch):
    fahrer = s37._fahrer(git_repo, monkeypatch, aushaertung.befehl(s37.PLAN))
    fahrer.eingabe_merken(s37._mensch("Weiter."))
    assert fahrer.annehmen() == (False, consultant.OHNE_FREIGABE), "ohne ein A davor fährt nichts"
    assert not fahrer.gilt(b'{"kaskade": 7}')
    fahrer.eingabe_merken(s37._mensch("A"))
    assert fahrer.gilt(b'{"kaskade": 7}'), "stand liest es schon vor dem ersten Lauf"
    assert fahrer.annehmen()[0]
    fahrer.laeuft, fahrer.auftrag = False, None
    assert fahrer.gilt(b'{"kaskade": 7}') and not fahrer.gilt(b'{"kaskade": 8}') and not fahrer.gilt(b"{")
    fahrer.eingabe_merken(_nach(s37._mensch("A"), "Die Kosten sind gebucht.", "Weiter."))
    assert fahrer.gilt(b'{"kaskade": 7}')
    ok, text = fahrer.annehmen()
    assert ok and "Freigabe A, bis Kaskade 7 durch ist" in text, text
    fahrer.laeuft, fahrer.auftrag = False, None
    monkeypatch.setattr(fahrer, "lage", lambda: s37._lage(aushaertung.befehl_plan("plans/team-kaskade-8-x.md"), 8))
    assert not fahrer.gilt(b'{"kaskade": 8}') and not fahrer.annehmen()[0], "die nächste Kaskade fragt wieder"


@nur_linux
@pytest.mark.parametrize("antwort", ["B", "C", "Was meinst du?"])
def test_ohne_a_gilt_nichts(git_repo, monkeypatch, antwort):
    fahrer = s37._fahrer(git_repo, monkeypatch, aushaertung.befehl(s37.PLAN))
    fahrer.eingabe_merken(s37._mensch("A"))
    assert fahrer.annehmen()[0]
    fahrer.laeuft, fahrer.auftrag = False, None
    fahrer.eingabe_merken(_nach(s37._mensch("A"), "Wie soll die Liste heißen? A Einkauf, B Vorrat, C anders", antwort))
    assert not fahrer.gilt(b'{"kaskade": 7}')


@nur_linux
def test_nach_strg_c_gilt_es_nicht(git_repo, monkeypatch):
    fahrer = s37._fahrer(git_repo, monkeypatch, aushaertung.befehl(s37.PLAN))
    fahrer.eingabe_merken(s37._mensch("A"))
    assert fahrer.annehmen()[0]
    fahrer.laeuft, fahrer.auftrag = False, None
    fahrer.zu_ende.add(fahrer.eingabe)
    assert not fahrer.gilt(b'{"kaskade": 7}')


@pytest.mark.parametrize("gilt", [True, False])
def test_stand_sagt_fahr_weiter_statt_der_frage(git_repo, capsys, monkeypatch, gilt):
    """Der Berater ließ den Menschen den Befehl für die Kosten abtippen, obwohl sein A noch galt."""
    gefragt = []
    monkeypatch.setattr(consultant, "freigabe_gilt", lambda wurzel, n: gefragt.append(n) or gilt)
    monkeypatch.delenv(stand.OHNE_BEWEIS, raising=False)
    _auftrag3(git_repo, IN_FORM)
    aus = _stand(git_repo, capsys, monkeypatch)
    assert gefragt == [3] and "Kaskade 3 — Suche im Netz: Der Auftrag steht." in aus, aus
    assert (stand.SEIN_A_GILT.format(n=3) in aus) is gilt and (stand.FRAGE_BLOCK in aus) is not gilt
    assert ("Befehl für den Menschen, wörtlich: " in aus) is not gilt
    assert ("du mit werkbank.py fahren: architekt plan" in aus) is gilt and ("der Mensch: architekt" in aus) is not gilt


def test_der_vermittler_fragt_sich_nicht_selbst(git_repo, capsys, monkeypatch):
    monkeypatch.setattr(consultant, "freigabe_gilt", lambda *_: pytest.fail("stand läuft für den Vermittler"))
    monkeypatch.setenv(stand.OHNE_BEWEIS, "1")
    _auftrag3(git_repo, IN_FORM)
    assert "Befehl für den Menschen, wörtlich: " in _stand(git_repo, capsys, monkeypatch), "daraus liest er die Zeile"


def test_ohne_berater_gilt_nichts(tmp_path, monkeypatch):
    monkeypatch.setattr(consultant, "fahren_datei", lambda: tmp_path / "keine.fahren")
    assert consultant.freigabe_gilt(tmp_path, 1) is False


# --- (4) Bash: das Präfix der Variablen -------------------------------------------------------------------------------

def _projekt(tmp_path):
    projekt = tmp_path / "meine-dienste"
    (projekt / "team" / "werkbank").mkdir(parents=True)
    return projekt


def test_die_karte_nennt_dem_berater_das_praefix_des_projekts(tmp_path, capsys, monkeypatch):
    """Er suchte es fünf Aufrufe lang im Code des Kits und nahm das der Beispiele; plan und die Tests nehmen dieses."""
    projekt = _projekt(tmp_path)
    monkeypatch.setattr(datenbank, "darf_sudo", lambda: True)
    assert wissen.main(["bash", "tests"], projekt) == 0
    aus = capsys.readouterr().out
    assert aus.startswith("Die Umgebungsvariablen dieses Projekts beginnen mit MEINE_DIENSTE_.\n\n# Tests mit pytest\n")
    assert wissen.BEISPIEL_PRAEFIX not in aus and 'MEINE_DIENSTE_' in aus.split("## Beispiel", 1)[1]
    assert wissen.main(["bash", "eingaben"], projekt) == 0
    assert capsys.readouterr().out.startswith("# "), "ohne Variable auf der Karte kein Satz davor"
    assert wissen.main(["bash", "tests"], tmp_path) == 0
    assert wissen.BEISPIEL_PRAEFIX in capsys.readouterr().out, "ohne ein Projekt die Karte, wie sie ist"


# --- (5) Bash: eine Zeile für root, wo der Mensch kein sudo hat -------------------------------------------------------

@pytest.mark.skipif(os.name == "nt", reason="sudo und su gibt es unter Windows nicht; der Satz fehlt dort mit Absicht")
@pytest.mark.parametrize("werte", [["bash"], ["bash", "geruest"], ["bash", "eingaben"]])
def test_ohne_sudo_steht_es_vorn(tmp_path, capsys, monkeypatch, werte):
    """Der Berater schrieb `sudo systemctl restart …` in den Auftrag, auf einem Rechner ohne sudo; die Karte kopieren
    las er nicht. Der Satz steht dort, wo er immer nachsieht."""
    projekt = _projekt(tmp_path)

    def aus(darf, wo, werte=werte):
        monkeypatch.setattr(datenbank, "darf_sudo", lambda: darf)
        assert wissen.main(werte, wo) == 0
        return capsys.readouterr().out
    ohne = aus(False, projekt)
    assert ohne == wissen.KEIN_SUDO + aus(True, projekt)
    assert "`su - -c '…'`" in ohne.splitlines()[0] and "die Karte kopieren" in ohne.splitlines()[0]
    assert "kein sudo" not in aus(False, tmp_path), "ohne ein Projekt die Karte, wie sie ist"
    assert "kein sudo" not in aus(False, projekt, ["python"])


# --- (6) Bash: ein Programm redet dazwischen --------------------------------------------------------------------------

@pytest.mark.parametrize("code, stelle", [
    ('laeuft() {\n    "$PGREP" -x "$1" || return 1\n}', 'Zeile 2: "$PGREP" -x "$1"'),
    ("if pgrep -x sshd; then", "Zeile 1: pgrep -x sshd"),
    ("if ! systemctl is-active ssh; then", "Zeile 1: systemctl is-active ssh"),
    ('if "$SYSTEMCTL" is-active "$1" 2>/dev/null; then', 'Zeile 1: "$SYSTEMCTL" is-active "$1" 2>/dev/null'),
    ('while ! ping -c 1 "$HOST"; do', 'Zeile 1: ping -c 1 "$HOST"'),
    ('if command -v "$APT"; then', 'Zeile 1: command -v "$APT"'),
    ('dpkg -s "$paket" && echo da', 'Zeile 1: dpkg -s "$paket"'),
    ('elif LC_ALL=C dpkg -s "$1" 2>&1; then', 'Zeile 1: dpkg -s "$1" 2>&1'),
    ('laeuft() { pidof "$1" || return 1; }', 'Zeile 1: pidof "$1"'),
    ('if "${PGREP}" -x "a;b|c"; then', 'Zeile 1: "${PGREP}" -x "a;b|c"')])
def test_nur_der_exit_ist_gefragt(code, stelle):
    """So stand es im Plan: Die Nummern der Prozesse kämen zwischen „ssh läuft“ und „cron läuft“."""
    assert bashteile.redet_dazwischen(code) == [stelle]


@pytest.mark.parametrize("code", [
    '"$PGREP" -x "$1" >/dev/null || return 1', "if pgrep -x sshd >/dev/null 2>&1; then",
    "if pgrep -x sshd &>/dev/null; then", "if systemctl is-active --quiet ssh; then",
    "if systemctl -q is-active ssh; then", 'pids="$(pgrep -x sshd || true)"', 'zahl="$(\npgrep -c x || true\n)"',
    "pgrep -x sshd", "if pgrep -x sshd | grep -q 1; then", "systemctl list-units || return 1",
    'if ! command -v "$PGREP" >/dev/null; then', "# if pgrep -x sshd; then", "cat <<EOF\nif pgrep -x sshd; then\nEOF",
    'echo "if pgrep -x sshd; then"', 'gruppen="$(id -nG)" || return 1', 'type="$1"', 'if id_pruefen "$1"; then'])
def test_die_ausgabe_ist_gewollt_oder_weg(code):
    assert bashteile.redet_dazwischen(code) == []


def test_das_kit_selbst_und_seine_karten_reden_nicht_dazwischen():
    for karte in sorted((wissen.ORDNER / "bash").glob("*.md")):
        for code in re.findall(r"```bash\n(.*?)```", karte.read_text(encoding="utf-8"), re.S):
            assert bashteile.redet_dazwischen(code) == [], karte.name


@pytest.mark.parametrize("rolle", ["harry", "marv"])
def test_harry_und_marv_denken_an_die_echten_programme(rolle):
    bash = sweep.anfrage(rolle, "pruefen", [], [], "", {"src/dienste.sh": "echo a\n"})
    assert sweep.ECHTE_PROGRAMME in bash
    assert sweep.ECHTE_PROGRAMME not in sweep.anfrage(rolle, "pruefen", [], [], "", {"src/dienste.py": "a = 1\n"})


# --- (7) Bash: eine Variable, die erst die nächste Stufe braucht ------------------------------------------------------

STUFE_1 = '''#!/usr/bin/env bash
set -euo pipefail

PGREP="${WERKZEUG_PGREP:-pgrep}"
DIENSTE=("ssh" "cron")

hilfe() {
    local unnuetz="x"
    echo "Aufruf: dienste.sh"
}

hilfe
'''


def _shellcheck(tmp_path, monkeypatch):
    """Eine Attrappe, die meldet, was das echte an STUFE_1 meldet."""
    datei = tmp_path / "attrappe" / "shellcheck"
    datei.parent.mkdir()
    zeilen = "".join(f"src/dienste.sh:{n}:1: warning: {name} appears unused. Verify use (or export if used externally)."
                     " [SC2034]\n" for n, name in ((4, "PGREP"), (5, "DIENSTE"), (8, "unnuetz")))
    datei.write_text(f"#!/usr/bin/env bash\ncat <<'EOF'\n{zeilen}EOF\nexit 1\n", encoding="utf-8")
    datei.chmod(0o755)
    monkeypatch.setenv("WERKBANK_SHELLCHECK", str(datei))


@pytest.mark.skipif(os.name == "nt", reason="Die Attrappe ist ein Skript mit Shebang.")
def test_eine_variable_oben_darf_warten(tmp_path, monkeypatch):
    """Der Plan verlangte sie in Stufe 1 für Stufe 3 und 4, und der Bau wies denselben Code Versuch um Versuch ab."""
    _shellcheck(tmp_path, monkeypatch)
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "dienste.sh").write_text(STUFE_1, encoding="utf-8")
    for vorher in (None, b"#!/usr/bin/env bash\n"):
        befunde, hinweis = guete.neue(wege.SPRACHEN["bash"], tmp_path, "src/dienste.sh", vorher)
        assert (hinweis, [b.meldung.split()[0] for b in befunde]) == ("", ["unnuetz"]), "in einer Funktion zählt sie"


@pytest.mark.skipif(shutil.which("shellcheck") is None, reason="shellcheck fehlt auf dieser Maschine")
def test_auch_mit_dem_echten_shellcheck(tmp_path, monkeypatch):
    monkeypatch.setenv("WERKBANK_SHELLCHECK", shutil.which("shellcheck"))
    (tmp_path / "dienste.sh").write_text(STUFE_1, encoding="utf-8")
    befunde, hinweis = guete.neue(wege.SPRACHEN["bash"], tmp_path, "dienste.sh")
    assert (hinweis, [(b.code, b.meldung.split()[0]) for b in befunde]) == ("", [("SC2034", "unnuetz")])


# --- (8) Bash: der Test einer Funktion mit Argumenten -----------------------------------------------------------------

@pytest.mark.skipif(shutil.which("bash") is None, reason="bash fehlt auf dieser Maschine")
def test_die_karte_ruft_eine_funktion_mit_argumenten(tmp_path, monkeypatch):
    """Das Beispiel kannte keine; der Test baute sich "${i + 1}" und endete mit bad substitution, zwei Runden lang."""
    if os.name == "nt":  # ruft ein Programm aus Windows die Git Bash, löst sie ein * im Argument vor dem Start auf
        (tmp_path / "leer").mkdir()
        monkeypatch.chdir(tmp_path / "leer")
    karte = (wissen.ORDNER / "bash" / "tests.md").read_text(encoding="utf-8")
    code = re.search(r"def _funktion\(.*?\n\n", karte, re.S).group()
    raum = {"os": os, "subprocess": subprocess, "SKRIPT": tmp_path / "a b.sh"}
    exec(code, raum)
    raum["SKRIPT"].write_text('set -euo pipefail\nzeig() {\n    printf "%s|" "$X" "$#" "$@"\n}\n', encoding="utf-8")
    assert raum["_funktion"]("zeig", "ein Wort", "*", X="u").stdout == "u|2|ein Wort|*|"
    assert raum["_funktion"]("zeig", X="u").stdout == "u|0|"
    satz = "'source \"$1\" && shift && <funktion> \"$@\"'"
    assert satz in abnahmetest.AUFTRAG_TEST_BASH, "dieselbe Form im Auftrag an den Testschreiber"


# --- (9) Bash: ein Fund, dessen Fix in den Startblock gehört ----------------------------------------------------------

FUND = """### HM-1 — Leeres Argument umgeht aufruf_falsch
- **Angreifer**: Marv (lokal)
- **Schweregrad**: mittel
- **Status**: an Frank übergeben
- **Reproschritte**: 1. `./dienste.sh ""`
- **Erwartung**: Zusicherung "Aufruf falsch: Meldung und Hilfe, Ende mit Exit 2": `aufruf_falsch` läuft.
- **Realität**: `${1:-}` wird zum leeren Text, das `case` trifft `""` und ruft `pruefen`.
- **Ort des Fixes**: `src/dienste.sh` (`aufruf_falsch`, `pruefen`)
- **Reproducer-Test**: `tests/test_hm1_dienste.py`
"""


@pytest.mark.parametrize("skript, namen", [
    ('pruefen() {\n    :\n}\n\naufruf_falsch() {\n    exit 2\n}\n\nif [[ "${BASH_SOURCE[0]}" == "$0" ]]; then\n'
     '    case "${1:-}" in "") pruefen ;; *) aufruf_falsch ;; esac\nfi\n', ["aufruf_falsch", "pruefen", "start"]),
    ("pruefen() {\n    :\n}\n\naufruf_falsch() {\n    exit 2\n}\n", ["aufruf_falsch", "pruefen"])])
def test_frank_darf_auch_an_den_startblock(tmp_path, skript, namen):
    """Der Fund nannte drei Funktionen, der Fehler stand im case des Startblocks: Jeder Versuch ging zurück."""
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "dienste.sh").write_text("#!/usr/bin/env bash\nset -euo pipefail\n\n" + skript, encoding="utf-8")
    plan = frank.plan_text(frank.fund(FUND, "HM-1"), ["src/dienste.sh"], [], tmp_path)
    assert re.findall(r"^funktion: (.*)$", plan, re.M) == namen


# --- (10) Bash: der Berater rutscht ins Englische ----------------------------------------------------------------------

@pytest.mark.parametrize("text", [
    "I made a mistake: I was passing a shortened path to the editor. I'll look for the correct path and delete the "
    "erroneously created directory:",
    "The previous editor call was pointing to a wrong (abbreviated) path, and the project itself is intact — no files "
    "were created. Now I'll write the order to the correct location:",
    "The document reads as a whole. In one spot, it's a placeholder and not a placeholder — the service names should "
    "be written with a placeholder and with an example. Fix:"])
def test_diese_saetze_schrieb_er(text):
    assert consultant.ist_englisch(text)


@pytest.mark.parametrize("text", [
    "", None, "Der Auftrag steht. Jetzt lese ich ihn noch einmal ganz.", "Fix:", "Now the plan.",
    "Der Test meldet „the file is not there and it should be“; das ist der Fehler, und Frank behebt ihn.",
    "Ich fahre den Lauf.\n\n```text\nthe build is done and this is the end of it, you can now go to the file\n```",
    "`for x in the list and with this or that is to be not from it` prüfe ich jetzt."])
def test_das_ist_kein_englisch(text):
    assert not consultant.ist_englisch(text)


def test_die_naechste_anfrage_sagt_deutsch(monkeypatch):
    monkeypatch.setenv("WERKBANK_BERATER_DENKSTUFE", "aus")
    englisch = _ereignisse({"choices": [{"delta": {"content": "I made a mistake and the path is wrong. "}}]},
                           {"choices": [{"delta": {"content": "Now I'll fix it."}, "finish_reason": "stop"}]})
    gesehen = _gespraech([englisch, MIT_TEXT, MIT_TEXT], ["eins", "zwei", "drei"])
    letzte = [g["messages"][-1]["content"] for g in gesehen]
    assert letzte == ["eins", "zwei\n\n" + consultant.ENGLISCH, "drei"], "einmal, und nach Deutsch nicht mehr"


# --- (11) das Protokoll nennt das Modell, das antwortete --------------------------------------------------------------

def test_der_abnahmetest_nennt_das_modell_das_antwortete(git_repo, monkeypatch):
    """Geladen war der schnelle Eintrag; bei jedem Abnahmetest nannte das Protokoll den aus der werkbank.toml."""
    antworten = [lmrest.Ergebnis(TEST, 100, 20, 5, 0.1, 0.2, "stop", modell="lokal/geladen"),
                 lmrest.Ergebnis("Kein Einwand.", 50, 10, 5, 0.1, 0.2, "stop", modell="lokal/geladen")]
    monkeypatch.setattr(abnahmetest.openrouter, "auftrag", lambda *a, **k: antworten.pop(0))
    erg = abnahmetest.test_schreiben("", MODELL_TURBO, "Schreib den Abnahmetest.\n")
    assert erg["modell"] == "lokal/geladen" and erg["fehler"] == []
    abnahmetest._protokoll_zeile(git_repo / "notizen", "plans/k1.md", 1, "lokal/gewuenscht", 0, [], 1.0, None, erg)
    abnahmetest._protokoll_zeile(git_repo / "notizen", "plans/k1.md", 1, "lokal/gewuenscht", 4, ["weg"], 1.0, None, None)
    assert [z["modell"] for z in protokoll.lies(git_repo / "notizen")] == ["lokal/geladen", "lokal/gewuenscht"]


# --- (12) JavaScript: ein leeres Element -------------------------------------------------------------------------------

LEEREN = ("export function leere(wurzel) {\n  wurzel.innerHTML = \"\";\n}\n\n"
          "export function fuelle(wurzel, dok) {\n  const li = dok.createElement(\"li\");\n"
          "  li.textContent = \"50 zu klein\";\n  wurzel.append(li);\n}\n")


@s77.NODE
def test_ein_leeres_element_liest_sich_leer(tmp_path):
    """Der Abnahmetest zu „der Listenbereich ist leer“ brach mit KeyError 'kinder' ab und ging eine Runde zurück."""
    b = s77._bruecke(s77._js_projekt(tmp_path, LEEREN))
    liste = b.element("ul", id="liste", kinder=[b.element("li", kinder=["alt"])])
    leer = b.im_dom("src/gitter.js", "leere", liste).dom["kinder"][0]
    assert leer == {"tag": "ul", "id": "liste"}, "im Vergleich fehlt weiter, was leer ist"
    assert (leer["kinder"], leer["text"], leer["klasse"], leer["daten"], leer["attribute"]) == ([], "", "", {}, {})
    assert "kinder" not in leer and leer.get("kinder") is None, "Lesen legt nichts an"
    voll = b.im_dom("src/gitter.js", "fuelle", b.element("ul", id="liste"), b.DOKUMENT).dom["kinder"][0]
    assert voll["kinder"][0]["text"] == "50 zu klein" and voll["kinder"][0]["kinder"] == []
    with pytest.raises(KeyError, match="hat Kinder, der Text steht bei ihnen"):
        voll["text"]
    with pytest.raises(KeyError, match="farbe"):
        voll["farbe"]


def test_der_testschreiber_weiss_es():
    """Seit Kit-BL-722 liest er die Seite mit Selektoren; an ein leeres Element kommt er so nicht mehr über Stellen."""
    assert "lauf.finde(\"#neu\") das Element" in abnahmetest.AUFTRAG_TEST_JS
    karte = " ".join((s77.WERKBANK / "wissen" / "js" / "tests.md").read_text(encoding="utf-8").split())
    assert "`lauf.text(\"#stand\")` ist, was der Mensch dort liest" in karte


def test_der_test_der_seite_weiss_dass_ihr_modul_spaeter_kommt():
    schnitt = [{"nr": 1, "titel": "Seite", "datei": "src/index.html", "neu": True},
               {"nr": 2, "titel": "Stil", "datei": "src/stil/style.css", "neu": True},
               {"nr": 3, "titel": "Start", "datei": "src/main.js", "neu": True}]
    texte = ['```html\n<body><script type="module" src="main.js"></script></body>\n```', "```css\n```", "```javascript\n```"]
    zusatz = planer._zusatz(schnitt, texte, schnitt[0])
    assert "=== DIE SEITE ===" in zusatz and "src/main.js (Stufe 3)" in zusatz and "style.css" not in zusatz
    assert 'im_seite("src/index.html", module=False)' in zusatz
    assert planer._zusatz(schnitt, texte, schnitt[2]) == ""
    assert "Noch nicht da" in zusatz  # gibt es das Modul schon, sagt es test_bl727


def test_der_plan_nennt_das_modell_das_ihn_schrieb(tmp_path, monkeypatch):
    """In der Probe war der Turbo geladen, der Plan nannte trotzdem den Eintrag aus der Einstellung."""
    monkeypatch.setattr(planer, "_GESCHRIEBEN_VON", {})
    a = {"kopf": {"Plan": "Kaskade 1 — Probe", "Typ": "Bau", "Auftrag": "Eine Probe.", "Vorbild": "keins"},
         "rumpf": "", "pfad": "auftrag.md"}
    schnitt = [{"nr": 1, "titel": "Rechnen", "datei": "src/rechner.py", "neu": True}]
    texte = ["```python\nWERT = 1\n```"]
    assert f"plan mit {planer.MODELL} aus auftrag.md" in planer.plan_text(a, schnitt, texte, ["src/rechner.py"])
    planer._zeile(tmp_path / "notizen", "auftrag.md", 1, lmrest.Ergebnis("x", 1, 1, 0, 0.1, 0.1, "stop", modell="lokal/geladen"), 1.0, [])
    assert "plan mit lokal/geladen aus auftrag.md" in planer.plan_text(a, schnitt, texte, ["src/rechner.py"])


def test_eine_stufe_laedt_nur_was_es_schon_gibt(tmp_path):
    schnitt = [{"nr": 1, "titel": "Datenbank", "datei": "src/daten/datenbank.php", "neu": True},
               {"nr": 2, "titel": "Rezepte", "datei": "src/daten/rezept.php", "neu": True},
               {"nr": 3, "titel": "Übersicht", "datei": "src/index.php", "neu": True}]
    def php(*pfade):
        return "```php\n<?php\n" + "".join(f"require_once __DIR__ . '/{p}';\n" for p in pfade) + "```"

    with pytest.raises(planer.NichtInForm, match=r"src/daten/rezept.php \(Stufe 2 legt es erst danach an\)"):
        planer.nur_was_da_ist(tmp_path, schnitt, schnitt[0], php("rezept.php"))
    planer.nur_was_da_ist(tmp_path, schnitt, schnitt[1], php("datenbank.php"))
    with pytest.raises(planer.NichtInForm, match=r"src/logik/zahl.php \(keine Stufe legt es an\)"):
        planer.nur_was_da_ist(tmp_path, schnitt, schnitt[2], php("daten/rezept.php", "logik/zahl.php"))
    (tmp_path / "src" / "logik").mkdir(parents=True)
    (tmp_path / "src" / "logik" / "zahl.php").write_text("<?php\n", encoding="utf-8")
    planer.nur_was_da_ist(tmp_path, schnitt, schnitt[2], php("daten/rezept.php", "logik/zahl.php"))
    with pytest.raises(planer.NichtInForm):
        planer.nur_was_da_ist(tmp_path, schnitt, schnitt[0], php("rezept.php"))
    planer.nur_was_da_ist(tmp_path, schnitt, schnitt[0], php("rezept.php"))  # nach zwei Nein gilt der Text

    js = [{"nr": 1, "titel": "Spiel", "datei": "src/oberflaeche/spiel.js", "neu": True},
          {"nr": 2, "titel": "Regeln", "datei": "src/logik/regeln.js", "neu": True}]
    with pytest.raises(planer.NichtInForm, match=r"src/logik/regeln.js \(Stufe 2"):
        planer.nur_was_da_ist(tmp_path, js, js[0], '```javascript\nimport { a } from "../logik/regeln.js";\n```')
    planer.nur_was_da_ist(tmp_path, [{"nr": 1, "titel": "A", "datei": "src/a.py", "neu": True}],
                          {"nr": 1, "titel": "A", "datei": "src/a.py", "neu": True}, "```python\nimport b\n```")


PHP_KOPF = "<?php\ndeclare(strict_types=1);\n"


@PHP
@pytest.mark.parametrize("zuweisung, gut", [
    ("$id = isset($_GET['id']) ? (int) $_GET['id'] : 0;", True), ("$id = (int) ($_GET['id'] ?? 0);", True),
    ("$id = (int) $rezept['id'];", True), ("$id = 7;", True), ("$id = count($liste);", True),
    ("$id = $_GET['id'];", False), ("$id = (int) $a . '<b>';", False), ("$id = 0; $id = $_GET['id'];", False),
    ("$id = 0; $id .= $_GET['id'];", False), ("$id = 0; foreach ($_GET as $id) {}", False), ("[$id, $b] = $_GET['x'];", False),
    ("$id = 0; [$id, $b] = f();", False), ("", False)])
def test_eine_ganze_zahl_braucht_kein_htmlspecialchars(zuweisung, gut):
    text = f"{PHP_KOPF}{zuweisung}\n?>\n<a href=\"/x.php?id=<?= $id ?>\">Öffnen</a>\n"
    regeln = [b[2] for b in phpguete.befunde(text)]
    assert ("PHP08" not in regeln) is gut, regeln


@PHP
def test_der_plan_misst_seinen_code_wie_der_bau(tmp_path):
    """bau übernimmt den Code des Plans wörtlich; was er abweist, kostet dort einen Versuch mit Tests."""
    (tmp_path / "src").mkdir()
    schnitt = [{"nr": 1, "titel": "Übersicht", "datei": "src/index.php", "neu": True}]
    a = {"sprache": wege.sprache("php")}
    schlecht = f"```php\n{PHP_KOPF}$name = $_GET['name'];\n?>\n<p><?= $name ?></p>\n```"
    for _ in range(2):
        with pytest.raises(planer.NichtInForm, match="PHP08 Ausgabe ohne htmlspecialchars.*So nimmt der Bau den Code nicht an"):
            planer.mit_guete(tmp_path, a, schnitt, [], schnitt[0], schlecht)
    planer.mit_guete(tmp_path, a, schnitt, [], schnitt[0], schlecht)  # nach zwei Nein gilt der Text
    schnitt[0].pop("guete_nein")
    planer.mit_guete(tmp_path, a, schnitt, [], schnitt[0], schlecht.replace("<?= $name ?>", "<?= htmlspecialchars($name) ?>"))
    assert not (tmp_path / "src" / "index.php").exists(), "geprüft wird in einer Kopie"


def test_der_schnitt_in_php_beginnt_mit_schema_und_verbindung():
    assert planer.SCHNITT_PHP.index("schema_anlegen(PDO $db): void") < planer.SCHNITT_PHP.index("verbindung(): PDO")


def test_der_gegenleser_kennt_die_bruecke():
    php = "from phpbruecke import datenbank, rufe\n\n\ndef test_a():\n    with datenbank() as db:\n        assert rufe('src/a.php', 'a', db=db)\n"
    anfrage = abnahmetest.anfrage_gegenleser("datenbank(): PDO", php)
    assert "db=, get= und post= gehören der Brücke; DB ist die Verbindung; das ist kein Einwand." in anfrage
    assert "Was der Test aus anderen Dateien des Projekts nimmt (Tabellen, Funktionen, ids), siehst du nicht" in anfrage
    assert anfrage.index("Brücke") < anfrage.index("=== AUFGABE ===")
    js = abnahmetest.anfrage_gegenleser("starte(wurzel)", "from jsbruecke import im_dom\n")
    assert "ereignisse=, uhr=, speicher=, antworten= und module= gehören der Brücke; das ist kein Einwand." in js
    assert "Brücke" not in abnahmetest.anfrage_gegenleser("summe(a, b)", TEST)
    # Wer über einen roten Test urteilt, weiß es auch
    for name, satz in (("php", "Listen und dicts gehen als Werte von PHP hin und her (Arrays)"),
                       ("js", "Listen und dicts gehen als Werte von JavaScript hin und her")):
        werte = planer.vorgaben(wege.sprache(name))
        assert satz in werte["runde"] and satz in werte["runde_frueher"]
    assert "Brücke" not in planer.vorgaben()["runde"] + planer.vorgaben(wege.sprache("bash"))["runde"]


def test_der_testschreiber_des_starts_sieht_die_seite(tmp_path):
    """Er sah nur das Modul, das main.js lädt; der Test prüfte dann das Spielbrett aus dem Beispiel des Kits."""
    def stufe(datei, code="", neu=True):
        eigen = {"neu": [Path(datei)], "aendern": []} if neu else {"neu": [], "aendern": [Path(datei)]}
        return SimpleNamespace(aufgabe=f"```javascript\n{code}```\n" if code else "", **eigen)

    stand_ = {"src/index.html": '<body><p id="stand"></p><script type="module" src="main.js"></script></body>',
              "src/oberflaeche/spiel.js": 'import { rate } from "../logik/regeln.js";\nimport * as ansicht from "./ansicht.js";\n',
              "src/logik/regeln.js": "export function rate() {}\n", "src/oberflaeche/ansicht.js": "export function zeichne() {}\n"}
    start = 'import { starte } from "./oberflaeche/spiel.js";\nstarte();\n'
    assert abnahmetest.gelesene_js(tmp_path, stufe("src/main.js", start), stand_) == [
        "src/index.html", "src/oberflaeche/spiel.js", "src/logik/regeln.js", "src/oberflaeche/ansicht.js"]
    for datei, inhalt in {**stand_, "src/main.js": start}.items():  # die nächste Kaskade: alles liegt im Repo
        (tmp_path / datei).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / datei).write_text(inhalt, encoding="utf-8")
    assert abnahmetest.gelesene_js(tmp_path, stufe("src/oberflaeche/ansicht.js", neu=False)) == ["src/index.html"]
    assert abnahmetest.gelesene_js(tmp_path, stufe("src/logik/regeln.js", neu=False)) == [], "Regeln prüft er ohne Seite"


def _vermutung(rolle, nr, titel, grund, plan=SWEEP_PLAN):
    sweep.vermutung(rolle, plan, nr, "verbindung: öffnet die Datenbank", (
        f"### HM-6 — {titel}\n- **Angreifer**: Harry (lokal)\n- **Erwartung**: Zusicherung \"sie öffnet\": ja\n"
        "- **Realität**: `verbindung()` wirft eine\n  `RuntimeException`.\n- **Ort des Fixes**: `src/a.php`\n"), grund)


def test_marv_meldet_nicht_noch_einmal_was_harry_nicht_belegen_konnte(repo, monkeypatch, tmp_path):  # noqa: F811
    """Beide meldeten dieselbe Ausnahme ohne Zugangsdaten, und das Kit suchte zweimal vier Minuten nach einem Test."""
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path / "notizen"))
    anfragen = _sweep_modell(monkeypatch)
    _vermutung("harry", 2, "Ohne Zugangsdaten HTTP 500", "kein roter Test (Code 6): Er zeigt den Fehler nicht.")
    _vermutung("harry", 3, "Unlesbar", "Antwort nicht in Form: Erwartung fehlt")
    _vermutung("harry", 4, "Noch einmal", "Doppel von HM-5")
    _vermutung("harry", 5, "Von früher", "kein roter Test (Code 6): nein", "plans/team-kaskade-0-alt.md")
    _vermutung("marv", 6, "Eigener", "kein roter Test (Code 6): nein")
    (tmp_path / "notizen" / "harry" / f"{Path(SWEEP_PLAN).stem}-punkt-7-leer-1.md").write_text("nichts", encoding="utf-8")
    assert _punkt(repo) == ("ohne", "geprüft, ohne Befund")
    assert anfragen[0].endswith(
        "\n=== SCHON VERMUTET ===\nDas hat Harry in dieser Kaskade gemeldet, und das Kit fand keinen Test, der es zeigt; der "
        "Mensch entscheidet darüber. Melde nichts davon noch einmal, auch nicht mit anderen Worten.\n"
        "- Ohne Zugangsdaten HTTP 500. Realität: `verbindung()` wirft eine `RuntimeException`.\n")
    assert "Eigener" in sweep.vermutet("harry", SWEEP_PLAN) and "Marv" in sweep.vermutet("harry", SWEEP_PLAN)
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path / "leer"))
    assert sweep.vermutet("marv", SWEEP_PLAN) == ""
