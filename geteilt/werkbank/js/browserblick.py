"""Der Blick in den echten Browser (vom T.E.A.M.-Kit, Kit-BL-777, Welle S122). Nicht von Hand ändern: Ein Update des
Kits legt ihn neu ab.

Die Brücke (jsbruecke) kennt die Seite, aber nicht, wie sie aussieht. Firefox kennt es: Er läuft hier ohne Fenster,
ohne Netz und ohne die Grafikkarte, lädt die Seite in der Breite eines Handys, eines Tablets und eines PCs, hell und
dunkel, drückt ihre Knöpfe und misst. Ein Test sagt, was nicht mehr geschehen darf:

    from browserblick import befunde, braucht_browser

    @braucht_browser
    def test_die_schrift_ist_zu_lesen():
        assert befunde("src/index.html", "kontrast") == []

Jeder Befund ist ein Satz, etwa „Handy, dunkel: „Kontakt“ (#menue a) hat nur 1,2 zu 1 …“. Es gibt sie zu:

    browser   Ein Fehler im Code, den nur der echte Browser zeigt
    klein     Auf dem Handy wäre die ganze Seite winzig: Ihr fehlt <meta name="viewport" …>
    breite    Ein Verweis oder ein Feld ist in einer Breite zu erreichen und in einer anderen nicht
    leiste    Etwas klebt am Fenster und nimmt dem Handy dauernd mehr als ein Fünftel der Höhe
    verdeckt  Ein Verweis, ein Knopf oder ein Text liegt immer unter etwas, das am Fenster klebt
    durch     Schrift schwebt über der Seite und hat keinen eigenen Grund: Der Text darunter scheint durch
    quer      Die Seite lässt sich zur Seite schieben, weil etwas über den Rand ragt
    wort      Ein Wort bricht ohne Trennstrich mitten durch, weil sein Kasten zu schmal ist
    kontrast  Schrift, die sich kaum von ihrem Grund abhebt (unter 3 zu 1)
    hell      Die Seite wird dunkel, und eine Fläche über die ganze Breite bleibt hell
    sprung    Ein Verweis auf der Seite springt an eine Stelle, die danach unter einer Leiste liegt
    luecke    Am PC bleibt unter der Leiste viel mehr leer als auf dem Handy und als zwischen zwei Abschnitten

Ohne Firefox überspringt braucht_browser den Test. Gemessen wird in browserblick.mjs; was davon ein Befund ist, steht
hier. Gemeldet wird nur, was sich ohne Geschmack sagen lässt.
"""
import atexit
import contextlib
import functools
import http.server
import json
import os
import posixpath
import queue
import re
import shutil
import signal
import subprocess
import tempfile
import threading
import time
import urllib.parse
from dataclasses import dataclass, field
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
SKRIPT = Path(__file__).resolve().with_name("browserblick.mjs")
BREITEN = {360: (740, "Handy"), 768: (1024, "Tablet"), 1280: (800, "PC")}
HANDY, PC = 360, 1280
START_S, FRIST_S = 20, 15  # so lange darf der Browser zum Starten brauchen, und so lange eine Ansicht
# So lange bleibt eine Frage nach dem nächsten Auftrag offen, dann fragt die Rahmenseite neu. Ändert sich am Netz des
# Rechners etwas, wirft Firefox eine Verbindung weg, auf der fünf Sekunden nichts lief, und der Auftrag ging ins Leere
# (Welle S123, Kit-BL-782).
FRAGE_S = 2
ARTEN = ("browser", "klein", "breite", "leiste", "verdeckt", "durch", "quer", "wort", "kontrast", "hell", "sprung", "luecke")
LEISTE, KONTRAST = 0.2, 3
# Welle S131 (Kit-BL-803): so viele Pixel, so viel mal mehr als auf dem Handy und als zwischen zwei Abschnitten. Im Feld
# waren es 161 gegen 44 und 88; an 29 guten Seiten sind es höchstens 54, mit großem Anfang 120 gegen 60
LUECKE, LUECKE_HANDY, LUECKE_SONST = 120, 3, 1.5
VIEWPORT = '<meta name="viewport" content="width=device-width, initial-scale=1">'
TYPEN = {".html": "text/html; charset=utf-8", ".htm": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
         ".js": "text/javascript; charset=utf-8", ".mjs": "text/javascript; charset=utf-8", ".svg": "image/svg+xml",
         ".json": "application/json", ".webmanifest": "application/manifest+json", ".ico": "image/x-icon",
         ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif", ".webp": "image/webp",
         ".avif": "image/avif", ".woff2": "font/woff2", ".woff": "font/woff", ".ttf": "font/ttf",
         ".txt": "text/plain; charset=utf-8",
         ".mp3": "audio/mpeg", ".ogg": "audio/ogg", ".wav": "audio/wav", ".mp4": "video/mp4", ".webm": "video/webm",
         ".pdf": "application/pdf"}
# Steht ganz oben in jeder Seite: Es sammelt die Fehler, und kein Fenster hält den Lauf an.
VORN = """<script>(() => {
const f = window.__blick = [];
const weg = (u) => { try { return decodeURIComponent(new URL(u).pathname.slice(1)); } catch { return ""; } };
addEventListener("error", (e) => {
  if (e.target === window) f.push({ klasse: e.error?.name || "Error", meldung: e.error?.message || e.message,
    stelle: e.filename ? `${weg(e.filename)}:${e.lineno}` : "" });
  else if (e.target?.localName === "script") f.push({ klasse: "Datei", meldung: weg(e.target.src), stelle: "" });
}, true);
addEventListener("unhandledrejection", (e) => {
  const ort = /(https?:[^\\s)]+?):(\\d+):\\d+/.exec(e.reason?.stack || "");
  f.push({ klasse: e.reason?.name || "Error", meldung: String(e.reason?.message ?? e.reason),
    stelle: ort ? `${weg(ort[1])}:${ort[2]}` : "" });
});
const alles = new Proxy(() => alles, { set: () => true,
  get: (z, k) => (k === "then" ? undefined : k === Symbol.toPrimitive ? () => "" : alles) });
window.alert = window.print = () => undefined;
window.confirm = () => true;
window.prompt = () => "";
window.open = () => alles;
if (navigator.serviceWorker) navigator.serviceWorker.register = async () => alles;
})()</script>"""
RAHMEN = ('<!doctype html><meta charset="utf-8"><title>Browserblick</title><body style="margin:0">'
          '<script type="module" src="/__blick/skript.mjs"></script>')
VORGABEN = {  # Firefox: kein Netz außer diesem Rechner, keine Grafikkarte, keine Begrüßung
    "network.proxy.type": 1, "network.proxy.no_proxies_on": "", "network.proxy.failover_direct": False,
    "network.proxy.allow_hijacking_localhost": True,  # auch jeder andere Dienst auf diesem Rechner bleibt außen vor
    "network.trr.mode": 5, "network.dns.disablePrefetch": True, "network.prefetch-next": False,
    "network.captive-portal-service.enabled": False, "network.connectivity-service.enabled": False,
    "media.peerconnection.enabled": False, "gfx.webrender.software": True, "layers.acceleration.disabled": True,
    "webgl.disabled": True, "browser.shell.checkDefaultBrowser": False, "browser.startup.page": 0,
    "browser.startup.homepage_override.mstone": "ignore", "browser.aboutwelcome.enabled": False,
    "datareporting.policy.dataSubmissionEnabled": False, "toolkit.telemetry.reportingpolicy.firstRun": False,
    "app.update.enabled": False, "extensions.update.enabled": False, "browser.safebrowsing.malware.enabled": False,
    "browser.safebrowsing.phishing.enabled": False, "dom.allow_scripts_to_close_windows": True,
    "dom.disable_open_during_load": True, "browser.warnOnQuit": False, "browser.sessionstore.resume_from_crash": False,
    "ui.useOverlayScrollbars": 1, "ui.systemUsesDarkTheme": 0, "media.autoplay.default": 5, "layout.frame_rate": 240}
_NETZ = re.compile(r"NetworkError|Failed to fetch|Load failed|cross-origin|\bCORS\b", re.IGNORECASE)
# Kopieren, Ton oder Vollbild erlaubt Firefox nur, wenn ein Mensch drückt, eine Kamera gibt es hier nicht, und das letzte
# meldet er auch, wenn nichts fehlt
_NUR_HIER = re.compile(r"NotAllowedError|NotFoundError: The object can not be found here|user activation|"
                       r"Fullscreen request|ResizeObserver loop", re.IGNORECASE)
DUNKEL = rb"prefers-color-scheme|color-scheme\s*:|light-dark\("  # sonst sieht dunkel alles aus wie hell
FREMD = (rb"""<script\b[^>]*\bsrc\s*=\s*["']?(?:https?:)?//|\b(?:from|import)\s*\(?\s*["']https?:"""  # aus dem Netz
         rb"""|getContext\(\s*["'](?:experimental-)?webgl|\bnavigator\.gpu\b""")  # oder für die Grafikkarte
STIL = (rb"""<link\b(?=[^>]*\bstylesheet\b)[^>]*\bhref\s*=\s*["']?(?:https?:)?//(?!fonts\.)"""  # Stil aus dem Netz
        rb"""|@import\s+(?:url\(\s*)?["']?(?:https?:)?//(?!fonts\.)""")


class KeinBrowser(RuntimeError):
    """Es gibt hier keinen Firefox, oder er antwortet nicht."""


def firefox():
    """Der Pfad zu Firefox oder None. WERKBANK_BROWSER nennt einen anderen; „aus“ schaltet den Blick ab."""
    eigen = os.environ.get("WERKBANK_BROWSER", "")
    if eigen:
        return None if eigen == "aus" else shutil.which(eigen)
    orte = [Path(os.environ.get(o, "")) / "Mozilla Firefox" / "firefox.exe" for o in
            ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA") if os.environ.get(o)]
    orte.append(Path("/Applications/Firefox.app/Contents/MacOS/firefox"))
    return (shutil.which("firefox") or shutil.which("firefox-esr") or
            next((str(o) for o in orte if o.is_file()), None))


def _aus_snap(pfad):
    """Ob dieser Firefox ein Snap ist, wie unter Ubuntu: Er sieht weder /tmp noch einen anderen HOME."""
    if os.path.basename(os.path.realpath(pfad)) == "snap":
        return True
    with contextlib.suppress(OSError), open(pfad, "rb") as datei:  # /usr/bin/firefox ist dort ein Skript, das ihn ruft
        return b"/snap/bin/firefox" in datei.read(4096)
    return False


def braucht_browser(test):
    """Überspringt einen Test, wo es keinen Firefox gibt."""
    import pytest
    return pytest.mark.skipif(not firefox(), reason="Firefox fehlt")(test)


class _Antwort(http.server.BaseHTTPRequestHandler):
    """Der kleine Server: die Dateien des Projekts, die Aufträge und sonst nichts. Er ist auch der Vermittler des
    Browsers (proxy), darum kommt jede fremde Adresse hier an, und keine bekommt eine Antwort."""
    protocol_version = "HTTP/1.1"
    wbufsize, disable_nagle_algorithm = -1, True  # Kopf und Inhalt zusammen: sonst wartet jede Datei 40 ms
    blick = None

    def _schicke(self, code, inhalt=b"", art="text/plain"):
        self.send_response(code)
        self.send_header("Content-Type", art)
        self.send_header("Content-Length", str(len(inhalt)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        with contextlib.suppress(OSError):
            self.wfile.write(inhalt)

    def _weg(self):
        """Der Pfad auf diesem Server; None, wenn die Anfrage einem anderen gilt."""
        ziel = urllib.parse.urlsplit(self.path)
        return ziel.path if ziel.netloc in ("", self.blick.wirt) else None

    def do_GET(self):
        weg = self._weg()
        if weg is None:
            return self._schicke(403)
        if weg == "/__blick/auftrag":
            return self._schicke(200, json.dumps(self.blick.naechster()).encode(), "application/json")
        if weg == "/__blick/rahmen":
            return self._schicke(200, RAHMEN.encode(), TYPEN[".html"])
        if weg == "/__blick/skript.mjs":
            return self._schicke(200, SKRIPT.read_bytes(), TYPEN[".mjs"])
        name = posixpath.normpath("/" + urllib.parse.unquote(weg)).lstrip("/")
        pfad = self.blick.ordner / name
        if pfad.is_dir():
            pfad /= "index.html"
        if not pfad.is_file() or not pfad.resolve().is_relative_to(self.blick.ordner):
            return self._schicke(404)
        inhalt, art = pfad.read_bytes(), TYPEN.get(pfad.suffix.lower(), "application/octet-stream")
        if art == TYPEN[".html"]:
            inhalt = _mit_vorn(inhalt)
        return self._schicke(200, inhalt, art)

    def do_POST(self):
        inhalt = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self._weg() == "/__blick/antwort":
            self.blick.antworten.put(json.loads(inhalt))
            return self._schicke(200)
        return self._schicke(403)

    def do_CONNECT(self):
        self._schicke(403)

    def log_message(self, *a):
        pass


def _mit_vorn(inhalt):
    """Die Seite mit VORN vor allem, was sie selbst lädt, aber hinter ihrem doctype."""
    m = re.search(rb"<head\b[^>]*>", inhalt, re.IGNORECASE) or re.search(rb"<html\b[^>]*>", inhalt, re.IGNORECASE) or \
        re.match(rb"\s*<!doctype[^>]*>", inhalt, re.IGNORECASE)
    stelle = m.end() if m else 0
    return inhalt[:stelle] + VORN.encode() + inhalt[stelle:]


class Browserblick:
    """Ein Firefox ohne Fenster, der die Seiten unter ordner ansieht: with Browserblick("src") as b: b.ansicht(…)."""

    def __init__(self, ordner):
        self.ordner = Path(ordner).resolve()
        self.auftraege, self.antworten = queue.Queue(), queue.Queue()
        self.nr, self.ansichten, self.lauf, self.server, self.heim = 0, 0, None, None, None
        self.bereit, self.gelesen = threading.Event(), {}

    def __enter__(self):
        pfad = firefox()
        if not pfad:
            raise KeinBrowser("Firefox fehlt")
        klasse = type("_Hier", (_Antwort,), {"blick": self})
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), klasse)
        self.server.daemon_threads = True
        self.wirt = f"127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        snap = _aus_snap(pfad)
        ablage = Path.home() / "snap" / "firefox" / "common" if snap else None
        if snap:
            ablage.mkdir(parents=True, exist_ok=True)
        self.heim = tempfile.mkdtemp(prefix="browserblick-", dir=ablage)
        profil = Path(self.heim) / "profil"
        profil.mkdir()
        vorgaben = dict(VORGABEN)
        for art in ("http", "ssl"):
            vorgaben |= {f"network.proxy.{art}": "127.0.0.1", f"network.proxy.{art}_port": self.server.server_address[1]}
        (profil / "user.js").write_text("".join(
            f"user_pref({json.dumps(k)}, {json.dumps(w)});\n" for k, w in vorgaben.items()), encoding="utf-8")
        umgebung = {k: w for k, w in os.environ.items()
                    if k not in ("DISPLAY", "WAYLAND_DISPLAY", "MOZ_ENABLE_WAYLAND")}
        umgebung |= {"MOZ_HEADLESS": "1", "MOZ_HEADLESS_WIDTH": "1400", "MOZ_HEADLESS_HEIGHT": "1200",
                     "MOZ_CRASHREPORTER_DISABLE": "1", "MOZ_NO_REMOTE": "1"}
        eigene, dazu = {"start_new_session": True}, []
        if os.name == "nt":  # sonst endet der Prozess gleich wieder, und ein anderer ist der Browser
            eigene, dazu = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}, ["--wait-for-browser"]
        elif not snap:
            umgebung |= {"HOME": self.heim, "XDG_RUNTIME_DIR": self.heim}
        try:
            self.lauf = subprocess.Popen([pfad, *dazu, "--headless", "--no-remote", "--profile", str(profil),
                                          f"http://{self.wirt}/__blick/rahmen"], stdin=subprocess.DEVNULL,
                                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=umgebung, **eigene)
        except OSError as e:
            self.ende()
            raise KeinBrowser(f"Firefox startet nicht: {e}") from e
        atexit.register(self.ende)
        bis = time.monotonic() + START_S
        while not self.bereit.wait(0.1):
            if self.lauf.poll() or time.monotonic() > bis:  # mit einem Fehler beendet, oder er kommt nicht
                self.ende()
                raise KeinBrowser(f"Firefox antwortet nach {START_S} s nicht" if time.monotonic() > bis else
                                  "Firefox startet und endet gleich wieder")
        return self

    def __exit__(self, *a):
        self.ende()

    def steht_da(self, muster):
        """Ob eine Seite, ein Stil oder ein Skript im Ordner das Muster enthält; je Muster einmal nachgesehen."""
        if muster not in self.gelesen:
            self.gelesen[muster] = any(re.search(muster, p.read_bytes()) for p in self.ordner.rglob("*")
                                       if p.suffix.lower() in (".html", ".css", ".js", ".mjs") and p.is_file())
        return self.gelesen[muster]

    def naechster(self):
        """Der nächste Auftrag für die Rahmenseite; kommt so lange keiner, fragt sie noch einmal."""
        self.bereit.set()
        try:
            return self.auftraege.get(timeout=FRAGE_S)
        except queue.Empty:
            return {"nichts": True}

    def ende(self):
        """Schließt den Browser und räumt auf; mehrfach ist erlaubt."""
        atexit.unregister(self.ende)
        self.auftraege.put({"ende": True})
        lauf, self.lauf = self.lauf, None
        if lauf:
            try:
                lauf.wait(3)
            except subprocess.TimeoutExpired:
                if os.name == "nt":
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(lauf.pid)], capture_output=True, check=False)
                else:
                    with contextlib.suppress(OSError):
                        os.killpg(lauf.pid, signal.SIGKILL)
                with contextlib.suppress(subprocess.TimeoutExpired):
                    lauf.wait(3)
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.server = None
        if self.heim:
            shutil.rmtree(self.heim, ignore_errors=True)
            self.heim = None

    def ansicht(self, seite, breite=HANDY, schema="light", klicks=(), messen=(), speicher=None, noch=()):
        """Lädt eine Seite (relativ zum Ordner) und misst. Das Ergebnis je Messung unter ihrem Namen, dazu fehler, handy
        und noch (je Selektor, ob er noch etwas zeigt); weg: Ein Knopf war nicht mehr da oder führte von der Seite fort."""
        self.nr += 1
        self.ansichten += 1
        self.auftraege.put({"nr": self.nr, "seite": "/" + urllib.parse.quote(str(seite)), "breite": breite,
                            "hoehe": BREITEN.get(breite, (800, ""))[0], "schema": schema, "klicks": list(klicks),
                            "speicher": speicher or {}, "messen": list(messen), "grenze": KONTRAST, "noch": list(noch)})
        ende = time.monotonic() + FRIST_S
        while True:
            try:
                antwort = self.antworten.get(timeout=max(0.01, ende - time.monotonic()))
            except queue.Empty:
                self.ende()
                raise KeinBrowser(f"Firefox antwortet zu {seite} seit {FRIST_S} s nicht") from None
            if antwort["nr"] == self.nr:
                break
        if "fehler" in antwort:
            raise KeinBrowser(f"{seite}: {antwort['fehler']}")
        return antwort["wert"]


# --- Was davon ein Befund ist ----------------------------------------------------------------------------------------

@dataclass
class Befund:
    """Ein Befund: die art (ARTEN), ein Satz dazu, wo er sich zeigt (breite, schema, druck: der Knopf davor), das
    Element (wahl, name) und die Messwerte (mehr)."""
    art: str
    satz: str
    breite: int = HANDY
    schema: str = "light"
    druck: str = ""
    wahl: str = ""
    name: str = ""
    mehr: dict = field(default_factory=dict)

    @property
    def wo(self):
        """Wo der Mensch es sieht, etwa „Handy, dunkel, nach „Menü““."""
        return (BREITEN[self.breite][1] + ", dunkel" * (self.schema == "dark")
                + (f", nach „{self.druck}“" if self.druck else ""))


def und(namen):
    namen = list(namen)
    return " und ".join([", ".join(namen[:-1]), namen[-1]]) if len(namen) > 1 else "".join(namen)


def _zahl(wert):
    return f"{wert:.1f}".replace(".", ",")


class _Sammlung:
    """Die Befunde einer Seite, jeder nach art und Ursache einmal. fremd: Sie braucht Code aus dem Netz oder die
    Grafikkarte, und beides gibt es hier nicht; dann sagt kein Fehler im Code etwas über die Seite. gestoert: Der Code
    scheiterte, oder ihm fehlt etwas aus dem Netz; dass ein Menü nicht aufgeht, ist dann die Folge und kein zweiter
    Befund. schliessbar: was am Fenster klebt, bis ein Knopf es schließt; ein solcher Hinweis verdeckt nichts auf
    Dauer."""

    def __init__(self, fremd=False):
        self.alle, self.war_hell, self.dunkel, self.fremd, self.gestoert = {}, False, [], fremd, fremd
        self.schliessbar = set()

    def dazu(self, schluessel, befund):
        da = self.alle.setdefault((befund.art, schluessel), befund)
        if befund.mehr.get("hoch", 0) > da.mehr.get("hoch", 0):  # die Leiste ist nicht in jeder Breite gleich hoch
            da.mehr["hoch"] = befund.mehr["hoch"]

    def aus(self, a, breite, schema="light", druck=""):
        """Was sich an einer Ansicht allein sagen lässt."""
        hier = {"breite": breite, "schema": schema, "druck": druck}
        for f in a["fehler"]:
            if _NUR_HIER.search(f"{f['klasse']}: {f['meldung']}"):
                continue
            self.gestoert = True
            if not self.fremd and not _NETZ.search(f["meldung"]):  # auch eine Anfrage ins Netz scheitert hier immer
                b = Befund("browser", "", **hier, mehr=f)
                b.satz = (f"{b.wo}: Die Datei {f['meldung']} lädt nicht" if f["klasse"] == "Datei" else
                          f"{b.wo}: {f['klasse']}: {f['meldung'][:300]}" + f" ({f['stelle']})" * bool(f["stelle"]))
                self.dazu((f["klasse"], f["meldung"]), b)
        if a.get("quer"):
            q = a["quer"]
            teile = [f"„{x['name']}“ ({x['wahl']})" for x in q["teile"]]
            erstes = q["teile"][0] if q["teile"] else {"wahl": "", "name": ""}
            b = Befund("quer", "", **hier, wahl=erstes["wahl"], name=erstes["name"], mehr=q)
            b.satz = (f"{b.wo}: Die Seite lässt sich um {q['px']} Pixel zur Seite schieben"
                      + (f"; über den Rand ragt {und(teile)}" if teile else ""))
            self.dazu(erstes["wahl"], b)
        for g in a.get("gebrochen", ()):  # Welle S132 (Kit-BL-808)
            b = Befund("wort", "", **hier, wahl=g["wahl"], name=g["wort"], mehr=g)
            b.satz = (f"{b.wo}: „{g['wort']}“ ({g['wahl']}) bricht ohne Trennstrich mitten durch, in „{g['vorn']}“ und "
                      f"„{g['wort'][len(g['vorn']):]}“")
            self.dazu(g["wahl"], b)
        for k in a.get("kontraste", ()):
            b = Befund("kontrast", "", **hier, wahl=k["wahl"], name=k["name"], mehr=k)
            b.satz = (f"{b.wo}: „{k['name']}“ ({k['wahl']}) hebt sich kaum ab, {_zahl(k['wert'])} zu 1: "
                      f"{k['schrift']} auf {k['grund']}. Nötig sind 4,5 zu 1, etwa mit {k['besser']}")
            self.dazu((k["schrift"], k["grund"]), b)
        if a.get("hell"):
            self.war_hell |= a["hell"]["seite"] > 0.5
            self.dunkel += [(hier, a["hell"]["grund"], f) for f in a["hell"]["teile"]]
        for v in a.get("durch", ()):  # Welle S124 (Kit-BL-785)
            b = Befund("durch", "", **hier, wahl=v["wahl"], name=v["name"], mehr=v)
            was = f"„{v['name']}“ ({v['wahl']})" if v["einzeln"] else v["wahl"]
            b.satz = (f"{b.wo}: {was} schwebt über der Seite und hat keinen eigenen Grund: Beim Rollen scheint ihr "
                      "Text durch die Schrift")
            self.dazu(v["wahl"], b)
        if druck:
            return  # was ein Knopf öffnet, darf etwas anderes verdecken
        for v in (*a.get("verdeckt", ()), *a.get("ende", ())):  # ende: Welle S124 (Kit-BL-788)
            b = Befund("verdeckt", "", **hier, wahl=v["wahl"], name=v["name"], mehr=v)
            b.satz = f"{b.wo}: „{v['name']}“ ({v['wahl']}) liegt immer unter {v['decke']}, auch wenn man rollt"
            self.dazu(v["wahl"], b)
        s = a.get("leiste")
        zu_hoch = s and s["anteil"] > LEISTE
        if zu_hoch:
            b = Befund("leiste", "", **hier, wahl=s["wahl"], name=s["name"], mehr=s)
            b.satz = (f"{b.wo}: {s['wahl']} klebt am Fenster und nimmt {round(s['anteil'] * 100)} % der Höhe, auch "
                      "beim Rollen")
            self.dazu(s["wahl"], b)
        if a.get("spruenge") and not zu_hoch:  # erst die Leiste: Wie viel ein Sprung frei hält, richtet sich nach ihr
            erster = a["spruenge"][0]
            b = Befund("sprung", "", **hier, wahl=erster["decke"], name=erster["name"],
                       mehr={"ziele": a["spruenge"], "hoch": max(x["hoch"] for x in a["spruenge"])})
            b.satz = (f"{b.wo}: Wer {und([x['ziel'] for x in a['spruenge']])} anspringt, sieht den Anfang nicht: „"
                      f"{erster['name']}“ liegt dann unter {erster['decke']} ({erster['hoch']} Pixel hoch)")
            self.dazu("sprung", b)

    def fertig(self):
        """Alle Befunde, die schwersten zuerst. Eine helle Fläche zählt nur auf einer Seite, die auch hell sein kann:
        Weiße Blätter auf einer immer dunklen Seite sind Absicht."""
        for hier, grund, f in self.dunkel if self.war_hell else ():
            b = Befund("hell", "", **hier, wahl=f["wahl"], name=f["name"], mehr=f | {"grund": grund})
            b.satz = f"{b.wo}: Die Seite ist dunkel ({grund}), und {f['wahl']} bleibt hell ({f['farbe']})"
            self.dazu(f["wahl"], b)
        hell = {f["farbe"] for _, _, f in self.dunkel} if self.war_hell else ()

        def zaehlt(b):
            if b.art in ("leiste", "verdeckt", "sprung"):
                return b.mehr.get("decke", b.wahl) not in self.schliessbar
            return not (b.art == "kontrast" and b.schema == "dark" and b.mehr["grund"] in hell)  # gehört zur Fläche
        return sorted(filter(zaehlt, self.alle.values()), key=lambda b: ARTEN.index(b.art))


def _fehlt(da, davor):
    """({Breite: [(art, ziel)]}, {(art, ziel): eine Breite, die es hat}): was dort nicht zu erreichen ist und in einer
    anderen schon. da: je Breite, was zu erreichen ist, davor: je Breite, was dort beim Laden versteckt war. Ein Verweis
    auf eine Stelle derselben Seite zählt nur, wenn mit ihm mindestens einer mehr fehlt. Auf dem Schmalen müssen dazu die
    meisten fehlen, oder hidden versteckt ihn, und er steht nicht am Rand (aside): Ein Inhaltsverzeichnis nur für den PC
    ist kein Fehler."""
    alle = {}
    for breite, dort in da.items():
        for k in dort:
            alle.setdefault(k, breite)
    stellen = [k for k in alle if k[0] == "link" and k[1].startswith("#")]
    raus = {}
    for breite, dort in da.items():
        weg = [k for k in alle if k not in dort]
        springt = [k for k in weg if k in stellen]
        ernst = [k for k in springt if alle[k] < breite or (e := davor[breite].get(k, {})).get("hidden")
                 or 2 * len(springt) > len(stellen) and not e.get("neben")]
        weg = [k for k in weg if k not in springt or k in ernst and len(ernst) > 1]
        if weg:
            raus[breite] = weg
    return raus, alle


def schau(blick, seite, speicher=None):
    """Alle Befunde zu einer Seite: in jeder Breite, hell und, wenn die Seite es kennt, dunkel, beim Laden und nach
    jedem Druck auf einen Knopf, zwei tief. speicher: was die Seite schon gespeichert hat."""
    s, da, davor, wege, luft = _Sammlung(blick.steht_da(FREMD)), {}, {}, {}, {}
    immer = ("erreichbar", "knoepfe", "quer", "kontraste", "hell")
    for breite in BREITEN:
        da[breite], davor[breite] = {}, {}
        for schema in ("light", "dark") if blick.steht_da(DUNKEL) else ("light",):
            def hin(klicks=(), druck="", messen=immer, noch=(), breite=breite, schema=schema):
                a = blick.ansicht(seite, breite, schema, klicks, messen, speicher, noch)
                s.aus(a, breite, schema, druck)
                for e in a.get("erreichbar", ()):
                    if e["sicht"]:
                        da[breite].setdefault((e["art"], e["ziel"]), e)
                        wege.setdefault((breite, e["art"], e["ziel"]), druck)
                    elif not klicks:
                        davor[breite].setdefault((e["art"], e["ziel"]), e)
                return a
            erst = hin(messen=(*immer, "verdeckt") + ("leiste",) * (breite == HANDY)
                       + ("spruenge", "luecke") * (breite in (HANDY, PC) and schema == "light")
                       + ("ende", "durch", "gebrochen") * (schema == "light"))
            luft.setdefault(breite, erst.get("luecke"))
            if not erst["handy"]:
                s.dazu("klein", Befund("klein", f"Handy: Der Seite fehlt {VIEWPORT}, und ein Handy zeigt sie winzig"))
            schon = {k["wahl"] for k in erst["knoepfe"]}
            klebt = {x["decke"] for x in (*erst.get("verdeckt", ()), *erst.get("spruenge", ()))}
            klebt |= {erst["leiste"]["wahl"]} if erst.get("leiste") else set()
            for k in erst["knoepfe"]:
                a = hin([k["wahl"]], k["name"], noch=klebt,
                        messen=immer + ("durch", "gebrochen") * (breite == HANDY and schema == "light"))
                s.schliessbar |= {x for x, da_ in a.get("noch", {}).items() if not da_}
                for neu in [x for x in a.get("knoepfe", ()) if x["wahl"] not in schon][:4] if schema == "light" else ():
                    hin([k["wahl"], neu["wahl"]], f"{k['name']}“ und „{neu['name']}")
    if blick.steht_da(STIL):  # ohne ihn sieht sie hier anders aus als beim Menschen
        return [b for b in s.fertig() if b.art in ("browser", "klein")]
    fehlt, alle = _fehlt(da, davor)
    if fehlt and not s.gestoert:
        breite = max(fehlt, key=lambda b: (len(fehlt[b]), b))
        weg, wo_da = fehlt[breite], alle[fehlt[breite][0]]
        zu = next((davor[breite][k] for k in weg if davor[breite].get(k, {}).get("zu")), {})
        namen = [da[alle[k]][k]["name"] for k in weg]
        mehr = {"breiten": [b for b in BREITEN if set(weg) & set(fehlt.get(b, ()))], "ziele": [k[1] for k in weg],
                "namen": namen, "da": wo_da, "druck": wege.get((wo_da, *weg[0]), ""), "zu": zu.get("zu") or "",
                "hidden": bool(zu.get("hidden")), "anders": zu.get("anders") or ""}
        warum = (f"; {mehr['zu']} {'trägt hidden' if mehr['hidden'] else 'ist versteckt'}, und nichts öffnet es"
                 if mehr["zu"] else "")
        namen = [f"„{n}“" for n in namen]
        satz = (f"{und([BREITEN[b][1] for b in mehr['breiten']])}: {und(namen)} {'ist' if len(namen) == 1 else 'sind'} "
                f"nicht zu erreichen, in der Breite {BREITEN[wo_da][1]} schon{warum}")
        s.dazu("breite", Befund("breite", satz, breite, wahl=mehr["zu"], name=mehr["namen"][0], mehr=mehr))
    weit, eng = luft.get(PC), luft.get(HANDY)
    if (weit and eng and weit["klebt"] and weit["px"] >= LUECKE and weit["px"] >= LUECKE_HANDY * max(eng["px"], 24)
            and weit["px"] > LUECKE_SONST * weit["abstand"]):
        satz = (f"PC: Zwischen {weit['wahl']} ({weit['hoch']} Pixel hoch) und „{weit['name']}“ bleiben {weit['px']} Pixel "
                f"leer, auf dem Handy {eng['px']}")
        s.dazu("luecke", Befund("luecke", satz, PC, wahl=weit["wahl"], name=weit["name"], mehr=weit | {"handy": eng["px"]}))
    return s.fertig()


@functools.lru_cache(maxsize=None)
def _saetze(seite, speicher=()):
    ordner, _, rest = seite.partition("/")
    with Browserblick(WURZEL / ordner) as blick:
        return [(b.art, b.satz) for b in schau(blick, rest, dict(speicher))]


def befunde(seite, *arten, speicher=None):
    """Die Sätze zu einer Seite, relativ zur Wurzel des Projekts, auf Wunsch nur zu diesen Arten, etwa
    befunde("src/index.html", "kontrast", "quer"). speicher: was sie im Browser schon gespeichert hat, {Schlüssel: Text};
    so sieht man auch eine Liste, in der etwas steht. Antwortet Firefox nicht, überspringt sie den Test: Am Code liegt
    das nicht."""
    try:
        alle = _saetze(seite, tuple(sorted((speicher or {}).items())))
        return [satz for art, satz in alle if not arten or art in arten]
    except KeinBrowser as e:
        import pytest
        pytest.skip(str(e))
