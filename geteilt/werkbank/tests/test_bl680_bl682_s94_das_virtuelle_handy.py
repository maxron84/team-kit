"""Welle S94 (Kit-BL-680 bis Kit-BL-682): Das virtuelle Handy stürzt ab, und keiner sagt, warum.

DER ANLASS (2026-12-28, Feld O)
    Der Owner startete zum ersten Mal eine App auf seinem virtuellen Handy: „Der Handyemulator stürzt beim laden der App
    sofort ab“. Flutter malt auf Android mit Impeller; rechnet das virtuelle Handy ohne Grafikkarte („Automatisch“ tut
    das oft), nimmt das erste Bild der App das ganze Handy mit (flutter/flutter#192736). Auf seinem Bildschirm stand
    „Die Verbindung zum Handy ist weg. Die App ist beendet. Exit 0“. Und zum Tipp von Google im Terminal, `android init`
    auszuführen: „Ist das im Teamkit Local verankert?“ Das war es nicht.

GEPRÜFT
    (1) BL-680: Neue und bestehende Projekte bekommen die Zeile, mit der Flutter beim Ausprobieren ohne Impeller malt,
        genau einmal; was der Mensch dort eingestellt hat, und jedes andere Zeichen bleiben. Die fertige App malt wie
        immer.
    (2) BL-681: Geht das virtuelle Handy beim Start der App aus, steht da, dass es nicht an der App liegt, und wie es
        weitergeht. Schließt der Mensch es später selbst, ist es kein Absturz.
    (3) Was vom Handy kommt, ist im Terminal kurz: der Fehler mit seiner Stelle in src/, nichts aus dem Innern von
        Flutter und nichts über Impeller.
    (4) BL-682: `werkbank.py handy` liest den Bildschirm und die Fehler der App, sieht nur hin und liest nie etwas von
        einer anderen App.

    Die Meldungen und der Aufbau des Bildschirms sind die echten vom Handy der Probe, nur mit anderen Namen.
"""
import os
import shutil
from pathlib import Path
from xml.etree import ElementTree
from xml.sax.saxutils import quoteattr

import pytest

import flutterapp
import flutterhandy
import flutterprojekt
import werkbank
from test_bl396_s92_flutterapp import BROWSER, ECHT, EMULATOR, Maschine, Terminal
from test_bl396_s92_flutterapp import maschine as maschine  # noqa: F401 - eine Fixture
from test_bl396_s92_flutterprojekt import PROBE_MANIFEST, _anlegen, _stand
from test_bl396_s92_flutterprojekt import flutter as flutter  # noqa: F401 - eine Fixture

pytestmark = pytest.mark.skipif(os.name == "nt", reason="die Attrappen sind Skripte mit #!, das Terminal ist ein pty")
KIT = Path(flutterapp.__file__).resolve().parents[2]
APP = "de.beispiel.meinprojekt"
A = "{http://schemas.android.com/apk/res/android}"


# --- (1) BL-680: die Zeile im Manifest der Fassung zum Ausprobieren ---------------------------------------------------

def _impeller(text):
    """[(ist es im Element application, Wert)] der Einträge zu Impeller, wie Android sie liest."""
    baum = ElementTree.fromstring(text)
    drin = {id(m) for app in baum.findall("application") for m in app}
    return [(id(m) in drin, m.get(A + "value")) for m in baum.iter("meta-data")
            if m.get(A + "name") == "io.flutter.embedding.android.EnableImpeller"]


def test_ein_neues_projekt_malt_beim_ausprobieren_ohne_impeller(flutter, tmp_path):  # noqa: F811
    gut, zeilen = _anlegen(tmp_path / "meinprojekt")
    text = (tmp_path / "meinprojekt" / flutterprojekt.MANIFEST).read_text(encoding="utf-8")
    assert gut and _impeller(text) == [(True, "false")], text
    assert not [z for z in zeilen if "Handy nicht mehr ab" in z]  # hier ist nie etwas abgestürzt
    fertig = (tmp_path / "meinprojekt/android/app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
    assert "Impeller" not in fertig


def test_ein_update_heilt_ein_bestehendes_projekt_und_aendert_sonst_nichts(flutter, tmp_path):  # noqa: F811
    ordner = tmp_path / "meinprojekt"
    _anlegen(ordner)
    (ordner / flutterprojekt.MANIFEST).write_text(PROBE_MANIFEST, encoding="utf-8")  # der Stand vor S94
    vorher, aufrufe = _stand(ordner), len(flutter.aufrufe())
    assert flutterprojekt.fehlt(ordner) == [flutterprojekt.MANIFEST]
    gut, zeilen = _anlegen(ordner)
    assert gut and zeilen == ["  ✓ android/: Beim Ausprobieren stürzt das virtuelle Handy nicht mehr ab, wenn die App "
                              "startet"]
    nachher = _stand(ordner)
    assert {p for p in nachher if nachher[p] != vorher.get(p)} == {flutterprojekt.MANIFEST} and set(nachher) == set(
        vorher)
    neu = nachher[flutterprojekt.MANIFEST][0].decode("utf-8")
    assert neu == PROBE_MANIFEST.replace("</manifest>", f"""\
    <application>
        {flutterprojekt.OHNE_IMPELLER}
    </application>
</manifest>""")
    assert len(flutter.aufrufe()) == aufrufe  # dafür braucht es Flutter nicht
    assert _anlegen(ordner) == (True, ["  ✓ Das Gerüst der App ist vollständig."]) and _stand(ordner) == nachher


KOPF = '<manifest xmlns:android="http://schemas.android.com/apk/res/android">\n'
AN = '<meta-data android:name="io.flutter.embedding.android.EnableImpeller" android:value="true"/>'


@pytest.mark.parametrize("text", [
    None,  # das Projekt hat keins
    f"{KOPF}<application>{AN}</application>\n</manifest>\n",  # der Mensch will Impeller
    f"{KOPF}<application>{AN.replace('true', 'false')}</application>\n</manifest>\n",
    KOPF,  # abgeschnitten
    f"{KOPF}<application>\n</manifest>\n",  # kaputt
    "<manifest>\n</manifest>\n",  # den Namen android: gibt es hier nicht
    "",
])
def test_was_nicht_sicher_passt_bleibt_zeichen_fuer_zeichen(flutter, tmp_path, text):  # noqa: F811
    ordner = tmp_path / "meinprojekt"
    _anlegen(ordner)
    datei = ordner / flutterprojekt.MANIFEST
    datei.unlink()
    if text is not None:
        datei.write_text(text, encoding="utf-8")
    vorher = _stand(ordner)
    assert flutterprojekt.fehlt(ordner) == [] and _anlegen(ordner)[0] and _stand(ordner) == vorher


@pytest.mark.parametrize("app, bleibt", [
    ('<application android:usesCleartextTraffic="true">\n        <activity android:name=".Probe"/>\n    </application>',
     "activity"),
    ('<application\n        android:usesCleartextTraffic="true" />', None),
    ('<!-- <application> stand hier einmal, mit EnableImpeller -->', None),
])
def test_ein_eigener_eintrag_application_bleibt(flutter, tmp_path, app, bleibt):  # noqa: F811
    ordner = tmp_path / "meinprojekt"
    _anlegen(ordner)
    datei = ordner / flutterprojekt.MANIFEST
    datei.write_text(f'{KOPF}    {app}\n    <uses-permission android:name="p"/>\n</manifest>\n', encoding="utf-8")
    assert _anlegen(ordner)[0]
    text = datei.read_text(encoding="utf-8")
    baum = ElementTree.fromstring(text)
    assert _impeller(text) == [(True, "false")] and len(baum.findall("application")) == 1, text
    assert len(baum.findall("uses-permission")) == 1 and flutterprojekt.fehlt(ordner) == []
    if "Cleartext" in app:
        assert baum.find("application").get(A + "usesCleartextTraffic") == "true", text
    if bleibt:
        assert baum.find("application").find(bleibt) is not None, text


# --- (2) BL-681: das virtuelle Handy geht aus -------------------------------------------------------------------------

def _app_am_handy(m, geraet, danach, **werte):
    """Was der Mensch liest, wenn die Verbindung zum Handy gleich nach dem Start der App abreißt; danach: was adb dann
    noch von dem Handy weiß."""
    da = f"{geraet[1]}\tdevice"
    m.handy(da, da, danach, geraete=[geraet, BROWSER])  # gesehen vor dem Start, beim Warten und nach dem Ende
    (m.ort / "lage").write_text("handy-weg")
    with Terminal(m, "app", **werte) as t:
        t.warte("\nExit 0\n", "\nExit 1\n")
        assert t.leer() and t.wie_vorher()
        return t.text


def test_stuerzt_das_handy_beim_start_der_app_ab_sagt_es_das(maschine):  # noqa: F811
    text = _app_am_handy(maschine, EMULATOR, "emulator-5554\toffline")
    assert "Das virtuelle Handy ist abgestürzt, das liegt nicht an deiner App." in text and "\nExit 1\n" in text, text
    for verb in ("android", "app --web"):  # neu starten, und bis dahin der Browser: beide Zeilen laufen so
        assert f'    cd ~/Projects/meinprojekt && python3 team/werkbank/werkbank.py {verb}; echo "Exit $?"' in text


def test_geht_es_spaeter_aus_ist_es_kein_absturz(maschine):  # noqa: F811
    text = _app_am_handy(maschine, EMULATOR, "", ABSTURZ_S=-1)
    assert "Das virtuelle Handy läuft nicht mehr. So startest du es wieder:" in text and "\nExit 0\n" in text, text
    assert "abgestürzt" not in text and "werkbank.py android;" in text


def test_ein_abgezogenes_echtes_handy_ist_auch_keiner(maschine):  # noqa: F811
    text = _app_am_handy(maschine, ECHT, "")
    assert "Die Verbindung zum Handy ist weg." in text and "\nExit 0\n" in text, text
    assert "abgestürzt" not in text and "virtuelle" not in text


# --- (3) Was vom Handy kommt, im Terminal des Menschen ----------------------------------------------------------------

IMPELLER = """\
[IMPORTANT:flutter/shell/common/shell.cc(521)] [Action Required]: Impeller opt-out deprecated.
    The application opted out of Impeller by either using the
    `--no-enable-impeller` flag or the
    `io.flutter.embedding.android.EnableImpeller` `AndroidManifest.xml` entry.
    These options are going to go away in an upcoming Flutter release. Remove
    the explicit opt-out. If you need to opt-out, please report a bug describing
    the issue.

    https://github.com/flutter/flutter/issues/new?template=02_bug.yml

The Dart VM service is listening on http://127.0.0.1:45903/Jw8P_xJcxYQ=/"""
GESTE = """\
══╡ EXCEPTION CAUGHT BY GESTURE ╞═══════════════════════════════════════════════════════════════════
The following StateError was thrown while handling a gesture:
Bad state: Wurf beim Eintragen

When the exception was thrown, this was the stack:
#0      _ListenSeiteState._eintragen (package:meinprojekt/oberflaeche/listen_seite.dart:51:25)
#1      _InkResponseState.handleTap (package:material_ui/src/ink_well.dart:1281:21)
#2      GestureRecognizer.invokeCallback (package:flutter/src/gestures/recognizer.dart:362:24)
#9      _LinkedHashMapMixin.forEach (dart:_compact_hash:729:13)

Handler: "onTap"
Recognizer:
  TapGestureRecognizer#3391d
════════════════════════════════════════════════════════════════════════════════════════════════════"""
NOCH_EINER = "Another exception was thrown: Bad state: Wurf beim Eintragen"
AUFBAU = """\
══╡ EXCEPTION CAUGHT BY WIDGETS LIBRARY ╞═══════════════════════════════════════════════════════════
The following ArgumentError was thrown building ListenSeite(dirty, state:
_ListenSeiteState#52c44):
Invalid argument(s): Bau geht nicht

The relevant error-causing widget was:
  ListenSeite
  ListenSeite:file://@WURZEL@/lib/main.dart:19:17

When the exception was thrown, this was the stack:
#0      _ListenSeiteState.build (package:meinprojekt/oberflaeche/listen_seite.dart:75:63)
#1      StatefulElement.build (package:flutter/src/widgets/framework.dart:5932:27)

════════════════════════════════════════════════════════════════════════════════════════════\ufffd"""
HINTERGRUND = """\
[ERROR:flutter/runtime/dart_vm_initializer.cc(40)] Unhandled Exception: FormatException: Unlesbar
x
#0      _ListenSeiteState._eintragen.<anonymous closure> (package:meinprojekt/oberflaeche/listen_seite.dart:52:89)
#1      new Future.delayed.<anonymous closure> (dart:async/future.dart:448:42)
"""
HART = f"""\
FATAL EXCEPTION: main
Process: {APP}, PID: 4453
java.lang.RuntimeException: Unable to start activity
\tat android.app.ActivityThread.performLaunchActivity(ActivityThread.java:4164)
\tat android.os.Handler.dispatchMessage(Handler.java:125)
Caused by: java.lang.IllegalStateException: kein Speicher
\t... 11 more"""


def test_im_terminal_steht_nur_was_dem_menschen_etwas_sagt(maschine):  # noqa: F811
    def vom_handy(stufe, marke, text):
        return "\n".join(f"{stufe}/{marke:<8}( 4711): {z}" for z in text.splitlines())
    (maschine.ort / "vom-handy").write_text("\n".join([
        vom_handy("I", "flutter", IMPELLER), vom_handy("I", "flutter", "4 Aufgaben geladen"),
        vom_handy("I", "flutter", GESTE), vom_handy("E", "flutter", HINTERGRUND),
        vom_handy("I", "flutter", AUFBAU.replace("@WURZEL@", str(maschine.projekt))),
        vom_handy("E", "AndroidRuntime", HART)]))
    maschine.paket("meinprojekt")
    (maschine.projekt / "pubspec.yaml").write_text("name: meinprojekt\n")
    text = _app_am_handy(maschine, EMULATOR, "emulator-5554\tdevice")
    ab = text.index("\n", text.index("beendet sie")) + 1
    assert text[ab:text.index("Die Verbindung zum Handy ist weg.")].strip("\n") == f"""\
4 Aufgaben geladen
Die App meldet einen Fehler. Sag dem Berater, was du gerade getan hast; die Meldung darunter liest er selbst
vom Handy (werkbank.py handy):
══╡ EXCEPTION CAUGHT BY GESTURE ╞═══════════════════════════════════════════════════════════════════
The following StateError was thrown while handling a gesture:
Bad state: Wurf beim Eintragen
When the exception was thrown, this was the stack:
#0      _ListenSeiteState._eintragen (src/oberflaeche/listen_seite.dart:51:25)
Handler: "onTap"
Recognizer:
  TapGestureRecognizer#3391d
════════════════════════════════════════════════════════════════════════════════════════════════════
[ERROR:flutter/runtime/dart_vm_initializer.cc(40)] Unhandled Exception: FormatException: Unlesbar
x
#0      _ListenSeiteState._eintragen.<anonymous closure> (src/oberflaeche/listen_seite.dart:52:89)
══╡ EXCEPTION CAUGHT BY WIDGETS LIBRARY ╞═══════════════════════════════════════════════════════════
The following ArgumentError was thrown building ListenSeite(dirty, state:
_ListenSeiteState#52c44):
Invalid argument(s): Bau geht nicht
The relevant error-causing widget was:
  ListenSeite
  ListenSeite:src/main.dart:19:17
When the exception was thrown, this was the stack:
#0      _ListenSeiteState.build (src/oberflaeche/listen_seite.dart:75:63)
════════════════════════════════════════════════════════════════════════════════════════════\ufffd
FATAL EXCEPTION: main
Process: {APP}, PID: 4453
java.lang.RuntimeException: Unable to start activity
Caused by: java.lang.IllegalStateException: kein Speicher
\t... 11 more"""


def test_der_schritt_zu_den_lizenzen_sagt_was_android_init_ist():
    """Der Owner sah den Tipp von Google genau dort und fragte, ob er ihm folgen soll."""
    assert "„android init“: Den brauchst du nicht." in flutterapp.LIZENZEN
    assert 'flutter doctor --android-licenses; echo "Exit $?"\n' in flutterapp.LIZENZEN


# --- (4) BL-682: werkbank.py handy ------------------------------------------------------------------------------------

# Je Handy ein Ordner mit den Antworten; jede Frage steht danach in „gefragt“
ADB = r'''#!@PYTHON@
import sys
from pathlib import Path
ORT = Path(@ORT@)
worte = sys.argv[1:]
with open(ORT / "gefragt", "a") as f:
    f.write(" ".join(worte) + "\n")
if worte == ["devices"]:
    if (ORT / "dienst-fehlt").exists():  # so antwortet adb nach dem Start des Rechners
        (ORT / "dienst-fehlt").unlink()
        sys.stderr.write("* daemon not running; starting now at tcp:5037\n* daemon started successfully\n")
        print("List of devices attached\n")
        sys.exit(0)
    print("List of devices attached\n" + (ORT / "geraete-adb").read_text())
    sys.exit(0)
handy, frage = ORT / worte[1], worte[2:]
def gib(name):
    sys.stdout.buffer.write((handy / name).read_bytes() if (handy / name).is_file() else b"")
def gib_der_reihe_nach(name):  # seite-1, seite-2, …; wo eine fehlt, gilt seite
    gefragt = [z for z in (ORT / "gefragt").read_text().splitlines() if z == " ".join(worte)]
    nr = f"{name}-{len(gefragt)}"
    gib(nr if (handy / nr).is_file() else name)
if frage[:4] == ["shell", "pm", "list", "packages"]:
    gib("pakete")
elif frage[:3] == ["shell", "pm", "path"]:
    print("package:/data/app/~~X3d6_umShk==/" + frage[3] + "-YO-1kz==/base.apk")
elif frage[:2] == ["shell", "stat"]:
    gib("seit")
elif frage == ["shell", "dumpsys", "window"]:
    gib_der_reihe_nach("fenster")
elif frage[0] == "logcat":
    gib("log")
elif frage[1:] == ["uiautomator", "dump", "/dev/tty"]:
    gib_der_reihe_nach("seite")
elif frage[1:] == ["screencap", "-p"]:
    gib("bild")
else:
    sys.exit("unbekannt: " + " ".join(worte))
'''
NUR_LESEN = ("devices", "shell pm list packages -U ", "shell pm path ", "shell stat -c %Y ", "shell dumpsys window",
             "logcat -d -v threadtime -v uid", "exec-out uiautomator dump /dev/tty", "exec-out screencap -p")


def _stueck(klasse, paket=APP, **mehr):
    """Ein Stück der Seite mit allen Angaben, die Android macht."""
    werte = {"index": "0", "text": "", "resource-id": "", "class": f"android.{klasse}", "package": paket,
             "content-desc": "", "checkable": "false", "checked": "false", "clickable": "false", "enabled": "true",
             "focusable": "false", "focused": "false", "scrollable": "false", "long-clickable": "false",
             "password": "false", "selected": "false", "bounds": "[0,0][1080,2400]", "drawing-order": "0", "hint": ""}
    werte.update({n.replace("_", "-"): w for n, w in mehr.items()})
    return "<node " + " ".join(
        f"{n}={quoteattr(w)}".replace("\n", "&#10;") for n, w in werte.items()) + " />"


def _seite(*stuecke, paket=APP):
    rahmen = [_stueck(k, paket)[:-3] + ">" for k in ("widget.FrameLayout", "widget.LinearLayout", "view.View")]
    return ("<?xml version='1.0' encoding='UTF-8' standalone='yes' ?><hierarchy rotation=\"0\">" + "".join(rahmen)
            + "".join(stuecke) + "</node>" * len(rahmen) + "</hierarchy>UI hierchary dumped to: /dev/tty\n")


LISTE = _seite(
    _stueck("view.View", content_desc="Meine Liste"),
    _stueck("widget.EditText", hint="Was ist zu tun?", text="Halb", clickable="true"),
    _stueck("widget.EditText", hint="Kennwort", text="•••••", clickable="true", password="true"),
    _stueck("widget.EditText", hint="Suche", clickable="true"),
    _stueck("widget.Button", content_desc="Eintragen", clickable="true", enabled="false"),
    _stueck("widget.Button", content_desc="Milch\n2 Liter", clickable="true"),
    _stueck("widget.CheckBox", checkable="true", checked="true", clickable="true"),
    _stueck("widget.Button", clickable="true"),
    _stueck("view.View", content_desc="Brot", clickable="true"),
    _stueck("widget.Switch", content_desc="Erledigtes zeigen", checkable="true", clickable="true"),
    _stueck("widget.Button", content_desc="Heute", clickable="true", selected="true"),
    _stueck("widget.ImageView"),
    _stueck("view.View"),
    _stueck("view.View", "com.android.systemui", content_desc="Nachricht von Erika"))
LISTE_TEXT = """\
Das zeigt die App auf dem virtuellen Handy, von oben nach unten:
  Text      „Meine Liste“
  Feld      „Was ist zu tun?“, darin „Halb“
  Feld      „Kennwort“, ausgefüllt, der Inhalt ist verborgen
  Feld      „Suche“, leer
  Knopf     „Eintragen“, gesperrt
  Knopf     „Milch / 2 Liter“
  Kästchen  an
  Knopf     ohne Namen
  Knopf     „Brot“
  Schalter  „Erledigtes zeigen“, aus
  Knopf     „Heute“, ausgewählt
Ein Bild davon liegt in notizen/handy.png.
"""
KEIN_FEHLER = "\nEinen Fehler hat die App seit ihrem letzten Start nicht gemeldet.\n"
BILD = b"\x89PNG\r\n\x1a\nein Bild"


def _fenster(vorn):
    """Was Android über seine Fenster sagt, mit dem, das vorn liegt."""
    return (f"  mCurrentFocus=Window{{d74084d u0 {vorn}}}\n"
            f"  mFocusedApp=ActivityRecord{{231128837 u0 {APP}/.MainActivity t17}}\n")


TELEFON = "com.android.dialer/com.android.dialer.Anrufe"


def _log(*eintraege):
    """Zeilen, wie logcat sie schreibt; je Eintrag Uhrzeit, Besitzer, Prozess, Stufe, Marke, Text."""
    return "--------- beginning of main\n" + "".join(
        f"12-28 {zeit}.713 {wer:>5} {lauf:>5} {lauf:>5} {stufe} {marke:<8}: {z}\n"
        for zeit, wer, lauf, stufe, marke, text in eintraege for z in text.split("\n"))


class Handys(Maschine):
    """Dieselbe Maschine, deren adb für jedes Handy eigene Antworten hat."""

    def lege_an(self, *namen, zustand="device"):
        self.lege(self.sdk / "platform-tools/adb", ADB)
        (self.ort / "geraete-adb").write_text("".join(f"{n}\t{zustand}\n" for n in namen))
        (self.projekt / "pubspec.yaml").write_text("name: meinprojekt\n")
        gradle = self.projekt / "android/app/build.gradle.kts"
        gradle.parent.mkdir(exist_ok=True)
        gradle.write_text(f'android {{\n    namespace = "{APP}"\n    defaultConfig {{\n'
                          f'        // Specify your own unique Application ID\n        applicationId = "{APP}"\n')
        for n in namen:
            (self.ort / n).mkdir(exist_ok=True)

    def antwort(self, handy="emulator-5554", **antworten):
        for name, inhalt in {"pakete": f"package:{APP}.anderes uid:10111\npackage:{APP} uid:10235\n", "bild": BILD,
                             "seite": LISTE, "fenster": _fenster(f"{APP}/{APP}.MainActivity"), **antworten}.items():
            (self.ort / handy / name.replace("_", "-")).write_bytes(
                inhalt if isinstance(inhalt, bytes) else inhalt.encode("utf-8"))

    def gefragt(self):
        """Was das Handy gefragt wurde, ohne seinen Namen; alles davon liest nur."""
        fragen = [z.split(" ", 2)[2] if z.startswith("-s ") else z for z in self.lies("gefragt")]
        assert not [f for f in fragen if not f.startswith(NUR_LESEN)], fragen
        return fragen


@pytest.fixture
def handys(tmp_path, monkeypatch):
    m = Handys(tmp_path / "maschine")
    for name in ("ANDROID_HOME", "ANDROID_SDK_ROOT", "XDG_CONFIG_HOME", "WERKBANK_NOTIZEN"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("HOME", str(m.heim))
    monkeypatch.setenv("PATH", "/usr/bin:/bin")  # ohne Flutter: Hinsehen braucht es nicht
    monkeypatch.setattr(flutterhandy.time, "sleep", lambda _: None)
    monkeypatch.chdir(m.projekt)
    m.lege_an("emulator-5554")
    m.antwort()
    return m


def _handy(capsys, code=0):
    assert werkbank.main(["handy"]) == code
    return capsys.readouterr().out


def test_es_liest_den_bildschirm_und_macht_ein_bild(handys, capsys):
    assert _handy(capsys) == LISTE_TEXT + KEIN_FEHLER
    assert (handys.projekt / "notizen/handy.png").read_bytes() == BILD
    assert "Erika" not in LISTE_TEXT and len(handys.gefragt()) == 9


def test_die_fehler_mit_ihrer_stelle_in_src(handys, capsys):
    aufbau = AUFBAU.replace("@WURZEL@", str(handys.projekt))
    handys.antwort(log=_log(
        ("13:40:01", 10235, 4400, "I", "flutter", GESTE), ("13:40:09", 10235, 4400, "E", "AndroidRuntime", HART),
        ("13:46:01", 10235, 4582, "I", "flutter", IMPELLER), ("13:46:02", 10235, 4582, "D", "InsetsController", "show"),
        ("13:46:03", 10111, 4600, "I", "flutter", AUFBAU.replace("Bau geht", "Fremdes geht")),
        ("13:46:07", 10235, 4582, "I", "flutter", GESTE), ("13:46:08", 10235, 4582, "I", "flutter", "4 geladen"),
        ("13:46:09", 10235, 4582, "I", "flutter", NOCH_EINER), ("13:46:09", 10235, 4582, "I", "flutter", "5 geladen"),
        ("13:46:10", 10235, 4582, "E", "flutter", HINTERGRUND), ("13:46:11", 10235, 4582, "I", "flutter", aufbau)))
    assert _handy(capsys) == LISTE_TEXT + """
Diese Fehler hat die App seit ihrem letzten Start gemeldet:
  13:46:07  The following StateError was thrown while handling a gesture: (2-mal)
            Bad state: Wurf beim Eintragen
            Stelle: _ListenSeiteState._eintragen (src/oberflaeche/listen_seite.dart:51:25)
  13:46:10  Unhandled Exception: FormatException: Unlesbar
            x
            Stelle: _ListenSeiteState._eintragen.<anonymous closure> (src/oberflaeche/listen_seite.dart:52:89)
  13:46:11  The following ArgumentError was thrown building ListenSeite(dirty, state:
            _ListenSeiteState#52c44):
            Invalid argument(s): Bau geht nicht
            Stück der Seite: ListenSeite (src/main.dart:19)
            Stelle: _ListenSeiteState.build (src/oberflaeche/listen_seite.dart:75:63)

Im Lauf davor (vielleicht ist das schon behoben):
  13:40:01  The following StateError was thrown while handling a gesture:
            Bad state: Wurf beim Eintragen
            Stelle: _ListenSeiteState._eintragen (src/oberflaeche/listen_seite.dart:51:25)
  13:40:09  Die App ist ganz abgestürzt:
            java.lang.RuntimeException: Unable to start activity
            Caused by: java.lang.IllegalStateException: kein Speicher
"""


def test_viele_fehler_die_ersten_zaehlen(handys, capsys):
    """Ein Fehler zieht andere nach sich; der erste nennt die Ursache."""
    handys.antwort(log=_log(*(("13:46:07", 10235, 4582, "I", "flutter", GESTE.replace("Wurf", f"Wurf {n}"))
                              for n in range(9))))
    text = _handy(capsys)
    assert [n for n in range(9) if f"Bad state: Wurf {n} beim" in text] == [0, 1, 2, 3, 4]
    assert text.endswith("  … und 4 weitere; meist folgen sie aus dem ersten.\n")


@pytest.mark.parametrize("vorn", [TELEFON, "NotificationShade", "null", f"{APP}.anderes/.MainActivity"])
def test_liegt_etwas_anderes_vorn_liest_es_das_nicht(handys, capsys, vorn):
    (handys.projekt / "notizen").mkdir()
    (handys.projekt / "notizen/handy.png").write_bytes(b"ein Bild von gestern")
    handys.antwort(fenster=_fenster(vorn), seite=_seite(_stueck("widget.TextView", text="Erika, 2 Anrufe")))
    text = _handy(capsys)
    assert text == ("Die App ist auf dem virtuellen Handy, liegt dort aber gerade nicht vorn. Was sonst zu sehen ist, "
                    "liest das Kit nicht.\nIst sie wieder offen, denselben Befehl noch einmal.\n" + KEIN_FEHLER)
    assert not [f for f in handys.gefragt() if f.startswith("exec-out")]  # weder den Bildschirm noch ein Bild davon
    assert not list((handys.projekt / "notizen").iterdir())


def test_auch_was_sich_dazwischen_davorschiebt_liest_es_nicht(handys, capsys):
    """Zwischen Nachsehen und Lesen liegen zwei Sekunden, etwa für einen Anruf."""
    fremd = _seite(_stueck("widget.TextView", "com.android.dialer", text="Erika ruft an"), paket="com.android.dialer")
    handys.antwort(seite=fremd)  # das Fenster der App war eben noch vorn, der Bildschirm zeigt schon den Anruf
    text = _handy(capsys)
    assert "liegt dort aber gerade nicht vorn" in text and "Erika" not in text and "handy.png" not in text
    assert "exec-out screencap -p" not in handys.gefragt()
    handys.antwort(fenster_2=_fenster(TELEFON))  # der Bildschirm war noch die App, das Bild wäre schon der Anruf
    (handys.ort / "gefragt").unlink()
    text = _handy(capsys)
    assert "„Eintragen“" in text and "handy.png" not in text and "exec-out screencap -p" not in handys.gefragt()


def test_ein_langer_text_steht_nicht_ganz_da(handys, capsys):
    handys.antwort(seite=_seite(_stueck("widget.EditText", hint="Notiz", text="Wort " * 500, clickable="true")))
    zeile = next(z for z in _handy(capsys).splitlines() if "Notiz" in z)
    assert zeile.endswith("Wort …“") and len(zeile) < 240


def test_ist_die_app_abgestuerzt_schickt_es_niemanden_zurueck(handys, capsys):
    handys.antwort(fenster=_fenster("com.google.android.apps.nexuslauncher/.NexusLauncherActivity"),
                   log=_log(("13:46:11", 10235, 4582, "E", "AndroidRuntime", HART)))
    text = _handy(capsys)
    assert "Ist sie wieder offen" not in text and "  13:46:11  Die App ist ganz abgestürzt:\n" in text


def test_ein_harter_absturz_in_fremdem_code(handys, capsys):
    zeile = "Fatal signal 11 (SIGSEGV), code 1 (SEGV_MAPERR), fault addr 0x0 in tid 4582 (.meinprojekt)"
    handys.antwort(log=_log(("13:46:11", 10235, 4582, "F", "libc", zeile),
                            ("13:46:12", 10235, 4582, "F", "libc", "etwas danach")))
    assert _handy(capsys).endswith(f"  13:46:11  Die App ist ganz abgestürzt:\n            {zeile}\n")


def test_der_rote_schirm_hat_keinen_text_und_android_braucht_manchmal_zwei_anlaeufe(handys, capsys):
    handys.antwort(seite=_seite(), log=_log(("13:46:07", 10235, 4582, "I", "flutter", GESTE)))
    text = _handy(capsys)
    assert "zeigt aber keinen Text, den Android lesen kann.\nEin rotes Feld mit gelber Schrift heißt: " in text
    assert "Bad state: Wurf beim Eintragen" in text and (handys.projekt / "notizen/handy.png").is_file()
    (handys.ort / "gefragt").unlink()
    handys.antwort(seite_1=_seite(), seite_2=LISTE)
    assert _handy(capsys).startswith(LISTE_TEXT)


def test_bewegt_sich_dauernd_etwas_bleibt_das_bild(handys, capsys):
    handys.antwort(seite="ERROR: could not get idle state.\n")
    assert _handy(capsys) == ("Auf dem virtuellen Handy bewegt sich dauernd etwas, darum kann Android den Bildschirm "
                              "nicht als Text lesen.\nEin Bild davon liegt in notizen/handy.png.\n" + KEIN_FEHLER)


def test_ohne_bild_steht_auch_keins_da(handys, capsys):
    handys.antwort(bild=b"error: closed")
    text = _handy(capsys)
    assert "handy.png" not in text and not (handys.projekt / "notizen").exists() and "„Eintragen“" in text


def test_das_echte_geht_vor_aber_nur_wenn_die_app_darauf_ist(handys, capsys):
    handys.lege_an("emulator-5554", "4A111FDAS0")
    handys.antwort("4A111FDAS0", seite=_seite(_stueck("view.View", content_desc="Vom echten")))
    assert _handy(capsys).startswith("Das zeigt die App auf dem Handy am Kabel, von oben nach unten:\n"
                                     "  Text      „Vom echten“\n")
    handys.antwort("4A111FDAS0", pakete=f"package:{APP}.anderes uid:10111\n")
    assert _handy(capsys).startswith(LISTE_TEXT)


def test_was_fehlt_steht_in_einem_satz(handys, capsys):
    def zeile(verb):
        return f'    cd ~/Projects/meinprojekt && python3 team/werkbank/werkbank.py {verb}; echo "Exit $?"\n'
    handys.antwort(pakete="")
    assert _handy(capsys, 1) == ("Die App ist nicht auf dem Handy. Der Mensch bringt sie dorthin, in seinem Terminal, "
                                 "mit:\n" + zeile("app"))
    handys.lege_an("emulator-5554", zustand="offline")
    assert _handy(capsys, 1).startswith("Das Handy startet noch, oder es fragt gerade, ob dieser Computer darf")
    handys.lege_an()
    ohne = _handy(capsys, 1)
    assert ohne.startswith("Es läuft kein virtuelles Handy, und am Kabel hängt keins.") and zeile("android") in ohne
    shutil.rmtree(handys.sdk)  # Android ist noch gar nicht eingerichtet
    assert _handy(capsys, 1) == ohne
    (handys.projekt / "werkbank.toml").write_text('[techstack]\nstack = "js"\n')
    assert werkbank.main(["handy"]) == 2 and "nur für ein Projekt in Flutter" in capsys.readouterr().err


def test_laeuft_adb_gerade_erst_an_fragt_es_noch_einmal(handys, capsys):
    """Sein Dienst sieht ein Handy erst eine halbe Sekunde, nachdem er läuft; die erste Antwort ist leer."""
    (handys.ort / "dienst-fehlt").touch()
    assert _handy(capsys) == LISTE_TEXT + KEIN_FEHLER and handys.gefragt()[:3] == ["devices", "devices",
                                                                                   f"shell pm list packages -U {APP}"]


def test_ist_der_code_neuer_als_die_app_auf_dem_handy_steht_es_da(handys, capsys):
    datei = handys.projekt / "src/main.dart"
    os.utime(datei, (2000, 2000))
    handys.antwort(seit="2001\n")
    assert _handy(capsys) == LISTE_TEXT + KEIN_FEHLER
    handys.antwort(seit="1999\n")
    text = _handy(capsys)
    assert "\nAchtung: Der Code hat sich geändert, seit die App auf das Handy kam." in text
    assert text.endswith('    cd ~/Projects/meinprojekt && python3 team/werkbank/werkbank.py app; echo "Exit $?"\n')


@pytest.mark.parametrize("name, text", [
    ("build.gradle.kts", f'defaultConfig {{\n        applicationId = "{APP}"\n'),
    ("build.gradle", f"defaultConfig {{\n        applicationId '{APP}'\n"),
    ("build.gradle.kts", f'        // applicationId = "alt.weg"\n        applicationId = "{APP}"\n'),
    (None, ""),
])
def test_wie_die_app_auf_dem_handy_heisst(tmp_path, name, text):
    if name:
        (tmp_path / "android/app").mkdir(parents=True)
        (tmp_path / "android/app" / name).write_text(text)
    assert flutterhandy.app_kennung(tmp_path) == (APP if name else "")


# --- Wer davon weiß ---------------------------------------------------------------------------------------------------

def _text(*wo):
    datei = KIT.joinpath(*wo)
    if not datei.is_file():
        pytest.skip(f"{wo[-1]} liegt nur im Kit")
    return " ".join(datei.read_text(encoding="utf-8").split())


def test_der_berater_sieht_zuerst_selbst_nach():
    briefing = _text("bootstrap", "consultant.md")
    for teil in ("Meldet der Mensch etwas vom Handy, fährst du zuerst `{{PYTHON}} team/werkbank/werkbank.py handy`",
                 "dass `android init` nicht nötig ist"):
        assert teil in briefing, teil


def test_howto_und_hilfe_nennen_den_befehl():
    howto = _text("doku", "howto-lokal-mit-cline.md")
    for teil in ("| nachsehen, was die App auf dem Handy zeigt und ob sie Fehler meldet | "
                 "`python3 team/werkbank/werkbank.py handy` |", "android init", "Das virtuelle Handy ist abgestürzt"):
        assert teil in howto, teil
    assert "\n  handy   " in werkbank.HILFE_ENDE
