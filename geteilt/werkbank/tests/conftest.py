import contextlib
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pytest

# Die Module der Werkbank liegen im Ordner ueber tests/ (im Kit geteilt/werkbank/,
# in einem Projekt team/werkbank/); in `Feld H` lagen sie unter src/ und kamen
# ueber pyproject.toml in den Suchpfad.
PROJEKT = Path(__file__).resolve().parent.parent
if str(PROJEKT) not in sys.path:
    sys.path.insert(0, str(PROJEKT))

# Die Ordner und Dateien des Projekts liest die Werkbank aus der Umgebung, frank.py schon beim Import
# (Welle S5b). In einer Installation stehen sie dort; die Tests rechnen mit der Vorgabe. Weg damit, bevor ein
# Testmodul die Werkbank laedt — die Faelle, die andere Werte brauchen, starten sie als eigenen Prozess.
ORDNER_DES_PROJEKTS = ("TEAM_PRODUKTIVCODE", "TEAM_TEST_ORDNER", "TEAM_PLAN_ORDNER", "TEAM_WEITERER_CODE",
                       "TEAM_BEUTEBUCH", "TEAM_ERMITTLUNGSAKTEN", "TEAM_CHANGELOG", "TEAM_FIX_PRAEFIX")
for _name in ORDNER_DES_PROJEKTS:
    os.environ.pop(_name, None)

# Die Einstellungen der Werkbank (Welle S30) liest sie beim Import von modellwahl und lmsteuerung; kein Test liest die
# der Maschine. Die Fälle, die eine Datei brauchen, setzen WERKBANK_EINSTELLUNGEN selbst, meist für einen Prozess.
os.environ["WERKBANK_EINSTELLUNGEN"] = os.path.join(tempfile.gettempdir(), "werkbank-keine-einstellungen-im-test",
                                                    "einstellungen.toml")
# werkbank.py datenbank (Welle S86, Kit-BL-602) prüft mit PHP die Datenbank des Menschen. Kein Test fasst den Server von
# MariaDB der Maschine an: Sein Socket zeigt hier ins Leere. Wer einen Server braucht, startet einen eigenen und setzt
# WERKBANK_MARIADB_SOCKET selbst.
os.environ["WERKBANK_MARIADB_SOCKET"] = os.path.join(tempfile.gettempdir(), "werkbank-kein-mariadb-im-test",
                                                     "mysqld.sock")

# Den Leitfaden zum Ausprobieren öffnet das Kit im Editor (Welle S118, Kit-BL-754). Kein Test öffnet den der Maschine;
# wer einen braucht, nennt hier ein eigenes Programm.
os.environ["WERKBANK_EDITOR"] = "aus"

import bausteine  # noqa: E402
import dartteile  # noqa: E402

# Ein Projekt hat eine Sprache, und Tests mit dem echten Werkzeug einer anderen beweisen dort nichts; beim Update in
# einem Projekt in Python kosteten sie die Hälfte der Zeit (Welle S99, Kit-BL-685). Der Installer nennt die Sprache in
# WERKBANK_TESTS_SPRACHE; ohne sie läuft alles, so im Kit. Die Programme der anderen Sprachen fehlen den Tests dann, als
# wären sie nicht installiert: Wer sie braucht, setzt sich selbst aus (MIT_FLUTTER, NODE, PHP). Die Attrappen bleiben.
PROGRAMME = {"flutter": ("flutter", "dart"), "js": ("node",),
             "php": ("php", "mariadb", "mysql", "mariadbd", "mysqld", "mariadb-install-db", "mysql_install_db",
                     "mariadb-admin"),
             "pwsh": ("pwsh",)}  # Welle S113 (Kit-BL-387)


def _ohne_fremde_werkzeuge(sprache, which=shutil.which):
    """shutil.which für Tests in einem Projekt dieser Sprache. Flutter findet die Werkbank auch ohne PATH; seinen Ordner
    nennt KIT_FREMDES_FLUTTER, dann gilt er als nicht da."""
    os.environ.pop("KIT_FREMDES_FLUTTER", None)
    if sprache not in ("python", "bash", *PROGRAMME):
        return which
    weg = {which(p) for art, namen in PROGRAMME.items() if art != sprache for p in namen} - {None}
    flutter = dartteile.flutter_ordner()
    if sprache != "flutter" and flutter:
        os.environ["KIT_FREMDES_FLUTTER"] = str(flutter)

    def gefunden(cmd, *argumente, **weiter):
        ort = which(cmd, *argumente, **weiter)
        return None if ort in weg else ort
    return gefunden


shutil.which = _ohne_fremde_werkzeuge(os.environ.get("WERKBANK_TESTS_SPRACHE", ""))


WERKSTATT = "flutterbruecke-kit"  # so beginnt der Ordner der Brücke zu Flutter im Test


def _verwaist(ordner):
    """Ist der Lauf weg, dessen Nummer am Ende des Namens steht, und der Ordner über eine Stunde alt? Unter Windows
    schickte os.kill dem Lauf Strg+C; dort zählt nur der Tag."""
    nr = ordner.name.rpartition("-")[2]
    if os.name != "posix" or not nr.isdigit() or time.time() - ordner.stat().st_mtime < 3600:
        return False
    try:
        os.kill(int(nr), 0)
    except ProcessLookupError:
        return True
    except (OSError, OverflowError):
        pass
    return False


def pytest_configure(config):
    """Welle S105 (Kit-BL-713): Die Brücke zu Flutter baut je App, die zugleich läuft, einen Ordner von rund 90 MB und
    lässt ihn für den nächsten Lauf liegen. Im Test teilen sich alle Prozesse eines Laufs einen, und mit dem Lauf ist er
    weg: Im Ordner für Temporäres, oft im Arbeitsspeicher, lagen sonst nach zehn Läufen 6,8 GB. Was ein abgeschossener
    Lauf liegen ließ, räumt ein späterer weg."""
    if hasattr(config, "workerinput") and WERKSTATT in os.environ.get("FLUTTERBRUECKE_ORDNER", ""):
        return  # ein Prozess von pytest-xdist: Der erste nannte den Ordner schon
    temp = Path(tempfile.gettempdir())
    for alt in temp.glob(WERKSTATT + "*"):
        with contextlib.suppress(OSError):
            if _verwaist(alt) or time.time() - alt.stat().st_mtime > 24 * 3600:
                shutil.rmtree(alt)
    ordner = temp / f"{WERKSTATT}-{os.getpid()}"
    os.environ["FLUTTERBRUECKE_ORDNER"] = str(ordner)
    config.add_cleanup(lambda: shutil.rmtree(ordner, ignore_errors=True))


@pytest.fixture(autouse=True)
def _eigene_sperre(tmp_path, monkeypatch):
    """Kein Test teilt die Sperre der Maschine (und damit nichts mit einem echten Lauf)."""
    monkeypatch.setenv("WERKBANK_SPERRE", str(tmp_path / "sperre.lock"))


@pytest.fixture(autouse=True)
def _ohne_zeitstempel(monkeypatch):
    """Welle S49 (Kit-BL-506): Der Vermittler stempelt jede Antwort des Beraters; die Tests von vorher prüfen den Strom
    ohne Stempel. Die Tests der Welle S49 schalten ihn wieder an."""
    monkeypatch.setenv("WERKBANK_BERATER_ZEIT", "aus")


@pytest.fixture(autouse=True)
def _eigene_notizen(tmp_path, monkeypatch):
    """Kein Lauf schreibt sein Protokoll in den Arbeitsordner (im Test-Repo oder im Projekt)."""
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path / "protokoll-notizen"))


@pytest.fixture(autouse=True)
def _kein_lm_studio(tmp_path, monkeypatch):
    """Kein Test erreicht das echte LM Studio (K24): lms und Schnittstelle zeigen ins Leere, und jede Meldung
    davon nennt kein-lm-studio-im-test (frank.KEIN_LM). Sitzung und Anfrage gehören als Attrappe in den Test."""
    monkeypatch.setenv("WERKBANK_LMS", str(tmp_path / "kein-lm-studio-im-test" / "lms"))
    monkeypatch.setenv("WERKBANK_URL", "http://127.0.0.1:9/kein-lm-studio-im-test")


@pytest.fixture(autouse=True)
def _eine_anfrage_nach_der_anderen(monkeypatch):
    """Welle S96 (Kit-BL-694): Mit mehreren Plätzen fragt die Werkbank im Voraus; die Tests von vorher zählen Anfragen
    und Ladebefehle. Die Tests der Welle S96 schalten es wieder an."""
    monkeypatch.setenv("WERKBANK_ZUGLEICH", "1")


@pytest.fixture(autouse=True)
def _keine_messung_der_maschine(tmp_path, monkeypatch):
    """Kein Test liest die Karte der Maschine oder schreibt ihren Verlauf (K27): nvidia-smi zeigt ins Leere,
    der Verlauf des Stresstests liegt im Wegwerf-Ordner, und der Zähler für den Strom ist aus (Welle S91). Ein Test, der
    sie braucht, setzt eine Attrappe. Ebenso die
    Daten der Maschine (WERKBANK_HEIM, Welle S5d): Datensaetze, Arbeitsordner und Messlauf nie unter ~/.werkbank."""
    monkeypatch.setenv("WERKBANK_NVIDIA_SMI", str(tmp_path / "kein-nvidia-smi-im-test" / "nvidia-smi"))
    monkeypatch.setenv("WERKBANK_STROMZAEHLER", "aus")
    monkeypatch.setenv("WERKBANK_VERLAUF", str(tmp_path / "stresstest-verlauf.jsonl"))
    monkeypatch.setenv("WERKBANK_HEIM", str(tmp_path / "werkbank-heim"))


@pytest.fixture(autouse=True)
def _keine_pruefwerkzeuge_der_maschine(tmp_path, monkeypatch):
    """Kein Test fährt shellcheck oder ruff der Maschine (Welle S9c): Liegen sie dort, prüfte bau jede Stufe der
    Attrappen, und die Suite hinge an der Maschine. Ein Test, der eine Prüfung braucht, setzt WERKBANK_SHELLCHECK
    oder WERKBANK_RUFF auf eine Attrappe oder das echte Programm."""
    monkeypatch.setenv("WERKBANK_SHELLCHECK", str(tmp_path / "kein-shellcheck-im-test" / "shellcheck"))
    monkeypatch.setenv("WERKBANK_RUFF", str(tmp_path / "kein-ruff-im-test" / "ruff"))


@pytest.fixture(autouse=True)
def _kein_tmux_der_maschine(tmp_path, monkeypatch):
    """Kein Test tippt in ein Terminal der Maschine (Welle S28, Kit-BL-451): Der Hook für Cline tippt den Befehl des
    Beraters über tmux; im Test zeigt WERKBANK_TMUX ins Leere, und TMUX (der Server, in dem die Suite vielleicht
    läuft) ist weg. Ein Test, der tmux braucht, startet einen eigenen Server mit eigenem Socket."""
    monkeypatch.setenv("WERKBANK_TMUX", str(tmp_path / "kein-tmux-im-test" / "tmux"))
    monkeypatch.delenv("TMUX", raising=False)


@pytest.fixture(autouse=True)
def _kein_openrouter_schalter(monkeypatch):
    """Kein Test erbt den Schalter WERKBANK_OPENROUTER aus der Shell (Owner 2026-11-20): sonst gingen Sitzungen und
    Anfragen der Attrappen ins Netz. Ein Test, der ihn braucht, setzt ihn selbst."""
    monkeypatch.delenv("WERKBANK_OPENROUTER", raising=False)


@pytest.fixture(autouse=True)
def _nicht_im_terminal_des_beraters(monkeypatch):
    """Fährt der Berater die Suite, setzt Cline CLINE_ACTIVE (Welle S121, Kit-BL-773): Meldungen nennen dann seinen Weg
    statt den des Menschen. Ein Test, der das braucht, setzt es selbst."""
    monkeypatch.delenv("CLINE_ACTIVE", raising=False)


@pytest.fixture(autouse=True)
def _ordner_aus_der_vorgabe(monkeypatch):
    """Kein Test erbt die Ordner eines Projekts (Skizze H, Welle S5a): In einer Installation stehen
    TEAM_PRODUKTIVCODE, TEAM_TEST_ORDNER, TEAM_PLAN_ORDNER und TEAM_WEITERER_CODE in der Umgebung, die Tests
    rechnen mit der Vorgabe src/, tests/, plans/. Ein Test, der sie braucht, setzt sie selbst."""
    for name in ORDNER_DES_PROJEKTS:
        monkeypatch.delenv(name, raising=False)


@pytest.fixture(autouse=True)
def _kein_festes_modell(monkeypatch):
    """Kein Test erbt ein festes Modell aus der Umgebung (K28): WERKBANK_MODELL ist leer, bis ein Test es
    setzt."""
    monkeypatch.delenv("WERKBANK_MODELL", raising=False)


@pytest.fixture
def kaefig_attrappe(tmp_path, monkeypatch):
    """alt oder neu (K42, BL-44): der Käfig als Attrappe für Tests von consultant.lauf und lauf_entfernt.
    kaefig.bereit legt das Zuhause tmp_path/kaefig-zuhause an und liefert es, kaefig.starte liefert den Prozess None,
    kaefig.ende tut nichts; kein bwrap, kein VSCodium, nichts im echten Zuhause. Liefert die Liste der Aufrufe, je
    (name, argumente). Ohne kaefig (vor K42) oder ohne einen der Namen ersetzt sie nur, was es gibt."""
    aufrufe = []
    try:
        import kaefig
    except ImportError:
        return aufrufe
    zuhause = tmp_path / "kaefig-zuhause"

    def bereit(*a, **k):
        aufrufe.append(("bereit", a, k))
        zuhause.mkdir(exist_ok=True)
        return zuhause

    monkeypatch.setattr(kaefig, "bereit", bereit, raising=False)
    monkeypatch.setattr(kaefig, "starte", lambda *a, **k: aufrufe.append(("starte", a, k)), raising=False)
    monkeypatch.setattr(kaefig, "ende", lambda *a, **k: aufrufe.append(("ende", a, k)), raising=False)
    return aufrufe


@pytest.fixture
def git_repo(tmp_path):
    """Temporäres Repo mit eigener Kennung, ohne CRLF-Umwandlung, mit einem ersten Commit."""
    wurzel = tmp_path / "repo"
    wurzel.mkdir()

    def git(*args):
        subprocess.run(["git", "-C", str(wurzel), *args], check=True, capture_output=True)

    git("init", "-q")
    git("config", "user.name", "Test")
    git("config", "user.email", "test@example.invalid")
    git("config", "core.autocrlf", "false")
    git("config", "commit.gpgsign", "false")
    (wurzel / ".gitignore").write_text("__pycache__/\n.pytest_cache/\n")
    git("add", ".gitignore")
    git("commit", "-q", "-m", "start")
    return wurzel


@pytest.fixture(scope="session", autouse=True)
def _stolperdraht():
    """Kein Test darf das Repo des Projekts selbst verändern: HEAD und Status vorher = nachher."""
    vorher = bausteine.zustand(PROJEKT)
    yield
    unterschied = bausteine.abweichung(vorher, bausteine.zustand(PROJEKT))
    if unterschied:
        pytest.fail(f"Die Testsitzung hat das Repo des Projekts verändert: {unterschied}", pytrace=False)
