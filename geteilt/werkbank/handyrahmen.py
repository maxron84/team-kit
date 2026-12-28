"""Die App im Browser, so breit wie ein Handy (Skizze H, Welle S98, Kit-BL-692).

DER ANLASS
    Das Kit baut und prüft eine App in Flutter für ein Handy, 412 Punkte breit. Ohne virtuelles Handy öffnete
    `werkbank.py app` sie im Browser so breit wie das Fenster: Der Mensch probierte dort ein Programm für den
    Schreibtisch aus und beurteilte damit etwas anderes, als er bestellt und das Kit geprüft hatte.

WAS ES TUT
    Eine kleine Seite auf dieser Maschine zeigt die App in der Mitte des Fensters, in der Breite und höchstens der Höhe
    eines Handys. Die App selbst bleibt, wie sie ist, und behält ihre Adresse: Was sie speichert, bewahrt der Browser
    unter ihr auf, mit dem Rahmen und ohne ihn dasselbe. Am Projekt ändert sich nichts. `werkbank.py app --breit`
    lässt den Rahmen weg.
"""
import contextlib
import html
import http.server
import threading
import urllib.request

HOST = "127.0.0.1"
BREITE, HOEHE = 412, 915  # der Bildschirm, auf dem auch die Tests die App bedienen (flutterbruecke.HANDY)
MARKE = "handyrahmen der werkbank"  # daran erkennt _da den eigenen Rahmen unter seiner Adresse
SEITE = """<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="generator" content="{marke}">
<title>{titel}</title>
<style>
:root {{ color-scheme: light dark; --grund: #e7e9ec; --schrift: #3d434b; --rand: #1d2024; }}
@media (prefers-color-scheme: dark) {{ :root {{ --grund: #16181b; --schrift: #b4bac2; --rand: #4a5058; }} }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; min-height: 100vh; display: flex; flex-direction: column; align-items: center;
       justify-content: center; gap: 8px; background: var(--grund); color: var(--schrift);
       font: 14px/1.4 system-ui, sans-serif; }}
.handy {{ width: {breite}px; max-width: 100vw; height: min({hoehe}px, calc(100vh - 44px)); border-radius: 28px;
         overflow: hidden; background: #fff; box-shadow: 0 0 0 6px var(--rand), 0 8px 28px rgb(0 0 0 / .28); }}
iframe {{ display: block; width: 100%; height: 100%; border: 0; }}
p {{ margin: 6px 0 0; }}
a {{ color: inherit; }}
</style>
</head>
<body>
<div class="handy"><iframe src="{adresse}" title="{titel}" allow="clipboard-read; clipboard-write; fullscreen"></iframe>
</div>
<p>So breit wie auf einem Handy. <a href="{adresse}">Im ganzen Fenster</a></p>
<script>
const app = document.querySelector("iframe");
app.addEventListener("load", () => app.focus());
</script>
</body>
</html>
"""


def seite(adresse, titel="Die App"):
    """Die Seite um die App unter adresse."""
    return SEITE.format(marke=MARKE, titel=html.escape(titel), adresse=html.escape(adresse, quote=True), breite=BREITE,
                        hoehe=HOEHE)


def _da(port):
    """Ob unter dem Port schon ein Rahmen des Kits antwortet."""
    try:
        with urllib.request.urlopen(f"http://{HOST}:{port}/", timeout=3) as antwort:
            return MARKE.encode("utf-8") in antwort.read(4000)
    except (OSError, ValueError):
        return False


def laufende(port):
    """Die Adresse des Rahmens, den ein anderes Terminal unter port zeigt; leer ohne."""
    return f"http://{HOST}:{port}/" if _da(port) else ""


def starten(adresse, titel="Die App", port=0):
    """Zeigt die App unter adresse im Rahmen, solange dieser Prozess läuft; seine Adresse, leer, wenn es nicht geht. Ist
    port belegt, nimmt er einen freien: Gespeichert wird unter der Adresse der App, nicht unter seiner."""
    text = seite(adresse, titel).encode("utf-8")

    class Antwort(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            gut = self.path.split("?")[0] == "/"
            self.send_response(200 if gut else 404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(text) if gut else 0))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            if gut:
                self.wfile.write(text)

        def log_message(self, *_):  # nichts davon ins Terminal des Menschen
            pass

    for versuch in dict.fromkeys((port, 0)):
        with contextlib.suppress(OSError):
            server = http.server.ThreadingHTTPServer((HOST, versuch), Antwort)
            server.daemon_threads = True
            threading.Thread(target=server.serve_forever, daemon=True).start()
            return f"http://{HOST}:{server.server_address[1]}/"
    return ""
