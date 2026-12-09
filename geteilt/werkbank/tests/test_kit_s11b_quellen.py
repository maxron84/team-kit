"""Skizze H, Welle S11b (BL-404): Ein Abnahmetest in Bash ersetzt jede Quelle; die echte Maschine liest er nie.

DER ANLASS (2026-12-09)
    Im zweiten Plan in Bash in `Feld J` (Kaskade 1, lokal, Exit 0) setzten die Tests der Stufen 2 bis 4
    WERKZEUG_OS_RELEASE; das Skript las WERKZEUG_OS_RELEASE_FILE. Der Testschreiber sah das Skript nach Stufe 1 nicht
    (im plan ist noch nichts gebaut) und nahm den Namen aus dem Beispiel einer Karte. So lasen 5 von 32 Tests die
    echte /etc/os-release und waren nur auf Debian 13 grün; die Selbstprüfung lief auf Debian 13 und sah nichts.
    Der Owner, wörtlich: „Kit verbessern, neu planen (Recommended)“.

WAS HIER GEPRUEFT WIRD
    (1) bashteile: die Quellen eines Skripts, ihre Vorgaben ins Leere, die Variablen, die ein Test setzt, und die,
        die kein Skript liest.
    (2) selbstpruefung.gruen in Bash: Ein Test, der eine Variable setzt, die kein Skript liest, ist rot und nennt
        beide Namen; ein Test, der eine Datei-Quelle nicht ersetzt, ist rot; ein Test, der jede ersetzt, ist grün,
        auch mit einem Programm aus PATH. In Python bleibt es, wie es war.
    (3) Der Testschreiber im plan sieht die Dateien, wie die Vorlagen der früheren Stufen sie hinterlassen
        (planer.stand_vor, abnahmetest.anfrage_test mit stand), beim ersten Test einer Stufe und beim neuen.
    (4) Die Vorgaben an Testschreiber und Runden in Bash nennen es; die in Python nicht.
"""
import shutil
from types import SimpleNamespace

import pytest

import abnahmetest
import bashteile
import bauauftrag
import lmrest
import lmsteuerung
import planer
import selbstpruefung
import wege

MIT_BASH = pytest.mark.skipif(shutil.which("bash") is None, reason="bash fehlt")
BASH = wege.SPRACHEN["bash"]
Z = "`" * 3
S = chr(0x2014)
ZIEL = "tests/test_k1_stufe1.py"

SKRIPT = r"""#!/usr/bin/env bash
# status — zeigt den Stand der Maschine.
set -euo pipefail

OS_RELEASE_FILE="${WERKZEUG_OS_RELEASE_FILE:-/etc/os-release}"
APT="${WERKZEUG_APT:-apt}"
DATEN="${WERKZEUG_DATEN:-$HOME/.werkzeug}"

# Die Version aus der os-release-Datei; Rückgabe 1, wenn sie fehlt.
version() {
    local zeile
    [[ -r "$OS_RELEASE_FILE" ]] || return 1
    zeile="$(grep -m1 '^VERSION_ID=' "$OS_RELEASE_FILE")" || return 1
    zeile="${zeile#VERSION_ID=}"
    printf '%s\n' "${zeile//\"/}"
}

# Die Zahl der Pakete, die apt als aktualisierbar nennt.
updates() {
    LC_ALL=C "$APT" list --upgradable 2>/dev/null | grep -c /
}

# Die Hilfe auf stdout.
hilfe() {
    cat <<'EOF'
VORGABE="${WERKZEUG_VORGABE:-/etc/werkzeug}"
EOF
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
    if ! v="$(version)"; then
        printf 'status: keine Version in %s\n' "$OS_RELEASE_FILE" >&2
        exit 1
    fi
    printf 'version: %s\n' "$v"
fi
"""

TEST_KOPF = '''import os
import subprocess
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[1]
SKRIPT = WURZEL / "src" / "status.sh"


def _lauf(**umgebung):
    env = dict(os.environ, LC_ALL="C", **umgebung)
    return subprocess.run(["bash", str(SKRIPT)], capture_output=True, text=True, env=env, timeout=30)


def _funktion(name, **umgebung):
    env = dict(os.environ, LC_ALL="C", **umgebung)
    return subprocess.run(["bash", "-c", f'source "$1" && {name}', "_", str(SKRIPT)], capture_output=True,
                          text=True, env=env, timeout=30)


def _os_release(tmp_path):
    datei = tmp_path / "os-release"
    datei.write_text('VERSION_ID="13"\\n', encoding="utf-8")
    return str(datei)


'''
# der Fall aus `Feld J`: der Name aus der Karte statt des Namens aus dem Skript
TEST_FALSCHER_NAME = TEST_KOPF + '''def test_version(tmp_path):
    r = _lauf(WERKZEUG_OS_RELEASE=_os_release(tmp_path))
    assert r.returncode == 0, r.stderr
    assert r.stdout == "version: 13\\n"
'''
TEST_OHNE_QUELLE = TEST_KOPF + '''def test_version():
    r = _lauf()
    assert r.returncode == 0, r.stderr
'''
TEST_RICHTIG = TEST_KOPF + '''def test_version(tmp_path):
    r = _lauf(WERKZEUG_OS_RELEASE_FILE=_os_release(tmp_path))
    assert (r.returncode, r.stdout) == (0, "version: 13\\n"), r.stderr


def test_updates_mit_apt_aus_path(tmp_path):
    ordner = tmp_path / "bin"
    ordner.mkdir()
    apt = ordner / "apt"
    apt.write_text("#!/usr/bin/env bash\\nprintf 'L\\\\na/x 1\\\\nb/x 2\\\\n'\\n", encoding="utf-8")
    apt.chmod(0o755)
    r = _funktion("updates", PATH=f"{ordner}{os.pathsep}{os.environ['PATH']}")
    assert (r.returncode, r.stdout) == (0, "2\\n"), r.stderr
'''
# Welle S12a: eine Stufe ohne Startblock prüft nur ihre Funktionen
TEST_NUR_UPDATES = TEST_KOPF + "def test_updates" + TEST_RICHTIG.split("def test_updates", 1)[1]


# --- (1) bashteile --------------------------------------------------------------------------------------------------

def test_die_quellen_sind_die_zuweisungen_mit_umgebungsvariable_und_vorgabe():
    assert bashteile.quellen(SKRIPT) == [("WERKZEUG_OS_RELEASE_FILE", "/etc/os-release"), ("WERKZEUG_APT", "apt"),
                                         ("WERKZEUG_DATEN", "$HOME/.werkzeug")], "Ein Heredoc zählt nicht."


def test_ins_leere_zeigen_nur_die_dateien_alles_andere_bleibt(tmp_path):
    leer = f"{tmp_path.as_posix()}/{bashteile.LEERE}"
    alt, neu = SKRIPT.split("\n"), bashteile.ins_leere(SKRIPT, tmp_path).split("\n")
    assert len(alt) == len(neu)
    assert [(a, b) for a, b in zip(alt, neu) if a != b] == [
        ('OS_RELEASE_FILE="${WERKZEUG_OS_RELEASE_FILE:-/etc/os-release}"',
         f'OS_RELEASE_FILE="${{WERKZEUG_OS_RELEASE_FILE:-{leer}/etc/os-release}}"'),
        ('DATEN="${WERKZEUG_DATEN:-$HOME/.werkzeug}"', f'DATEN="${{WERKZEUG_DATEN:-{leer}/HOME/.werkzeug}}"')]


def test_ins_leere_auch_mit_tilde_und_home_in_klammern(tmp_path):
    leer = f"{tmp_path.as_posix()}/{bashteile.LEERE}"
    text = 'A="${X_A:-~/.a}"\nexport B="${X_B:-${HOME}/b}"\nC="${X_C:-daten/c}"\n'
    assert bashteile.ins_leere(text, tmp_path) == (f'A="${{X_A:-{leer}/HOME/.a}}"\n'
                                                   f'export B="${{X_B:-{leer}/HOME/b}}"\nC="${{X_C:-daten/c}}"\n')


def test_die_variablen_die_ein_test_setzt_in_ihrer_folge_ohne_die_der_maschine():
    test = ('import os\n\n\ndef test_a(monkeypatch, tmp_path):\n'
            '    env = dict(os.environ, LC_ALL="C", WERKZEUG_APT="x", PATH="y")\n'
            '    env["WERKZEUG_DATEN"] = "z"\n'
            '    quellen = {"WERKZEUG_OS_RELEASE_FILE": "q", "HOME": "h", "klein": 1}\n'
            '    monkeypatch.setenv("WERKZEUG_MODUS", "m")\n'
            '    _lauf(**quellen, WERKZEUG_APT="x")\n')
    assert bashteile.gesetzte_variablen(test) == ["WERKZEUG_APT", "WERKZEUG_DATEN", "WERKZEUG_OS_RELEASE_FILE",
                                                  "WERKZEUG_MODUS"]
    assert bashteile.gesetzte_variablen("kein Python (") == []


def test_fremd_ist_eine_variable_die_kein_skript_liest_eine_attrappe_des_tests_liest_mit():
    test = ('r = _lauf(WERKZEUG_OS_RELEASE="x", WERKZEUG_APT="y", ATTRAPPE_CODE="1")\n'
            'ATTRAPPE = "#!/usr/bin/env bash\\nexit ${ATTRAPPE_CODE:-0}\\n"\n')
    assert bashteile.fremde_variablen(test, [SKRIPT]) == ["WERKZEUG_OS_RELEASE"]
    assert bashteile.fremde_variablen(TEST_RICHTIG, [SKRIPT]) == []


# --- (2) die Selbstprüfung in Bash ----------------------------------------------------------------------------------

def _projekt(tmp_path):
    w = tmp_path / "projekt"
    (w / "src").mkdir(parents=True)
    (w / "tests").mkdir()
    return w


@MIT_BASH
def test_rot_wenn_der_test_eine_variable_setzt_die_kein_skript_liest(tmp_path):
    gruen, ausgabe = selbstpruefung.gruen(_projekt(tmp_path), [("src/status.sh", SKRIPT, True)], TEST_FALSCHER_NAME,
                                          ZIEL)
    assert not gruen
    assert ausgabe == ("Der Test setzt WERKZEUG_OS_RELEASE, aber kein Skript liest diese Umgebungsvariable. Die "
                       "Skripte lesen: WERKZEUG_OS_RELEASE_FILE, WERKZEUG_APT, WERKZEUG_DATEN. Ein Test ersetzt eine "
                       "Quelle nur über die Variable, die das Skript liest; sonst liest er die echte Maschine.")


@MIT_BASH
def test_rot_wenn_der_test_eine_datei_quelle_nicht_ersetzt(tmp_path):
    gruen, ausgabe = selbstpruefung.gruen(_projekt(tmp_path), [("src/status.sh", SKRIPT, True)], TEST_OHNE_QUELLE,
                                          ZIEL)
    assert not gruen and f"/{bashteile.LEERE}/etc/os-release" in ausgabe, ausgabe


@MIT_BASH
def test_gruen_wenn_der_test_jede_quelle_ersetzt_auch_ein_programm_ueber_path(tmp_path):
    gruen, ausgabe = selbstpruefung.gruen(_projekt(tmp_path), [("src/status.sh", SKRIPT, True)], TEST_RICHTIG, ZIEL)
    assert gruen, ausgabe


@MIT_BASH
def test_das_skript_im_repo_bleibt_wie_es_ist(tmp_path):
    w = _projekt(tmp_path)
    (w / "src" / "status.sh").write_text(SKRIPT, encoding="utf-8")
    assert not selbstpruefung.gruen(w, [("src/status.sh", SKRIPT, True)], TEST_OHNE_QUELLE, ZIEL)[0]
    assert (w / "src" / "status.sh").read_text(encoding="utf-8") == SKRIPT


def test_in_python_bleibt_es_wie_es_war(tmp_path):
    w = tmp_path / "projekt"
    w.mkdir()
    (w / "pyproject.toml").write_text('[tool.pytest.ini_options]\npythonpath = ["src"]\n', encoding="utf-8")
    test = ("import a\n\n\ndef test_f(monkeypatch):\n    monkeypatch.setenv(\"NIRGENDS_GELESEN\", \"x\")\n"
            "    assert a.f() == 1\n")
    assert selbstpruefung.gruen(w, [("src/a.py", "def f():\n    return 1\n", True)], test, "tests/test_a.py")[0]


# --- (3) der Testschreiber sieht den Stand nach den früheren Stufen ------------------------------------------------

EINS = f"**Umsetzung:** neu.\n\n{Z}bash\n{SKRIPT}{Z}"
ZWEI = (f"**Umsetzung:** die Hilfe.\n\n{Z}bash\n# Die Hilfe auf stdout.\nhilfe() {{\n    echo 'Aufruf: status.sh'\n}}"
        f"\n{Z}")
SCHNITT = [{"nr": 1, "titel": "Version", "datei": "src/status.sh", "neu": True, "funktionen": [], "inhalt": "v."},
           {"nr": 2, "titel": "Hilfe", "datei": "src/status.sh", "neu": False, "funktionen": ["hilfe"],
            "inhalt": "h."}]


def test_stand_vor_einer_stufe_sind_die_vorlagen_der_frueheren(tmp_path):
    w = _projekt(tmp_path)
    assert planer.stand_vor(w, SCHNITT, [EINS, ZWEI], 1) == {}
    assert planer.stand_vor(w, SCHNITT, [EINS, ZWEI], 2) == {"src/status.sh": SKRIPT}
    nach_zwei = planer.stand_vor(w, SCHNITT + [dict(SCHNITT[1], nr=3)], [EINS, ZWEI, ZWEI], 3)["src/status.sh"]
    assert "    echo 'Aufruf: status.sh'\n" in nach_zwei and "VORGABE=" not in nach_zwei


def test_die_anfrage_des_testschreibers_zeigt_die_datei_aus_dem_stand(tmp_path):
    w = _projekt(tmp_path)
    auftrag = bauauftrag.Bauauftrag(plan="p.md", stufe=2, titel="Hilfe", aufgabe="AUFGABE", aendern=["src/status.sh"])
    ohne = abnahmetest.anfrage_test(w, auftrag, "tests/test_k1_stufe2.py", abnahmetest.AUFTRAG_TEST_BASH)
    mit = abnahmetest.anfrage_test(w, auftrag, "tests/test_k1_stufe2.py", abnahmetest.AUFTRAG_TEST_BASH, "",
                                   {"src/status.sh": SKRIPT})
    assert "--- src/status.sh ---" not in ohne, "Im Repo gibt es das Skript noch nicht."
    assert "=== DATEIEN ===\n--- src/status.sh ---\n" + bauauftrag.umzaeunen(SKRIPT, "bash") in mit


class _Sitzung:
    def __init__(self, *a, **k):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, schluessel):
        return 0.0


@MIT_BASH
def test_plan_gibt_dem_testschreiber_den_stand_vor_jeder_stufe(tmp_path, monkeypatch):
    w = _projekt(tmp_path)
    ort = "plans/team-kaskade-1-stand/auftrag.md"
    (w / ort).parent.mkdir(parents=True)
    (w / ort).write_text(f"**Plan:** Kaskade 1 {S} Stand\n**Typ:** Produkt\n**Auftrag:** zeigt den Stand.\n"
                         "**Vorbild:** keins\n---\n\n## Lage\n\nNeu.\n", encoding="utf-8")
    (w / "werkbank.toml").write_text('[techstack]\nstack = "bash"\n', encoding="utf-8")
    (w / "pyproject.toml").write_text('[tool.pytest.ini_options]\ntestpaths = ["tests"]\n', encoding="utf-8")
    vorgaben, vorlagen, staende = planer.vorgaben(BASH, w), [EINS, ZWEI], {}
    schnitt = (f"## Stufe 1 {S} Version\nneu: src/status.sh\ninhalt: zeigt die Version.\n\n"
               f"## Stufe 2 {S} Hilfe\naendern: src/status.sh\nfunktion: hilfe\ninhalt: die Hilfe.\n")
    fokus = f"{Z}fokus\nnaht: status.hilfe: gibt die Hilfe aus.\n{Z}\n"

    def auftrag(url, modell, text, max_tokens=0, denkstufe=""):
        for was in ("vorlage", "schnitt", "fokus"):
            if text.startswith(vorgaben[was]):
                antwort = vorlagen.pop(0) if was == "vorlage" else {"schnitt": schnitt, "fokus": fokus}[was]
                return SimpleNamespace(text=antwort, prompt_token=1, ausgabe_token=1, denk_token=0, einlesen_s=0.0,
                                       erzeugen_s=0.0)
        raise AssertionError(text[:120])

    def abnahme_lokal(wurzel, plan, stufe, **weiter):
        staende[stufe] = weiter.get("stand")
        quelle = wurzel / bauauftrag.lies(wurzel, plan, stufe, "bash").abnahme[0].quelle
        quelle.parent.mkdir(parents=True, exist_ok=True)
        quelle.write_text(TEST_RICHTIG if stufe == 1 else TEST_NUR_UPDATES, encoding="utf-8")
        return {"code": 0, "geschrieben": [str(quelle)], "uebersprungen": [], "fehler": []}

    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", abnahme_lokal)
    monkeypatch.delenv("WERKBANK_OPENROUTER", raising=False)
    code, meldung = planer.lauf(w, ort)
    assert code == 0, meldung
    assert staende == {1: {}, 2: {"src/status.sh": SKRIPT}}


# --- (4) die Vorgaben -----------------------------------------------------------------------------------------------

def test_die_vorgaben_in_bash_nennen_die_quellen_die_in_python_nicht():
    schreiber = abnahmetest.AUFTRAG_TEST_BASH
    assert "aus den Zuweisungen oben im Skript, nie aus einem Beispiel" in schreiber and bashteile.LEERE in schreiber
    assert "jede Quelle, die das Skript liest oder ruft" in schreiber and "nie die echte Maschine" in schreiber
    for runde in (planer.RUNDE_BASH, planer.RUNDE_FRUEHER_BASH):
        assert bashteile.LEERE in runde and "kein Skript liest" in runde and "Urteil Test" in runde
    for vorgabe in (abnahmetest.AUFTRAG_TEST, planer.RUNDE, planer.RUNDE_FRUEHER):
        assert bashteile.LEERE not in vorgabe
