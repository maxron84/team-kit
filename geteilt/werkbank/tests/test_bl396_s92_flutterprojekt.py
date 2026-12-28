"""Skizze H, Welle S92 (Kit-BL-396): das Gerüst eines Projekts in Flutter (flutterprojekt.py).

DER ANLASS
    Der Owner am 2026-12-27, zum nächsten Feldprojekt: „… Training des Teamkits nimmst du selbständig vor, soweit ich
    weiß kommen Dart und Flutter dran.“ Eine App in Flutter startet nur mit pubspec.yaml, android/, web/ und lib; von
    Hand legt das flutter create an, auf Englisch und mit einer Beispiel-App. Das Kit legt es selbst an, und ein Update
    darf nichts davon überschreiben: Der Mensch und das T.E.A.M. ändern die Dateien später.

WAS HIER GEPRUEFT WIRD
    (1) Aus jedem Ordnernamen wird ein Paketname, den Dart nimmt, und ein Name für den Menschen.
    (2) Mit einer Attrappe für flutter: was entsteht, mit den Fassungen aus der Vorlage, ohne Pfade der Maschine.
    (3) Ein zweiter Aufruf ändert nichts und ruft Flutter nicht auf; was schon da ist, bleibt Zeichen für Zeichen.
    (4) Jede Lage, die den Menschen braucht, nennt genau einen Schritt: Flutter fehlt oder ist zu alt, das Netz fehlt,
        Windows erlaubt den Verweis nicht. Danach macht der nächste Aufruf weiter.
    (5) Mit echtem Flutter: Das Gerüst besteht den Prüfer von Dart, ein Fund steht einmal da, mit seinem Ort in src/,
        und die Brücke bedient darin eine App. Ohne Flutter und seine Pakete setzt das aus.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

import flutterprojekt

MODUL = Path(flutterprojekt.__file__).resolve()
BRUECKE = MODUL.parent / "flutter"
nur_posix = pytest.mark.skipif(os.name == "nt", reason="die Attrappe für flutter ist ein Skript mit #!")

# Das Manifest der Fassung zum Ausprobieren, wie Flutter 3.50 es anlegt
PROBE_MANIFEST = """\
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <!-- The INTERNET permission is required for development. Specifically,
         the Flutter tool needs it to communicate with the running application
         to allow setting breakpoints, to provide hot reload, etc.
    -->
    <uses-permission android:name="android.permission.INTERNET"/>
</manifest>
"""
ATTRAPPE = r'''#!@PYTHON@
import json, os, sys
from pathlib import Path
ORT = Path(@ORT@)
lage = (ORT / "lage").read_text().split() if (ORT / "lage").is_file() else []
worte = [a for a in sys.argv[1:] if a != "--no-version-check"]
with open(ORT / "aufrufe", "a") as f:
    f.write(json.dumps(worte) + "\n")
def lege(pfad, text):
    pfad = Path("vorlage") / pfad
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(text)
if worte == ["--version", "--machine"]:
    print(json.dumps({"frameworkVersion": "3.50.0", "flutterRoot": str(ORT / "sdk")}))
elif worte[0] == "create":
    paket = worte[worte.index("--project-name") + 1]
    pakete = "  flutter:\n    sdk: flutter\n" + ("" if "alt" in lage else "  material_ui: ^1.7.0\n")
    lege("pubspec.yaml", f"name: {paket}\nenvironment:\n  sdk: ^3.99.0\ndependencies:\n{pakete}")
    lege("android/app/src/main/AndroidManifest.xml",
         f'<manifest><application android:label="{paket}"></application></manifest>')
    lege("android/app/src/debug/AndroidManifest.xml", @PROBE_MANIFEST@)
    lege("android/build.gradle.kts", "// gradle\n")
    for weg in ("local.properties", "gradlew", "gradlew.bat", f"{paket}_android.iml",
                "gradle/wrapper/gradle-wrapper.jar"):
        lege(f"android/{weg}", "sdk.dir=/ein/pfad/der/maschine\n")
    lege("web/index.html", f'<html>\n<meta name="apple-mobile-web-app-title" content="{paket}">\n'
         f"<title>{paket}</title>\n</html>")
    lege("web/manifest.json", json.dumps({"name": paket, "short_name": paket, "start_url": "."}))
    lege("lib/main.dart", "void main() {}\n")
elif worte[:2] == ["pub", "get"]:
    if "netz" in lage or ("speicher" in lage and "--offline" in worte):
        sys.exit("Failed host lookup: 'pub.dev'")
    Path("pubspec.lock").write_text("packages:\n")
'''


class Attrappe:
    """Ein flutter zum Wegwerfen: es legt an, was flutter create anlegt, und schreibt jeden Aufruf auf."""

    def __init__(self, ort):
        self.ort, self.bin = ort, ort / "bin"
        self.bin.mkdir(parents=True)
        schriften = ort / "sdk/bin/cache/artifacts/material_fonts"
        schriften.mkdir(parents=True)
        for name in (*flutterprojekt.SCHRIFTEN, flutterprojekt.LIZENZ):
            (schriften / name).write_text(f"Inhalt von {name}\n")
        programm = self.bin / "flutter"
        programm.write_text(ATTRAPPE.replace("@PYTHON@", sys.executable).replace("@ORT@", repr(str(ort)))
                            .replace("@PROBE_MANIFEST@", repr(PROBE_MANIFEST)))
        programm.chmod(0o755)

    def lage(self, *worte):
        (self.ort / "lage").write_text(" ".join(worte))

    def aufrufe(self):
        datei = self.ort / "aufrufe"
        return [json.loads(z) for z in datei.read_text().splitlines()] if datei.is_file() else []


@pytest.fixture
def flutter(tmp_path, monkeypatch):
    attrappe = Attrappe(tmp_path / "attrappe")
    monkeypatch.setenv("PATH", str(attrappe.bin))
    monkeypatch.setenv("HOME", str(tmp_path / "heim"))
    return attrappe


def _anlegen(ordner, **mehr):
    ordner.mkdir(parents=True, exist_ok=True)
    zeilen = []
    return flutterprojekt.anlegen(ordner, ausgabe=zeilen.append, **mehr), zeilen


def _stand(ordner):
    """Jede Datei und jeder Verweis mit Inhalt und Zeit."""
    raus = {}
    for d, unter, dateien in os.walk(ordner):
        for name in dateien + [u for u in unter if (Path(d) / u).is_symlink()]:
            p = Path(d) / name
            raus[p.relative_to(ordner).as_posix()] = (
                os.readlink(p) if p.is_symlink() else p.read_bytes(), p.lstat().st_mtime_ns)
    return raus


# --- (1) Namen -------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("ordner, paket, titel", [
    ("meinprojekt", "meinprojekt", "Meinprojekt"),
    ("todo-liste", "todo_liste", "Todo-Liste"),
    ("Meine_Übungen", "meine_uebungen", "Meine Übungen"),
    ("Straße 7", "strasse_7", "Straße 7"),
    ("3-gewinnt", "app_3_gewinnt", "3-Gewinnt"),
    ("class", "app_class", "Class"),
    ("flutter", "app_flutter", "Flutter"),
    ("shared_preferences", "app_shared_preferences", "Shared Preferences"),
    ("...", "app", "..."),
])
def test_aus_dem_ordner_werden_ein_paketname_und_ein_name_fuer_den_menschen(ordner, paket, titel):
    assert flutterprojekt.paketname(ordner) == paket
    assert re.fullmatch(r"[a-z][a-z0-9_]*", paket) and paket not in flutterprojekt.VERGEBEN
    assert flutterprojekt.anzeigename(ordner) == titel


# --- (2) Was entsteht ------------------------------------------------------------------------------------------------

@nur_posix
def test_was_entsteht(flutter, tmp_path):
    ordner = tmp_path / "todo-liste"
    gut, zeilen = _anlegen(ordner)
    assert gut, zeilen
    assert flutterprojekt.fehlt(ordner) == []
    pubspec = (ordner / "pubspec.yaml").read_text(encoding="utf-8")
    assert re.search(r"(?m)^name: todo_liste$", pubspec) and 'description: "Todo-Liste, eine App in Flutter"' in pubspec
    # die Fassungen stehen in der Vorlage des installierten Flutter, nie im Kit
    assert "  sdk: ^3.99.0\n" in pubspec and "  material_ui: ^1.7.0\n" in pubspec
    assert "  shared_preferences: ^2.5.0\n" in pubspec and "uses-material-design: true" in pubspec
    assert os.readlink(ordner / "lib") == "src" and (ordner / "src").is_dir() and not any((ordner / "src").iterdir())
    assert 'android:label="Todo-Liste"' in (ordner / "android/app/src/main/AndroidManifest.xml").read_text()
    seite = (ordner / "web/index.html").read_text(encoding="utf-8")
    assert '<html lang="de">' in seite and "<title>Todo-Liste</title>" in seite and 'content="Todo-Liste"' in seite
    manifest = json.loads((ordner / "web/manifest.json").read_text(encoding="utf-8"))
    assert manifest == {"name": "Todo-Liste", "short_name": "Todo-Liste", "start_url": ".", "lang": "de"}
    assert (ordner / "pubspec.lock").is_file() and not (ordner / "vorlage").exists()
    assert "/.dart_tool/" in (ordner / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert all(z.startswith("  ✓ ") for z in zeilen) and len(zeilen) == 8


@nur_posix
def test_nichts_von_dieser_maschine_kommt_mit(flutter, tmp_path):
    ordner = tmp_path / "meinprojekt"
    _anlegen(ordner)
    android = {p.relative_to(ordner / "android").as_posix() for p in (ordner / "android").rglob("*") if p.is_file()}
    assert android == {"app/src/main/AndroidManifest.xml", "app/src/debug/AndroidManifest.xml", "build.gradle.kts"}
    for datei in (p for p in ordner.rglob("*") if p.is_file() and not p.is_symlink()):
        assert str(tmp_path) not in datei.read_text(encoding="utf-8", errors="replace"), datei
    assert not [p for p in ordner.iterdir() if p.name.endswith(".neu")]


@nur_posix
def test_die_schrift_liegt_bei_sonst_holt_der_browser_sie_von_google(flutter, tmp_path):
    ordner = tmp_path / "meinprojekt"
    _anlegen(ordner)
    assert {p.name for p in (ordner / "fonts").iterdir()} == {*flutterprojekt.SCHRIFTEN, flutterprojekt.LIZENZ}
    pubspec = (ordner / "pubspec.yaml").read_text(encoding="utf-8")
    assert "    - family: Roboto\n" in pubspec
    for name, staerke in flutterprojekt.SCHRIFTEN.items():
        assert f"        - asset: fonts/{name}\n          weight: {staerke}\n" in pubspec
    (ordner / "fonts/Roboto-Bold.ttf").unlink()
    assert flutterprojekt.fehlt(ordner) == ["fonts"]
    assert _anlegen(ordner)[0] and (ordner / "fonts/Roboto-Bold.ttf").is_file()
    # ein Flutter ohne die Schriften: das Projekt entsteht trotzdem, ohne den Teil
    shutil.rmtree(flutter.ort / "sdk")
    ohne = tmp_path / "ohne"
    assert _anlegen(ohne)[0] and "fonts" not in (ohne / "pubspec.yaml").read_text(encoding="utf-8")


@nur_posix
def test_ein_name_mit_sonderzeichen_zerlegt_keine_datei(flutter, tmp_path):
    ordner = tmp_path / "meinprojekt"
    assert _anlegen(ordner, name='Kunz & "Co" <1>')[0]
    assert 'android:label=\'Kunz &amp; "Co" &lt;1&gt;\'' in (
        ordner / "android/app/src/main/AndroidManifest.xml").read_text()
    assert "<title>Kunz &amp; \"Co\" &lt;1&gt;</title>" in (ordner / "web/index.html").read_text()
    assert json.loads((ordner / "web/manifest.json").read_text())["name"] == 'Kunz & "Co" <1>'
    zeile = re.search(r"(?m)^description: (.*)$", (ordner / "pubspec.yaml").read_text()).group(1)
    assert json.loads(zeile) == 'Kunz & "Co" <1>, eine App in Flutter'


# --- (3) Nie überschreiben -------------------------------------------------------------------------------------------

@nur_posix
def test_ein_zweiter_aufruf_aendert_nichts_und_ruft_flutter_nicht(flutter, tmp_path):
    ordner = tmp_path / "meinprojekt"
    _anlegen(ordner)
    vorher, aufrufe = _stand(ordner), len(flutter.aufrufe())
    gut, zeilen = _anlegen(ordner)
    assert gut and zeilen == ["  ✓ Das Gerüst der App ist vollständig."]
    assert _stand(ordner) == vorher and len(flutter.aufrufe()) == aufrufe


@nur_posix
def test_was_da_ist_bleibt_zeichen_fuer_zeichen(flutter, tmp_path):
    ordner = tmp_path / "meinprojekt"
    (ordner / "web").mkdir(parents=True)
    (ordner / "web/index.html").write_text("meine Seite")
    (ordner / "pubspec.yaml").write_text("name: anders\n# von Hand\n")
    (ordner / ".gitignore").write_text("/notizen/\n/build/")
    (ordner / "lib").mkdir()
    (ordner / "lib/eigenes.dart").write_text("// meins\n")
    vorher = _stand(ordner)
    gut, zeilen = _anlegen(ordner)
    assert gut, zeilen
    nachher = _stand(ordner)
    del vorher[".gitignore"]
    assert {p: nachher.get(p) for p in vorher} == vorher
    assert (ordner / ".gitignore").read_text(encoding="utf-8").startswith("/notizen/\n/build/\n\n# Flutter")
    assert (ordner / ".gitignore").read_text(encoding="utf-8").count("build/") == 1
    # android/ bekommt den Namen, den das Projekt schon hat, nicht den des Ordners
    anlage = next(a for a in flutter.aufrufe() if a[0] == "create")
    assert anlage[anlage.index("--project-name") + 1] == "anders"


@nur_posix
def test_als_befehl(flutter, tmp_path):
    ordner = tmp_path / "meinprojekt"
    ordner.mkdir()

    def lauf(*argumente):
        return subprocess.run([sys.executable, "-B", str(MODUL), *argumente], cwd=ordner, capture_output=True,
                              text=True, check=False, timeout=60)
    erst = lauf()
    assert erst.returncode == 0 and "pubspec.yaml: die App heißt „Meinprojekt“" in erst.stdout, erst.stderr
    assert lauf(str(ordner)).stdout == "  ✓ Das Gerüst der App ist vollständig.\n"
    assert lauf("gibtsnicht").returncode == 1 and lauf("a", "b").returncode == 1
    (ordner / "pubspec.lock").unlink()
    flutter.lage("netz")
    assert lauf().returncode == 1  # ein Schritt für den Menschen ist offen


# --- (4) Ein Schritt für den Menschen --------------------------------------------------------------------------------

def test_ohne_flutter(tmp_path, monkeypatch):
    monkeypatch.setenv("PATH", str(tmp_path / "leer"))
    monkeypatch.setenv("HOME", str(tmp_path / "heim"))
    monkeypatch.setattr(flutterprojekt, "ORTE", ("~/develop/flutter",))
    gut, zeilen = _anlegen(tmp_path / "meinprojekt")
    assert not gut and zeilen[-1].startswith("  ! Flutter fehlt.") and "docs.flutter.dev" in zeilen[-1]
    if os.name == "nt":
        return
    # Flutter ist ausgepackt, nur das Terminal kennt es nicht: die eine Zeile dafür
    programm = tmp_path / "heim/develop/flutter/bin/flutter"
    programm.parent.mkdir(parents=True)
    programm.write_text("#!/bin/sh\nexit 0\n")
    programm.chmod(0o755)
    satz = flutterprojekt.flutter_fehlt()
    befehl = next(z.strip() for z in satz.splitlines() if ">>" in z)
    assert "`" not in befehl and befehl.endswith('; echo "Exit $?"')
    lauf = subprocess.run(["/bin/bash", "-c", befehl], env={"HOME": str(tmp_path / "heim"), "PATH": "/usr/bin:/bin"},
                          capture_output=True, text=True, check=False)
    assert lauf.stdout == "Exit 0\n"
    neu = subprocess.run(["/bin/bash", "-c", '. "$HOME/.bashrc"; command -v flutter'], capture_output=True, text=True,
                         env={"HOME": str(tmp_path / "heim"), "PATH": "/usr/bin:/bin"}, check=False)
    assert neu.stdout.strip() == str(programm)


@nur_posix
def test_die_pakete_kommen_erst_aus_dem_speicher_dann_aus_dem_netz(flutter, tmp_path):
    flutter.lage("speicher")
    gut, zeilen = _anlegen(tmp_path / "meinprojekt")
    assert gut and [a for a in flutter.aufrufe() if a[0] == "pub"] == [["pub", "get", "--offline"], ["pub", "get"]]
    assert "aus dem Netz, das kann ein paar Minuten dauern" in zeilen[-2] and zeilen[-1].startswith("  ✓ pubspec.lock")


@nur_posix
def test_ohne_netz_ein_schritt_und_danach_geht_es_weiter(flutter, tmp_path):
    ordner = tmp_path / "meinprojekt"
    flutter.lage("netz")
    gut, zeilen = _anlegen(ordner)
    offen = [z for z in zeilen if z.startswith("  ! ")]
    assert not gut and len(offen) == 1 and "Verbindung" in offen[0] and flutterprojekt.BEFEHL in offen[0]
    assert flutterprojekt.fehlt(ordner) == ["pubspec.lock"]
    vorher = _stand(ordner)
    flutter.lage()
    assert _anlegen(ordner) == (True, ["  ✓ pubspec.lock: die Pakete der App sind da"])
    assert {k: v for k, v in _stand(ordner).items() if k != "pubspec.lock"} == vorher


@nur_posix
def test_ein_zu_altes_flutter(flutter, tmp_path):
    flutter.lage("alt")
    gut, zeilen = _anlegen(tmp_path / "meinprojekt")
    assert not gut and "flutter upgrade" in zeilen[-1]
    assert not (tmp_path / "meinprojekt/pubspec.yaml").exists()


@nur_posix
def test_windows_ohne_das_recht_auf_verweise(flutter, tmp_path, monkeypatch):
    def verboten(*_, **__):
        raise OSError(1314, "Dem Client fehlt ein erforderliches Recht")
    monkeypatch.setattr(flutterprojekt.os, "symlink", verboten)
    ordner = tmp_path / "meinprojekt"
    gut, zeilen = _anlegen(ordner)
    assert not gut and "Entwicklermodus" in zeilen[-1]
    assert flutterprojekt.fehlt(ordner) == ["lib"]  # der Rest ist trotzdem da


# --- (5) Mit echtem Flutter ------------------------------------------------------------------------------------------

APP = """import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'logik/zaehlen.dart';

void main() => runApp(const MaterialApp(home: Zaehler()));

class Zaehler extends StatefulWidget {
  const Zaehler({super.key});

  @override
  State<Zaehler> createState() => _ZaehlerState();
}

class _ZaehlerState extends State<Zaehler> {
  int stand = 0;

  @override
  void initState() {
    super.initState();
    SharedPreferencesAsync().getInt('stand').then((wert) {
      if (mounted) setState(() => stand = wert ?? 0);
    });
  }

  void hoch() {
    setState(() => stand = weiter(stand));
    SharedPreferencesAsync().setInt('stand', stand);
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    body: Center(child: Text('Stand: $stand')),
    floatingActionButton: FloatingActionButton(onPressed: hoch, tooltip: 'Weiter', child: const Icon(Icons.add)),
  );
}
"""
TEST = """from flutterbruecke import app, rufe


def test_logik():
    assert rufe("src/logik/zaehlen.dart", "weiter", 4) == 5


def test_app():
    with app() as a:
        assert a.zeigt("Stand: 0")
        a.druecke("Weiter")
        assert a.zeigt("Stand: 1")
        a.neustart()
        assert a.zeigt("Stand: 1")
"""


@pytest.fixture(scope="module")
def echtes_projekt(tmp_path_factory):
    """Ein Gerüst mit dem Flutter der Maschine und einer kleinen App; setzt aus, wenn Flutter oder ein Paket fehlt."""
    if not shutil.which("flutter"):
        pytest.skip("Flutter fehlt")
    ordner = tmp_path_factory.mktemp("echt") / "zaehl_app"
    ordner.mkdir()
    zeilen = []
    if not flutterprojekt.anlegen(ordner, ausgabe=zeilen.append):
        pytest.skip("Die Pakete der App sind nicht da: " + zeilen[-1][:200])
    (ordner / "src/logik").mkdir()
    (ordner / "src/main.dart").write_text(APP, encoding="utf-8")
    (ordner / "src/logik/zaehlen.dart").write_text("int weiter(int stand) => stand + 1;\n", encoding="utf-8")
    return ordner


def _echt(ordner, *befehl):
    lauf = subprocess.run([shutil.which(befehl[0]), *befehl[1:]], cwd=ordner, env=flutterprojekt.umgebung(),
                          capture_output=True, text=True, timeout=300, check=False)
    return lauf.returncode, lauf.stdout + lauf.stderr


def test_echt_der_pruefer_von_dart_nennt_jeden_fund_einmal_mit_seinem_ort_in_src(echtes_projekt):
    code, text = _echt(echtes_projekt, "flutter", "--no-version-check", "analyze")
    assert code == 0, text
    kaputt = echtes_projekt / "src/logik/kaputt.dart"
    kaputt.write_text("int kaputt() => 'x';\n", encoding="utf-8")
    try:
        code, text = _echt(echtes_projekt, "flutter", "--no-version-check", "analyze")
    finally:
        kaputt.unlink()
    assert code != 0 and text.count("kaputt.dart:1:") == 1 and "src/logik/kaputt.dart:1:" in text, text


@pytest.mark.skipif(not (BRUECKE / "flutterbruecke.py").is_file(), reason="die Brücke zu Flutter fehlt")
def test_echt_die_bruecke_bedient_die_app_im_geruest(echtes_projekt):
    tests = echtes_projekt / "tests"
    tests.mkdir()
    for datei in BRUECKE.iterdir():
        if datei.is_file():
            shutil.copyfile(datei, tests / datei.name)
    (tests / "test_app.py").write_text(TEST, encoding="utf-8")
    umgebung = dict(os.environ, FLUTTERBRUECKE_ORDNER=str(Path(tempfile.gettempdir()) / "flutterbruecke-kit"))
    lauf = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"],
                          cwd=echtes_projekt, env=umgebung, capture_output=True, text=True, timeout=600, check=False)
    assert lauf.returncode == 0 and "2 passed" in lauf.stdout, lauf.stdout[-3000:] + lauf.stderr[-1000:]


def test_echt_die_vorlage_von_flutter_nimmt_die_zeile_ohne_impeller(echtes_projekt):
    """BL-680: Sieht das Manifest des installierten Flutter einmal anders aus, ist das hier rot statt am Handy."""
    text = (echtes_projekt / flutterprojekt.MANIFEST).read_text(encoding="utf-8")
    assert text.count(flutterprojekt.OHNE_IMPELLER) == 1 and "android.permission.INTERNET" in text, text
    assert flutterprojekt.fehlt(echtes_projekt) == []
    main = (echtes_projekt / "android/app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
    assert "Impeller" not in main  # die fertige App malt, wie Flutter es vorsieht


def test_echt_git_sieht_nur_was_hineingehoert(echtes_projekt):
    """Was Flutter in pub get und beim Prüfen ablegt, bleibt aus git, auch die Pfade der Maschine in android/."""
    if not shutil.which("git"):
        pytest.skip("git fehlt")
    _echt(echtes_projekt, "git", "init", "-q")
    code, text = _echt(echtes_projekt, "git", "-c", "core.quotepath=off", "status", "--porcelain", "-uall")
    pfade = {z[3:] for z in text.splitlines()}
    assert code == 0 and {"pubspec.yaml", "pubspec.lock", "lib", "web/index.html"} <= pfade
    assert not [p for p in pfade if p.startswith((".dart_tool", "build/", ".flutter")) or "local.properties" in p]
    heim = str(Path.home())
    for pfad in (p for p in pfade if (echtes_projekt / p).is_file()):
        assert heim not in (echtes_projekt / pfad).read_text(encoding="utf-8", errors="replace"), pfad
