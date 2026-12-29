"""Das Gerüst eines Projekts in Flutter (Skizze H, Wellen S92 und S94, Kit-BL-396, Kit-BL-680).

DER ANLASS
    Eine App in Flutter braucht mehr als ihren Code: pubspec.yaml mit den Paketen, android/ und web/, ohne die sie auf
    keinem Handy und in keinem Browser startet, und den Ordner lib, in dem Flutter den Code sucht. Von Hand legt das
    `flutter create` an, mit Fragen, einer Beispiel-App und Einstellungen auf Englisch. Der Owner ist Anwender, das Kit
    führt ihn: Es legt das Gerüst selbst an.

WAS ES TUT
    `python3 team/werkbank/flutterprojekt.py [Ordner]` legt an, was fehlt, und ändert nie, was da ist, bis auf eine
    Zeile in android/ (unten):

    pubspec.yaml            Name, Fassung und Pakete der App; die Fassungen nimmt es aus der Vorlage des installierten
                            Flutter, dazu shared_preferences (speichern und laden auf dem Gerät)
    analysis_options.yaml   was der Prüfer von Dart auslässt
    fonts/                  die Schrift der App (Roboto) aus dem installierten Flutter: Im Browser holte Flutter sie
                            sonst bei jedem Start von Google, und ohne Netz fehlte in der App jeder Text
    android/, web/          aus `flutter create` in einem Ordner zum Wegwerfen, mit dem Namen der App für den Menschen;
                            ohne das, was Flutter auf jeder Maschine selbst wieder anlegt
    die Zeile in android/   Seit S94 trägt es in das Manifest der Fassung zum Ausprobieren ein, dass Flutter ohne
                            Impeller malt: Ein virtuelles Handy, das ohne Grafikkarte rechnet, stürzt sonst beim ersten
                            Bild der App ganz ab (flutter/flutter#192736). Die fertige App ändert das nicht. Steht dort
                            schon etwas zu Impeller, egal was, bleibt es so (Kit-BL-680)
    lib                     ein Verweis auf src/: Der Code liegt wie in jedem Projekt des Kits unter src/, Flutter sucht
                            ihn unter lib/. src/main.dart schreibt das T.E.A.M.
    .gitignore              was die Werkzeuge von Flutter ablegen
    pubspec.lock            die genauen Fassungen der Pakete, aus `flutter pub get`: erst ohne Netz aus dem Speicher der
                            Maschine, sonst aus dem Netz

    Ein zweiter Aufruf ändert nichts und ruft Flutter nicht auf; der Installer ruft es bei jedem Update wieder auf.
    Exit 0 das Gerüst ist vollständig · 1 es fehlt noch etwas; die letzte Zeile nennt den einen Schritt dagegen.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementTree
from xml.sax.saxutils import quoteattr

import kitpfade

BEFEHL = f"{kitpfade.PYTHON} team/werkbank/flutterprojekt.py"
CODE = "src"
ORG = "de.beispiel"  # der Anfang der Kennung auf dem Handy (de.beispiel.meinprojekt)
SEITE = "https://docs.flutter.dev/install/manual"
FRIST_S = 180
FRIST_NETZ_S = 900
SPEICHERN = "shared_preferences: ^2.5.0"
SCHRIFTEN = {"Roboto-Regular.ttf": 400, "Roboto-Medium.ttf": 500, "Roboto-Bold.ttf": 700}  # Datei -> Stärke
LIZENZ = "Roboto_LICENSE.txt"
# Wo Flutter liegt, wenn sein Ordner nicht im Suchpfad steht (docs.flutter.dev nennt ~/develop)
ORTE = ("~/develop/flutter", "~/development/flutter", "~/flutter", "~/Downloads/flutter", "/opt/flutter",
        "/usr/local/flutter")
# Die Wörter, die Flutter als Namen eines Pakets ablehnt (create_base.dart), dazu die Pakete der App selbst
VERGEBEN = frozenset(
    "abstract as assert async await break case catch class const continue covariant default deferred do dynamic else "
    "enum export extends extension external factory false final finally for function get hide if implements import in "
    "inout interface is late library mixin native new null of on operator out part patch required rethrow return set "
    "show source static super switch sync this throw true try typedef var void while with yield "
    "collection flutter flutter_test meta material_ui shared_preferences test".split())
IGNORIERT = ("/.dart_tool/", "/build/", "/coverage/", ".flutter-plugins-dependencies", ".widget_preview/", ".idea/",
             "*.iml", "app.*.symbols", "app.*.map.json", "/android/app/debug", "/android/app/profile",
             "/android/app/release",
             "devtools_options.yaml")  # legt die Erweiterung für Dart in VSCodium an, wann sie will (Kit-BL-691)
GITIGNORE_KOPF = "# Flutter: was seine Werkzeuge selbst ablegen, nie in git (Kit-BL-396)"
# Das Manifest, das nur die Fassung zum Ausprobieren bekommt, und wie es dort heißt, dass Flutter ohne Impeller malt
MANIFEST = "android/app/src/debug/AndroidManifest.xml"
OHNE_IMPELLER = '<meta-data android:name="io.flutter.embedding.android.EnableImpeller" android:value="false"/>'
# Was flutter create in android/ ablegt und auf jeder Maschine selbst wieder anlegt; local.properties nennt ihre Pfade
NICHT_MIT = shutil.ignore_patterns("local.properties", "*.iml", "gradlew", "gradlew.bat", ".gradle", ".idea",
                                   "gradle-wrapper.jar")
PRUEFER = """# Was der Prüfer von Dart (flutter analyze) auslässt: das Kit, die Tests in Python und was Flutter baut.
# lib ist nur ein Verweis auf src/, sonst stünde jeder Fund zweimal da (Kit-BL-396)
analyzer:
  exclude:
    - lib/**
    - tests/**
    - team/**
    - build/**
    - android/**
    - web/**
"""


class GeruestFehlt(Exception):
    """Etwas fehlt, das das Kit nicht selbst beheben kann; der Text nennt den einen Schritt."""


def umgebung():
    """Die Umgebung für jeden Aufruf: meldet nichts an den Hersteller und fragt nichts."""
    return dict(os.environ, FLUTTER_SUPPRESS_ANALYTICS="true", DART_SUPPRESS_ANALYTICS="true")


def paketname(roh):
    """Ein Name, den Dart als Paket nimmt: klein, nur Buchstaben, Ziffern und _, nicht mit einer Ziffer vorn."""
    name = str(roh).lower().translate(str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"}))
    name = re.sub(r"[^a-z0-9_]+", "_", name).strip("_") or "app"
    return f"app_{name}" if name[0].isdigit() or name in VERGEBEN else name


def anzeigename(roh):
    """Der Name für den Menschen: mein_projekt wird Mein Projekt, todo-liste wird Todo-Liste."""
    worte = re.sub(r"[_\s]+", " ", str(roh)).strip(" -") or "App"
    return re.sub(r"(^|[ -])(\w)", lambda m: m.group(1) + m.group(2).upper(), worte)


def flutter_fehlt():
    """Der Satz, wenn flutter nicht im Suchpfad steht: Liegt es an einem der üblichen Orte, fehlt nur eine Zeile."""
    for ort in ORTE:
        if (Path(ort).expanduser() / "bin" / "flutter").is_file():
            pfad = ort.replace("~", "$HOME", 1)
            return (f"Flutter liegt unter {ort}, dein Terminal kennt es aber noch nicht. Kopier diese Zeile hinein und "
                    f"öffne danach ein neues Terminal:\n    echo 'export PATH=\"{pfad}/bin:$PATH\"' >> ~/.bashrc; "
                    'echo "Exit $?"')
    return f"Flutter fehlt. Wie du es installierst, steht im Howto unter „Ein Projekt in Flutter“ und auf {SEITE}"


def _flutter(argumente, ordner, frist=FRIST_S):
    """(Exit-Code, Ausgabe) von flutter; GeruestFehlt ohne flutter oder über der Frist."""
    programm = shutil.which("flutter")
    if not programm:
        raise GeruestFehlt(flutter_fehlt())
    try:
        lauf = subprocess.run([programm, *argumente], cwd=ordner, env=umgebung(), stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace",
                              timeout=frist, check=False)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise GeruestFehlt(f"flutter {argumente[0]} lief nicht: {e}. Versuch es noch einmal: {BEFEHL}") from None
    return lauf.returncode, lauf.stdout.strip()


def name_aus(pubspec):
    """Der Name des Pakets aus pubspec.yaml; None, wenn keiner darin steht."""
    m = re.search(r"(?m)^name:\s*['\"]?([A-Za-z_]\w*)", pubspec.read_text(encoding="utf-8", errors="replace"))
    return m.group(1) if m else None


def da(pfad):
    """Ob es den Pfad gibt, auch als Verweis, der ins Leere zeigt."""
    return pfad.exists() or pfad.is_symlink()


def fehlt(wurzel):
    """Was am Gerüst fehlt, ohne etwas zu ändern; leer, wenn es vollständig ist."""
    wurzel = Path(wurzel)
    offen = [n for n in ("pubspec.yaml", "analysis_options.yaml", "android", "web", "lib", "pubspec.lock")
             if not da(wurzel / n)]
    if "pubspec.yaml" not in offen and any(
            not (wurzel / "fonts" / n).is_file() for n in SCHRIFTEN
            if f"fonts/{n}" in (wurzel / "pubspec.yaml").read_text(encoding="utf-8", errors="replace")):
        offen.append("fonts")
    return offen + ([".gitignore"] if _ignorieren(wurzel) else []) + ([MANIFEST] if _manifest_neu(wurzel) else [])


def _ignorieren(wurzel):
    """Die Zeilen, die in .gitignore fehlen."""
    pfad = wurzel / ".gitignore"
    zeilen = {z.strip().lstrip("/") for z in pfad.read_text(encoding="utf-8").splitlines()} if pfad.is_file() else set()
    return [z for z in IGNORIERT if z.lstrip("/") not in zeilen]


def _manifest_neu(wurzel):
    """Das Manifest der Fassung zum Ausprobieren mit der Zeile OHNE_IMPELLER; leer, wenn es nichts zu ändern gibt: weil
    es fehlt, schon etwas zu Impeller sagt oder nicht so aussieht, dass die Zeile sicher hineinpasst."""
    try:
        text = (wurzel / MANIFEST).read_text(encoding="utf-8")
        # Kommentare zählen nicht; die Leerzeichen dafür lassen jede Stelle, wo sie ist
        kahl = re.sub(r"<!--.*?-->", lambda m: " " * len(m.group(0)), text, flags=re.S)
        ende = kahl.rfind("</manifest>")
        if ende < 0 or "EnableImpeller" in kahl:
            return ""
        app = re.search(r"<application\b[^>]*?(/?)>", kahl)
        if app and app.group(1):  # <application …/>
            neu = f"{text[:app.end() - 2].rstrip()}>\n        {OHNE_IMPELLER}\n    </application>{text[app.end():]}"
        elif app:
            neu = f"{text[:app.end()]}\n        {OHNE_IMPELLER}{text[app.end():]}"
        else:
            neu = (f"{text[:ende].rstrip()}\n    <application>\n        {OHNE_IMPELLER}\n    </application>\n"
                   + text[ende:])
        ElementTree.fromstring(neu)
    except (OSError, ValueError, ElementTree.ParseError):
        return ""
    return neu


def _schreiben(pfad, text):
    """Eine neue Datei, erst daneben, dann an ihrem Platz: Eine halbe bliebe sonst für immer liegen."""
    neben = pfad.with_name(pfad.name + ".neu")
    neben.write_text(text, encoding="utf-8", newline="\n")
    neben.replace(pfad)


def _vorlage(paket, titel, ordner):
    """Die Vorlage des installierten Flutter; ihr Ordner."""
    code, text = _flutter(["--no-version-check", "create", "--offline", "--no-pub", "--empty",
                           "--platforms=android,web", "--org", ORG, "--project-name", paket,
                           "--description", f"{titel}, eine App in Flutter", "vorlage"], ordner)
    vorlage = Path(ordner) / "vorlage"
    if code != 0 or not (vorlage / "pubspec.yaml").is_file():
        raise GeruestFehlt("flutter create ging schief. Kopier das in den Chat mit dem Berater:\n" + text[-1500:])
    return vorlage


def _schriften(wurzel):
    """Legt die Schrift der App aus dem installierten Flutter nach fonts/ und liefert ihren Teil von pubspec.yaml; leer,
    wenn Flutter sie nicht hat: Dann lädt die App sie im Browser selbst."""
    code, text = _flutter(["--no-version-check", "--version", "--machine"], wurzel)
    try:
        quelle = Path(json.loads(text[text.index("{"):])["flutterRoot"]) / "bin/cache/artifacts/material_fonts"
    except (ValueError, KeyError, TypeError):
        return ""
    if code != 0 or not all((quelle / n).is_file() for n in (*SCHRIFTEN, LIZENZ)):
        return ""
    ziel = wurzel / "fonts"
    ziel.mkdir(exist_ok=True)
    for name in (*SCHRIFTEN, LIZENZ):
        if not (ziel / name).exists():
            shutil.copyfile(quelle / name, ziel / name)
    return ("  # Sonst holt Flutter sie im Browser bei jedem Start von Google, und ohne Netz fehlt jeder Text\n"
            "  fonts:\n    - family: Roboto\n      fonts:\n"
            + "".join(f"        - asset: fonts/{n}\n          weight: {s}\n" for n, s in SCHRIFTEN.items()))


def _pubspec(vorlage, paket, titel, schriften):
    """pubspec.yaml mit den Fassungen aus der Vorlage."""
    text = (vorlage / "pubspec.yaml").read_text(encoding="utf-8")
    sdk, material = (re.search(m, text, re.MULTILINE) for m in (r"^  sdk: \S+", r"^  material_ui: \S+"))
    if not sdk or not material:
        raise GeruestFehlt("Dein Flutter ist älter als das, womit das Kit geprüft ist (3.50). Bring es auf den "
                           f'neuesten Stand: flutter upgrade; echo "Exit $?"\n    Danach noch einmal: {BEFEHL}')
    return (f"# Die App und ihre Pakete (Kit-BL-396)\nname: {paket}\n"
            f"description: {json.dumps(titel + ', eine App in Flutter', ensure_ascii=False)}\n"
            f"publish_to: 'none'\nversion: 1.0.0+1\n\nenvironment:\n{sdk.group(0)}\n\n"
            f"dependencies:\n  flutter:\n    sdk: flutter\n{material.group(0)}\n  {SPEICHERN}\n\n"
            "dev_dependencies:\n  flutter_test:\n    sdk: flutter\n\n"
            "flutter:\n  uses-material-design: true\n" + schriften)


def _android(vorlage, ziel, titel):
    manifest = vorlage / "android/app/src/main/AndroidManifest.xml"
    text = manifest.read_text(encoding="utf-8")
    manifest.write_text(re.sub(r'android:label="[^"]*"', lambda _: "android:label=" + quoteattr(titel), text, count=1),
                        encoding="utf-8", newline="\n")
    _kopieren(vorlage / "android", ziel)


def _web(vorlage, ziel, titel):
    seite, manifest = vorlage / "web/index.html", vorlage / "web/manifest.json"
    text, wert = seite.read_text(encoding="utf-8"), quoteattr(titel)
    text = text.replace("<html>", '<html lang="de">', 1)
    text = re.sub(r'(<meta name="apple-mobile-web-app-title" content=)"[^"]*"', lambda m: m.group(1) + wert, text)
    text = re.sub(r"<title>.*?</title>", lambda _: f"<title>{_text(titel)}</title>", text, count=1)
    seite.write_text(text, encoding="utf-8", newline="\n")
    daten = json.loads(manifest.read_text(encoding="utf-8"))
    daten.update(name=titel, short_name=titel, lang="de")
    manifest.write_text(json.dumps(daten, ensure_ascii=False, indent=4) + "\n", encoding="utf-8", newline="\n")
    _kopieren(vorlage / "web", ziel)


def _text(roh):
    return roh.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _kopieren(von, ziel):
    """Einen Ordner der Vorlage ins Projekt, erst daneben, dann an seinem Platz."""
    neben = ziel.with_name(f".{ziel.name}.neu")
    shutil.rmtree(neben, ignore_errors=True)
    shutil.copytree(von, neben, ignore=NICHT_MIT)
    neben.rename(ziel)


def _verweis(wurzel):
    """lib als Verweis auf src/; None, sonst der Hinweis, warum es nicht ging (Windows ohne das Recht dazu)."""
    (wurzel / CODE).mkdir(exist_ok=True)
    try:
        os.symlink(CODE, wurzel / "lib", target_is_directory=True)
    except (OSError, NotImplementedError):
        return ("lib, der Verweis auf src/, ging nicht: Windows erlaubt ihn erst mit dem Entwicklermodus "
                f"(Einstellungen, System, Für Entwickler). Schalt ihn an, dann noch einmal: {BEFEHL}")
    return None


def _pakete(wurzel, ausgabe):
    """Lädt die Pakete, erst ohne Netz; pubspec.lock kommt dabei von selbst."""
    code, _ = _flutter(["--no-version-check", "pub", "get", "--offline"], wurzel)
    if code == 0:
        return
    ausgabe("    Flutter lädt die Pakete der App aus dem Netz, das kann ein paar Minuten dauern.")
    code, text = _flutter(["--no-version-check", "pub", "get"], wurzel, FRIST_NETZ_S)
    if code != 0 and re.search(r"Failed host lookup|SocketException|ClientException|Got socket error|TLS error", text):
        raise GeruestFehlt("Flutter muss die Pakete der App aus dem Netz laden und kommt nicht hinein. Prüf die "
                           f"Verbindung, dann noch einmal: {BEFEHL}")
    if code != 0:
        raise GeruestFehlt("flutter pub get ging schief. Kopier das in den Chat mit dem Berater:\n" + text[-1500:])


def _bauen(wurzel, offen, roh, ausgabe):
    """Legt an, was in offen steht; GeruestFehlt, wenn etwas nicht geht. Liefert die Hinweise, die übrig bleiben."""
    hinweise = []

    def melden(text):
        ausgabe(f"  ✓ {text}")
    if ".gitignore" in offen:
        pfad = wurzel / ".gitignore"
        alt = pfad.read_text(encoding="utf-8") if pfad.is_file() else ""
        with pfad.open("a", encoding="utf-8", newline="\n") as f:
            f.write(("" if not alt else "\n" if alt.endswith("\n") else "\n\n") + GITIGNORE_KOPF + "\n"
                    + "\n".join(_ignorieren(wurzel)) + "\n")
        melden(".gitignore: was Flutter selbst ablegt, bleibt aus git")
    if "analysis_options.yaml" in offen:
        _schreiben(wurzel / "analysis_options.yaml", PRUEFER)
        melden("analysis_options.yaml: der Prüfer von Dart sieht nur den Code der App")
    if "lib" in offen:
        hinweis = _verweis(wurzel)
        if hinweis:
            hinweise.append(hinweis)
        else:
            melden("lib: ein Verweis auf src/, dort liegt der Code")
    if {"pubspec.yaml", "android", "web"} & set(offen):
        titel, pubspec = anzeigename(roh), wurzel / "pubspec.yaml"
        paket = (name_aus(pubspec) if pubspec.is_file() else None) or paketname(roh)
        with tempfile.TemporaryDirectory(prefix="flutterprojekt-") as ordner:
            vorlage = _vorlage(paket, titel, ordner)
            if "pubspec.yaml" in offen:
                schriften = _schriften(wurzel)
                _schreiben(pubspec, _pubspec(vorlage, paket, titel, schriften))
                melden(f"pubspec.yaml: die App heißt „{titel}“, ihr Paket {paket}")
                if schriften:
                    melden("fonts/: die Schrift der App, damit sie auch ohne Netz Text zeigt")
            if "android" in offen:
                _android(vorlage, wurzel / "android", titel)
                melden("android/: das Gerüst für das Handy")
            if "web" in offen:
                _web(vorlage, wurzel / "web", titel)
                melden("web/: das Gerüst für den Browser")
    neu = _manifest_neu(wurzel)  # erst hier: Ein neues android/ liegt jetzt da und bekommt die Zeile ohne ein Wort
    if neu:
        _schreiben(wurzel / MANIFEST, neu)
    if neu and MANIFEST in offen:
        melden("android/: Beim Ausprobieren stürzt das virtuelle Handy nicht mehr ab, wenn die App startet")
    if "fonts" in offen and _schriften(wurzel):
        melden("fonts/: die Schrift der App, damit sie auch ohne Netz Text zeigt")
    if "pubspec.lock" in offen:
        _pakete(wurzel, ausgabe)
        melden("pubspec.lock: die Pakete der App sind da")
    return hinweise


def anlegen(wurzel, name=None, ausgabe=print):
    """Legt an, was am Gerüst fehlt (siehe oben), und sagt je Teil eine Zeile. name: der Name der App, sonst der des
    Ordners. True, wenn das Gerüst danach vollständig ist."""
    wurzel = Path(wurzel).resolve()
    offen = fehlt(wurzel)
    if not offen:
        ausgabe("  ✓ Das Gerüst der App ist vollständig.")
        return True
    try:
        hinweise = _bauen(wurzel, offen, name or wurzel.name, ausgabe)
    except GeruestFehlt as e:
        hinweise = [str(e)]
    except OSError as e:
        hinweise = [f"Das Gerüst der App ließ sich nicht anlegen: {e}. Danach noch einmal: {BEFEHL}"]
    for hinweis in hinweise:
        ausgabe(f"  ! {hinweis}")
    return not hinweise


def main(argv):
    """python3 team/werkbank/flutterprojekt.py [Ordner]"""
    if len(argv) > 1 or argv[:1] in (["-h"], ["--help"]):
        print(f"Aufruf: {BEFEHL} [Ordner]", file=sys.stderr)
        return 0 if len(argv) == 1 else 1
    wurzel = Path(argv[0] if argv else ".")
    if not wurzel.is_dir():
        print(f"Den Ordner {wurzel} gibt es nicht.", file=sys.stderr)
        return 1
    # jede Zeile sofort: Der Installer liest sie durch ein Rohr, und das Laden aus dem Netz kann dauern
    return 0 if anlegen(wurzel, ausgabe=lambda text: print(text, flush=True)) else 1


if __name__ == "__main__":
    kitpfade.ausgabe_utf8()
    sys.exit(main(sys.argv[1:]))
