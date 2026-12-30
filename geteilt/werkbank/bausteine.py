"""Bausteine für ein Git-Repo: prüfen und committen. Jeder bekommt die Wurzel ausdrücklich."""

import atexit
import contextlib
import functools
import io
import json
import locale
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import kitpfade

FRIST_SMOKE_S = 600
CODE_FRIST = 124


class BausteinFehler(Exception):
    """Ein Git-Befehl ist gescheitert; der Text trägt Befehl und Ausgabe."""


FRIST_GIT_S = 120
VERDICHTEN_AB = 3
VERDICHTEN_ZEILEN = 10


def git(wurzel, *args, frist_s=None):
    """Führt `git <args>` in der Wurzel aus; liefert die Ausgabe, wirft bei Fehlercode.
    Mit `frist_s` wirft eine Überschreitung ebenfalls (HM-20)."""
    if frist_s is None:
        lauf = subprocess.run(["git", "-C", str(wurzel), *args], capture_output=True)
        aus = (lauf.stdout + lauf.stderr).decode("utf-8", "replace")
        if lauf.returncode != 0:
            raise BausteinFehler(f"git {' '.join(args)} (Code {lauf.returncode}): {aus.strip()}")
        return lauf.stdout.decode("utf-8", "replace")
    # Mit Frist: eigene Sitzung und Prozessbaum beenden, sonst hält ein Hook den index.lock weiter.
    extra = {"start_new_session": True} if os.name != "nt" else {}
    prozess = subprocess.Popen(["git", "-C", str(wurzel), *args], stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, **extra)
    try:
        out, err = prozess.communicate(timeout=frist_s)
    except subprocess.TimeoutExpired:
        _beenden(prozess)
        try:
            prozess.communicate(timeout=5)  # ein Enkel kann die Rohre noch halten
        except subprocess.TimeoutExpired:
            pass
        # Ein hart beendetes git räumt seinen index.lock nicht weg; er stammt von uns.
        try:
            ordner = subprocess.run(["git", "-C", str(wurzel), "rev-parse", "--absolute-git-dir"],
                                    capture_output=True).stdout.decode("utf-8", "replace").strip()
            if ordner:
                (Path(ordner) / "index.lock").unlink()
        except OSError:
            pass
        raise BausteinFehler(f"git {' '.join(args)}: keine Antwort nach {frist_s} s") from None
    except BaseException:
        _beenden(prozess)
        raise
    lauf = subprocess.CompletedProcess(prozess.args, prozess.returncode, out, err)
    aus = (lauf.stdout + lauf.stderr).decode("utf-8", "replace")
    if lauf.returncode != 0:
        raise BausteinFehler(f"git {' '.join(args)} (Code {lauf.returncode}): {aus.strip()}")
    return lauf.stdout.decode("utf-8", "replace")


def vor_dem_plan(wurzel, plan):
    """Der Commit, mit dem der Plan einer Kaskade dazukam: der Stand, bevor sie etwas baute (Welle S93). Leer, wenn der
    Plan nicht in git liegt."""
    zeilen = git(wurzel, "log", "--format=%H", "--diff-filter=A", "--", str(plan)).split()
    return zeilen[-1] if zeilen else ""


def fassung(wurzel, sha, ort):
    """Legt das Projekt, wie es im Commit sha steht, in den Ordner ort."""
    inhalt = subprocess.run(["git", "-C", str(wurzel), "archive", "--format=tar", sha], capture_output=True, check=True)
    with tarfile.open(fileobj=io.BytesIO(inhalt.stdout)) as tar:
        tar.extractall(ort, filter="data")


def ist_wurzel(ordner):
    """Ist der Ordner selbst die oberste Ebene eines Git-Repos?"""
    ordner = Path(ordner)
    if not ordner.is_dir():
        return False
    lauf = subprocess.run(["git", "-C", str(ordner), "rev-parse", "--show-toplevel"], capture_output=True)
    if lauf.returncode != 0:
        return False
    oben = lauf.stdout.decode("utf-8", "replace").strip()
    return os.path.normcase(os.path.realpath(oben)) == os.path.normcase(os.path.realpath(ordner))


def unsauber(wurzel):
    """Zeilen aus `git status --porcelain`; Ignoriertes zählt nicht, Unversioniertes je Datei."""
    aus = git(wurzel, "status", "--porcelain", "--untracked-files=all")
    return [z for z in aus.splitlines() if z.strip()]


def versioniert(wurzel, pfad):
    """Kennt der Index den Pfad?"""
    lauf = subprocess.run(["git", "-C", str(wurzel), "ls-files", "--error-unmatch", "--", str(pfad)],
                          capture_output=True)
    return lauf.returncode == 0


def ignoriert(wurzel, pfad):
    """Würde `git add` den Pfad wegen `.gitignore` ablehnen?"""
    lauf = subprocess.run(["git", "-C", str(wurzel), "check-ignore", "-q", "--no-index", "--", str(pfad)],
                          capture_output=True)
    return lauf.returncode == 0


def ignoriert_oder_fehler(wurzel, pfad):
    """Wie `ignoriert`, aber dreiwertig: True/False, bei Git-Fehler (Exit ≥ 2, z. B. 128) der Fehlertext (HM-27)."""
    lauf = subprocess.run(["git", "-C", str(wurzel), "check-ignore", "-q", "--no-index", "--", str(pfad)],
                          capture_output=True)
    if lauf.returncode in (0, 1):
        return lauf.returncode == 0
    return lauf.stderr.decode("utf-8", "replace").strip() or f"git check-ignore endete mit {lauf.returncode}"


def hat_versioniertes(wurzel, ordner):
    """Liegt im Ordner mindestens eine Datei, die der Index kennt?"""
    lauf = subprocess.run(["git", "-C", str(wurzel), "ls-files", "--", str(ordner)], capture_output=True)
    return lauf.returncode == 0 and bool(lauf.stdout.strip())


def commit_hindernisse(wurzel):
    """Gründe, aus denen `git commit` hier nicht gelingen kann, ohne es zu versuchen (HM-20)."""
    gruende = []
    lauf = subprocess.run(["git", "-C", str(wurzel), "var", "GIT_COMMITTER_IDENT"], capture_output=True,
                          stdin=subprocess.DEVNULL)
    if lauf.returncode != 0:
        gruende.append("keine Commit-Kennung (user.name/user.email fehlen)")
    lauf = subprocess.run(["git", "-C", str(wurzel), "config", "--type=bool", "--get", "commit.gpgsign"],
                          capture_output=True)
    if lauf.returncode == 0 and lauf.stdout.decode().strip() == "true":
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            umgebung = dict(os.environ)
            umgebung["GIT_OBJECT_DIRECTORY"] = tmp
            extra = {"start_new_session": True} if os.name != "nt" else {}
            # Leerer Baum im Objektformat dieses Repos (SHA-1 oder SHA-256), ohne etwas zu schreiben (HM-44).
            baum = subprocess.run(["git", "-C", str(wurzel), "hash-object", "-t", "tree", "--stdin"],
                                  input=b"", capture_output=True)
            baum_name = baum.stdout.decode().strip() if baum.returncode == 0 else "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
            # Ausgabe über eine Datei, nicht über Pipes: Ein vom Signieren gestarteter Dienst erbt die Pipe-Enden
            # und hielte `communicate` offen, obwohl git längst fertig ist (HM-45; wie in `pruefe`).
            with tempfile.TemporaryFile() as aus:
                prozess = subprocess.Popen(
                    ["git", "-C", str(wurzel), "commit-tree", "-S", "-m", "werkbank-probe",
                     baum_name],
                    stdin=subprocess.DEVNULL, stdout=aus, stderr=subprocess.STDOUT,
                    env=umgebung, **extra)
                try:
                    prozess.wait(timeout=FRIST_GIT_S)
                except subprocess.TimeoutExpired:
                    _beenden(prozess)
                    try:
                        prozess.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        pass
                    gruende.append(
                        f"commit.gpgsign=true, aber Signieren antwortet nicht binnen {FRIST_GIT_S} s"
                        f" (wartet es auf eine Passworteingabe?)")
                except BaseException:
                    _beenden(prozess)
                    raise
                else:
                    if prozess.returncode != 0:
                        aus.seek(0)
                        text = aus.read().decode("utf-8", "replace")
                        zeilen = [z for z in text.splitlines() if z.strip()]
                        gruende.append("commit.gpgsign=true, aber Signieren scheitert: " + "; ".join(zeilen))
    return gruende


def unveraendert(wurzel, pfad):
    """Gleicht die Arbeitskopie dem `HEAD`, gleich ob sie CRLF hat?"""
    ziel = Path(wurzel) / pfad
    lauf = subprocess.run(["git", "-C", str(wurzel), "show", f"HEAD:{Path(pfad).as_posix()}"],
                          capture_output=True)
    if lauf.returncode != 0 or not ziel.is_file():
        return False
    return lauf.stdout.replace(b"\r\n", b"\n") == ziel.read_bytes().replace(b"\r\n", b"\n")


def _beenden(prozess):
    """Beendet den Prozess mit allem, was er gestartet hat. Seit Welle S98 (Kit-BL-697) unter Linux auch, wenn er
    selbst schon fertig ist: Ein Programm, das ein Test im Hintergrund startete, lief sonst weiter."""
    if os.name == "nt":
        if prozess.poll() is not None:
            return
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(prozess.pid)], capture_output=True)
    else:
        import signal
        try:
            os.killpg(prozess.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
        if prozess.poll() is not None:
            return
    try:
        prozess.kill()
    except OSError:
        pass


def _umgebung(rein=True, vorn=None):
    # Kein Bytecode schreiben: Ändert das Modell eine Datei ohne ihre Größe zu ändern (`-` zu `+`),
    # hielte ein gleichzeitiger .pyc dieselbe Sekunde für aktuell, und die Abnahme bliebe rot.
    # rein=True (Abnahme der Stufe): zusätzlich ohne PYTHONPATH und WERKBANK_*, damit die Tests des Modells
    # nicht gegen Werte des Anwenders laufen. rein=False (Smoke-Test): Umgebung des Anwenders unverändert,
    # nur ohne Bytecode — der Smoke-Test prüft denselben Befehl in derselben Welt wie die Doku (HM-16).
    if rein:
        # Auch ohne Farbvorgaben (FORCE_COLOR, PY_COLORS, PYTEST_ADDOPTS): ANSI-Codes gehören nicht in Auftrag und Bericht (HM-53).
        umgebung = {k: v for k, v in os.environ.items()
                    if k not in ("PYTHONPATH", "FORCE_COLOR", "PY_COLORS", "PYTEST_ADDOPTS") and not k.startswith("WERKBANK_")}
    else:
        umgebung = dict(os.environ)
    umgebung["PYTHONDONTWRITEBYTECODE"] = "1"
    if vorn:  # Welle S102 (BL-412): ein Ordner mit Programmen, den die Suche nach einem Befehl zuerst findet
        umgebung["PATH"] = f"{vorn}{os.pathsep}{umgebung.get('PATH', '')}"
    return umgebung


# Welle S98 (Kit-BL-698): Was in einem Nebenfaden noch läuft, wenn das Programm endet (etwa nach Strg+C), endet mit ihm
_LAEUFT = set()


@atexit.register
def _rest_beenden():
    for prozess in list(_LAEUFT):
        _beenden(prozess)


def pruefe(wurzel, befehl, frist_s, rein=True, vorn=None):
    """Befehl im Vordergrund in der Wurzel; (Code, Ausgabe, Sekunden). Nach der Frist: Code 124. vorn wie in
    _umgebung."""
    start = time.monotonic()
    extra = {"start_new_session": True} if os.name != "nt" else {}
    with tempfile.TemporaryFile() as aus:
        prozess = subprocess.Popen(befehl, cwd=str(wurzel), env=_umgebung(rein, vorn), stdin=subprocess.DEVNULL,
                                   stdout=aus, stderr=subprocess.STDOUT, **extra)
        _LAEUFT.add(prozess)
        try:
            try:
                code = prozess.wait(timeout=frist_s)
            except subprocess.TimeoutExpired:
                _beenden(prozess)
                prozess.wait()
                code = CODE_FRIST
        finally:
            # Jeder Ausgang (auch Strg+C/Programmfehler) beendet den Prozessbaum, bevor jemand zurücksetzt (HM-19).
            _beenden(prozess)
            _LAEUFT.discard(prozess)
        aus.seek(0)
        roh = aus.read()
        text = _lies(roh)
    return code, text, time.monotonic() - start


def _lies(roh):
    """Ausgabe als Text: UTF-8; eine Zeile mit ungültigen Bytes behält ihre gültigen UTF-8-Folgen (HM-43),
    nur eine Zeile ganz ohne solche Folgen (reiner Ansi-Text) wird in der Zeichentafel des Systems gelesen."""
    try:
        return roh.decode("utf-8")
    except UnicodeDecodeError:
        pass
    zeilen = []
    for zeile in roh.split(b"\n"):
        try:
            zeilen.append(zeile.decode("utf-8"))
            continue
        except UnicodeDecodeError:
            pass
        ersatz = zeile.decode("utf-8", "replace")
        if any(ord(z) > 127 and z != "�" for z in ersatz):
            zeilen.append(ersatz)
        else:
            zeilen.append(zeile.decode(locale.getpreferredencoding(False), errors="replace"))
    return "\n".join(zeilen)


# pytest: keine Tests gesammelt (Exit 5) — ein leerer Bestand, kein roter.
PYTEST_KEINE_TESTS = 5
# pytest: Aufruf falsch (Exit 4), etwa ein Test-Ordner, den es nicht gibt.
PYTEST_AUFRUF_FALSCH = 4


def mit_pytest(stack):
    """Ob der Smoke-Test dieses Stacks pytest fährt: jeder außer dart, auch bash und seit Welle S92 flutter (über die
    Brücke, Kit-BL-396). Kit-BL-428 (Welle S17): Ein Produkt in Bash wird mit pytest getestet, und die Ausnahme für
    einen leeren Bestand galt nur für python."""
    return (stack or "python").lower() != "dart"


def smoke_test(wurzel, stack="python"):
    """Smoke-Test: pytest, bei dart sein eigener Testbefehl; Frist FRIST_SMOKE_S, Rückgabe
    (Code, Ausgabe, Sekunden). Seit Welle S48 (Kit-BL-502) läuft pytest in einer Wegwerf-Kopie (kopie) mit dem, was
    git kennt, wie plan und die Abnahme der Stufen: Was git ignoriert, etwa eine Datei, die das Programm beim
    Ausprobieren im Projektordner anlegt, sieht die Suite des T.E.A.M. nicht. Im Feld legte die Handabnahme so eine
    Datei an, zwei alte Tests lasen sie mit, und bau hielt vor der ersten Stufe an, wo plan den Bestand grün fand.
    dart läuft weiter in der Wurzel: Seine Tests brauchen, was pub get dort anlegt. Die Brücke zu Flutter hat dafür
    ihre eigene Werkstatt (Welle S92, Kit-BL-396)."""
    if stack.lower() == "dart":
        return pruefe(wurzel, ["dart", "test", "--reporter", "json"], FRIST_SMOKE_S, rein=False)
    befehl = [sys.executable, "-m", "pytest", "-q", kitpfade.testordner()]
    with kopie(wurzel) as ort:
        (ort / kitpfade.testordner()).mkdir(parents=True, exist_ok=True)  # ohne Tests Exit 5, wie in der Wurzel
        return pruefe(ort, befehl, FRIST_SMOKE_S, rein=False)


def verdichte(text):
    """Komprimiert wiederholte Zeilenblöcke in der Ausgabe."""
    zeilen = text.split("\n")
    ergebnis = []
    i = 0
    while i < len(zeilen):
        best_n = 0
        best_k = 0
        best_covers = 0
        for n in range(1, VERDICHTEN_ZEILEN + 1):
            if i + n > len(zeilen):
                break
            block = zeilen[i:i + n]
            k = 1
            while i + k * n <= len(zeilen) and zeilen[i + k * n:i + (k + 1) * n] == block:
                k += 1
            if k < VERDICHTEN_AB:
                continue
            covers = n * k
            if covers > best_covers or (covers == best_covers and n < best_n):
                best_n = n
                best_k = k
                best_covers = covers
        if best_n > 0:
            ergebnis.extend(zeilen[i:i + best_n])
            if best_n == 1:
                vermerk = f"[… die Zeile davor wiederholt sich noch {best_k - 1}-mal]"
            else:
                vermerk = f"[… die {best_n} Zeilen davor wiederholen sich noch {best_k - 1}-mal]"
            if zeilen[i + best_n - 1].endswith("\r"):
                vermerk += "\r"
            ergebnis.append(vermerk)
            i += best_n * best_k
        else:
            ergebnis.append(zeilen[i])
            i += 1
    return "\n".join(ergebnis)


_ORT = re.compile(r"^(\S.*?):\d+: in \S+\s*$", re.M)


def _ordner_muster():
    """Produktivcode- und Test-Ordner als Alternativen eines Musters (Vorgabe src|tests)."""
    return "|".join(re.escape(o) for o in (kitpfade.produktivcode(), kitpfade.testordner()))
PRUEFUNG = ("assert", "AssertionError", "Failed:")
# Welle S76b (Kit-BL-575): In einem Projekt in JavaScript ruft ein Test den Code über die Brücke zu Node; was dort
# hochkommt, warf meist der Code: JsFehler (eine Ausnahme des Codes), ein Abbruch von Node (etwa der Speicher voll)
# oder die Frist der Brücke (der Code hängt). Nur wenn die Brücke den Aufruf des Tests selbst ablehnt, liegt es am Test:
# ein Modul oder ein Export, den es nicht gibt, ein Element der Seite, das fehlt, ein Argument, das kein JSON ist, oder
# Node fehlt ganz. Im ersten Frank-Fix in `Feld M` brach Node mit vollem Speicher ab, statt einen RangeError zu werfen
# (genau der Fehler des Funds), und die Werkbank nannte den Test „scheitert an sich selbst“.
BRUECKE_JS = "jsbruecke.py"
# Welle S90 (Kit-BL-630): ebenso die Brücke zu PHP. Bis dahin zählte dort jeder Absturz im Code als „scheitert an sich
# selbst“: Ein Reproducer, der ihn zeigte, galt nicht als rot, und ein Fund über einen Absturz kam nur zustande, wenn der
# Test ihn an einer Funktion statt an der Seite prüfte. Der Test der Absturzprobe (Kit-BL-627) fiel darauf herein.
BRUECKE_PHP = "phpbruecke.py"
BRUECKE_FLUTTER = "flutterbruecke.py"  # Welle S92 (Kit-BL-396): ebenso die Brücke zu Flutter
BRUECKE_PWSH = "pwshbruecke.py"  # Welle S110 (Kit-BL-387): ebenso die Brücke zu PowerShell
_AUS_DEM_CODE = ("jsbruecke.JsFehler:", "JsFehler:", "RuntimeError: die Brücke zu Node scheiterte",
                 "subprocess.TimeoutExpired:", "TimeoutExpired:", "phpbruecke.PhpFehler:", "PhpFehler:",
                 "RuntimeError: die Brücke zu PHP scheiterte", "flutterbruecke.DartFehler:", "DartFehler:",
                 "RuntimeError: die Brücke zu Flutter scheiterte", "pwshbruecke.PwshFehler:", "PwshFehler:",
                 "RuntimeError: die Brücke zu PowerShell scheiterte")
# Was die Brücke als JsFehler meldet, obwohl der Aufruf des Tests nicht passt. Ein Argument, das kein JSON ist, oder
# ein Node, das fehlt, kommen ohne Präfix aus _AUS_DEM_CODE und bleiben so ohnehin beim Test.
_AM_TEST = re.compile(r"exportiert \S+ nicht|kein Element zu |Cannot find module|ERR_MODULE_NOT_FOUND|"
                      r"BadFunctionCallException: Die Funktion |Die Brücke hat keine Datenbank|"
                      r"Der Test gab kein db= mit|php ist nicht im PATH|"
                      r"die Pakete aus pubspec\.yaml sind nicht da|pubspec\.yaml fehlt im Projekt|"
                      r"FunktionFehlt: |pwsh ist nicht im PATH")


def aus_dem_code(nachricht):
    """Ob eine Meldung, die in der Brücke zu Node, zu PHP, zu Flutter oder zu PowerShell hochkam, vom Code kommt (Welle
    S76b, Kit-BL-575; Welle S90, Kit-BL-630; Welle S92, Kit-BL-396; Welle S110, Kit-BL-387), nicht vom Test."""
    kopf = (nachricht.strip().splitlines() or [""])[0]
    return kopf.startswith(_AUS_DEM_CODE) and not _AM_TEST.search(kopf)


def an_sich_selbst(text, nachricht, ziele, wurzel=None):
    """Scheitert ein Test an sich selbst (K22)? Es zählt die innerste Stelle im Projekt; Stellen in Bibliotheken
    zählen nicht (K30, Entscheid des Owners Nr. 4): Mit wurzel ist das jeder Ort darunter, ohne wurzel jeder mit
    dem Produktivcode- oder dem Test-Ordner im Pfad (TEAM_PRODUKTIVCODE, TEAM_TEST_ORDNER; Vorgabe src/ und
    tests/). Liegt sie in einer Ziel-Datei oder einem Hilfsmodul unter dem Test-Ordner, scheitert der Test an
    sich selbst, auch an einer Bibliotheksfunktion, die er selbst aufruft; im Produktivcode oder in einer fremden
    Testdatei nicht. Die Brücken zu Node (BRUECKE_JS), zu PHP (BRUECKE_PHP), zu Flutter (BRUECKE_FLUTTER) und zu
    PowerShell (BRUECKE_PWSH) zählen für das, was vom Code kommt (aus_dem_code), wie der Produktivcode (Welle S76b,
    Kit-BL-575; Welle S90, Kit-BL-630).
    Die Meldung einer Prüfung (assert, AssertionError, Failed:) ist nie an sich selbst."""
    if nachricht.lstrip().startswith(PRUEFUNG):
        return False
    ziele_posix = {Path(p).as_posix() for p in ziele}
    basis = Path(wurzel).resolve().as_posix() + "/" if wurzel is not None else None
    for ort in reversed(_ORT.findall(text.replace("\r\n", "\n"))):
        innen = ort.replace("\\", "/")
        if any(innen == z or innen.endswith("/" + z) for z in ziele_posix):
            return True
        if basis is None:
            m = re.search(rf"(?:^|/)((?:{_ordner_muster()})/.*)$", innen)
            if not m:
                continue
            innen = m.group(1)
        elif innen.startswith(basis):
            innen = innen[len(basis):]
        elif innen.startswith(("/", "../")) or re.match(r"[A-Za-z]:/", innen):
            continue
        else:
            m = re.search(rf"(?:^|/)((?:{_ordner_muster()})/.*)$", innen)
            if m:
                innen = m.group(1)
        if kitpfade.unter(innen, kitpfade.testordner()):
            name = innen.rsplit("/", 1)[-1]
            if name in (BRUECKE_JS, BRUECKE_PHP, BRUECKE_FLUTTER, BRUECKE_PWSH) and aus_dem_code(nachricht):
                return False
            return not name.startswith("test_")
        return False
    return False


@functools.cache
def _liegengeblieben():
    """Welle S98 (Kit-BL-697): räumt einmal je Lauf die eigenen Ordner im Temp-Ordner weg, die ein hart beendeter Lauf
    (SIGKILL, Stromausfall) liegen ließ, wenn sie älter als ein Tag sind. Auf dieser Maschine lagen 40 davon, und /tmp
    ist unter Linux oft Arbeitsspeicher."""
    grenze = time.time() - 86400
    for name in ("kopie", "stand", "doppel", "probe"):
        for ort in Path(tempfile.gettempdir()).glob(f"werkbank-{name}-*"):
            with contextlib.suppress(OSError):
                if ort.is_dir() and not ort.is_symlink() and ort.stat().st_mtime < grenze:
                    shutil.rmtree(ort, ignore_errors=True)


@contextlib.contextmanager
def kopie(wurzel):
    """Wegwerf-Kopie des Arbeitsbaums (K30): ein neuer Ordner unter dem Temp-Ordner des Systems mit jeder Datei,
    die git ls-files nennt (versioniert oder neu und nicht ignoriert) und die im Arbeitsbaum liegt, ohne .git;
    ist wurzel kein Git-Repo, jede Datei darunter außer unter .git; eine im Arbeitsbaum gelöschte Datei fehlt
    auch in der Kopie. Ein altes Projekt, das `legacy holen` hergeholt hat, kommt nicht mit (Welle S120, Kit-BL-763):
    So hängt auch kein Test daran. Liefert den Ordner; nach dem with-Block ist er weg, auch bei Fehler und Strg+C."""
    wurzel = Path(wurzel)
    _liegengeblieben()
    ziel = Path(tempfile.mkdtemp(prefix="werkbank-kopie-"))
    try:
        if ist_wurzel(wurzel):
            pfade = git(wurzel, "ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0")
        else:
            pfade = [p.relative_to(wurzel).as_posix() for p in wurzel.rglob("*")
                     if ".git" not in p.relative_to(wurzel).parts]
        if kitpfade.altes_projekt(wurzel):
            pfade = [p for p in pfade if not kitpfade.unter(p, kitpfade.LEGACY)]
        for pfad in pfade:
            quelle = wurzel / pfad
            if pfad and quelle.is_file():
                (ziel / pfad).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(quelle, ziel / pfad)
        yield ziel
    finally:
        shutil.rmtree(ziel, ignore_errors=True)


def abnahme(wurzel, ziele, frist_s=FRIST_SMOKE_S, stack="python"):
    """pytest auf den Zielen in einer Wegwerf-Kopie des Arbeitsbaums (kopie, K30): Ein Test, den ein Modell schrieb,
    ändert so nichts im Repo. Liefert Code, Ausgabe, die Zahlen aus dem JUnit-Bericht, unter an_sich je Test, der an
    sich selbst scheitert, eine Zeile name: Meldung (K22), und unter dauer je Test seine Sekunden (Welle S117,
    Kit-BL-751). Bei dart: Smoke-Befehl mit Zielen in der
    Wurzel, Zahlen aus der JSON-Ausgabe, an_sich leer, sammelfehler True, wenn eine Testdatei nicht lädt (testDone
    mit result error zu einem testStart, dessen name mit „loading " beginnt)."""
    if stack.lower() == "dart":
        code, text, _ = pruefe(wurzel, ["dart", "test", "--reporter", "json", *ziele], frist_s, rein=False)
        zahlen = _zähl_json(text)
        ladet = {}
        for zeile in text.splitlines():
            zeile = zeile.strip()
            if not zeile:
                continue
            try:
                stueck = json.loads(zeile)
            except ValueError:
                continue
            if isinstance(stueck, dict) and stueck.get("type") == "testStart":
                test = stueck.get("test")
                if isinstance(test, dict) and test.get("name", "").startswith("loading "):
                    ladet[test.get("id")] = True
        sammelfehler = False
        for zeile in text.splitlines():
            zeile = zeile.strip()
            if not zeile:
                continue
            try:
                stueck = json.loads(zeile)
            except ValueError:
                continue
            if isinstance(stueck, dict) and stueck.get("type") == "testDone" and stueck.get("result") == "error":
                if stueck.get("testID") in ladet:
                    sammelfehler = True
                    break
        return {"code": code, "ausgabe": verdichte(text), "sammelfehler": sammelfehler, **zahlen, "an_sich": [],
                "dauer": {}}
    with tempfile.TemporaryDirectory() as tmp, kopie(wurzel) as ort:
        bericht = Path(tmp) / "bericht.xml"
        code, text, _ = pruefe(
            ort, [sys.executable, "-m", "pytest", "-q", "--color=no", "--tb=short", f"--junitxml={bericht}", *ziele],
            frist_s)
        zahlen = {"gesammelt": 0, "bestanden": 0, "gescheitert": 0, "fehler": 0, "uebersprungen": 0}
        an_sich, dauer = [], {}
        if bericht.is_file():
            for fall in ET.parse(bericht).getroot().iter("testcase"):
                zahlen["gesammelt"] += 1
                dauer[fall.get("name")] = float(fall.get("time") or 0)
                kinder = {k.tag for k in fall}
                if "failure" in kinder:
                    zahlen["gescheitert"] += 1
                    fehlschlag = fall.find("failure")
                    nachricht = fehlschlag.get("message") or ""
                    if an_sich_selbst(fehlschlag.text or "", nachricht, ziele, ort):
                        meldung = (nachricht.splitlines() or [""])[0]
                        an_sich.append(f"{fall.get('name')}: {meldung}")
                elif "error" in kinder:
                    zahlen["fehler"] += 1
                elif "skipped" in kinder:
                    zahlen["uebersprungen"] += 1
                else:
                    zahlen["bestanden"] += 1
    # Unter xdist meldet pytest einen Sammelfehler mit Code 1 statt 2 (HM-59): am Text erkennen.
    sammelfehler = code == 2 or bool(re.search(r"^ERROR\s+\S+\.py\s+-|ERROR collecting", text, re.M))
    return {"code": code, "ausgabe": verdichte(text), "sammelfehler": sammelfehler, **zahlen, "an_sich": an_sich,
            "dauer": dauer}


def _art(nachricht):
    """Die Art einer Meldung aus dem JUnit-Bericht: der Name der Ausnahme vor dem ersten Doppelpunkt, assert …
    als AssertionError (Welle S73)."""
    nachricht = nachricht.strip()
    if nachricht.startswith("assert"):
        return "AssertionError"
    kopf = nachricht.split(":", 1)[0].strip()
    return kopf if re.fullmatch(r"[A-Za-z_][\w.]*", kopf) else (kopf.split() or [""])[0]


def faelle_am_stand(wurzel, commit, dateien, frist_s=FRIST_SMOKE_S):
    """pytest am Stand commit (Welle S73, Kit-BL-573): eine Kopie aus git archive, darin dateien ({Pfad: Bytes}),
    pytest auf diesen Pfaden; das Projekt bleibt unberührt. Liefert die Schlüssel von abnahme, die frank._urteil liest
    (code, ausgabe, sammelfehler, gescheitert, fehler, an_sich), und unter rot je gescheiterten Fall die Art seiner
    Meldung (_art) und ob sie eine Prüfung ist (PRUEFUNG), als {Fall: (Art, Prüfung)}. None, wenn sich der Stand nicht
    holen lässt."""
    import io
    import tarfile
    archiv = subprocess.run(["git", "-C", str(wurzel), "archive", "--format=tar", commit], capture_output=True,
                            check=False)
    if archiv.returncode != 0:
        return None
    ort = Path(tempfile.mkdtemp(prefix="werkbank-stand-"))
    try:
        with tarfile.open(fileobj=io.BytesIO(archiv.stdout)) as tar:
            if hasattr(tarfile, "data_filter"):
                tar.extractall(ort, filter="data")
            else:  # Python ohne Filter (vor 3.11.4): das Archiv kommt aus dem eigenen Repo
                tar.extractall(ort)
        for pfad, inhalt in dateien.items():
            (ort / pfad).parent.mkdir(parents=True, exist_ok=True)
            (ort / pfad).write_bytes(inhalt)
        with tempfile.TemporaryDirectory() as tmp:
            bericht = Path(tmp) / "bericht.xml"
            code, text, _ = pruefe(ort, [sys.executable, "-m", "pytest", "-q", "--color=no", "--tb=short",
                                         "-p", "no:cacheprovider", f"--junitxml={bericht}", *dateien], frist_s)
            rot, an_sich, fehler = {}, [], 0
            if bericht.is_file():
                for fall in ET.parse(bericht).getroot().iter("testcase"):
                    fehlschlag = fall.find("failure")
                    if fehlschlag is not None:
                        nachricht = fehlschlag.get("message") or ""
                        rot[fall.get("name")] = (_art(nachricht), nachricht.lstrip().startswith(PRUEFUNG))
                        if an_sich_selbst(fehlschlag.text or "", nachricht, list(dateien), ort):
                            an_sich.append(f"{fall.get('name')}: {(nachricht.splitlines() or [''])[0]}")
                    elif fall.find("error") is not None:
                        fehler += 1
        sammelfehler = code == 2 or bool(re.search(r"^ERROR\s+\S+\.py\s+-|ERROR collecting", text, re.MULTILINE))
        return {"code": code, "ausgabe": verdichte(text), "sammelfehler": sammelfehler, "gescheitert": len(rot),
                "fehler": fehler, "an_sich": an_sich, "rot": rot}
    finally:
        shutil.rmtree(ort, ignore_errors=True)


def index_zuruecksetzen(wurzel, pfade):
    """Nimmt die genannten Pfade aus dem Index; die Arbeitskopie bleibt."""
    if pfade:
        git(wurzel, "reset", "-q", "--", *[str(p) for p in pfade])


def committe(wurzel, pfade, nachricht):
    """Ein Commit nur mit den genannten Pfaden; liefert den Hash. Bei Fehler bleibt kein Index zurück."""
    pfade = [str(p) for p in pfade]
    try:
        git(wurzel, "add", "--", *pfade, frist_s=FRIST_GIT_S)
        git(wurzel, "commit", "-m", nachricht, "--", *pfade, frist_s=FRIST_GIT_S)
    except BausteinFehler:
        index_zuruecksetzen(wurzel, pfade)
        raise
    return git(wurzel, "rev-parse", "HEAD").strip()


def zustand(wurzel):
    """`HEAD` und Status der Wurzel; ist sie kein Repo, None."""
    if not ist_wurzel(wurzel):
        return None
    try:
        kopf = git(wurzel, "rev-parse", "HEAD").strip()
    except BausteinFehler:
        kopf = ""
    return kopf, unsauber(wurzel)


def abweichung(vorher, nachher):
    """Was sich zwischen zwei Zuständen geändert hat, als Text; leer wenn gleich."""
    if vorher is None or nachher is None:
        return ""
    teile = []
    if vorher[0] != nachher[0]:
        teile.append(f"HEAD {vorher[0][:10] or '-'} -> {nachher[0][:10] or '-'}")
    neu = sorted(set(nachher[1]) - set(vorher[1]))
    weg = sorted(set(vorher[1]) - set(nachher[1]))
    if neu:
        teile.append("neu im Status: " + "; ".join(neu))
    if weg:
        teile.append("weg aus dem Status: " + "; ".join(weg))
    return " | ".join(teile)


def _zähl_json(text):
    """JSON-Zeilen einer Testausgabe von dart test: testDone-Ereignisse ohne hidden (oder hidden=false)
    zählen, in gesammelt, bestanden, gescheitert, fehler, uebersprungen aufteilen."""
    zahlen = {"gesammelt": 0, "bestanden": 0, "gescheitert": 0, "fehler": 0, "uebersprungen": 0}
    for zeile in text.splitlines():
        zeile = zeile.strip()
        if not zeile:
            continue
        try:
            stueck = json.loads(zeile)
        except ValueError:
            continue
        if not isinstance(stueck, dict) or (stueck.get("type") != "testDone" and stueck.get("event") != "testDone"):
            continue
        if stueck.get("hidden"):
            continue
        zahlen["gesammelt"] += 1
        if stueck.get("skipped"):
            zahlen["uebersprungen"] += 1
        elif stueck.get("result") == "failure":
            zahlen["gescheitert"] += 1
        elif stueck.get("result") == "error":
            zahlen["fehler"] += 1
        else:
            zahlen["bestanden"] += 1
    return zahlen
