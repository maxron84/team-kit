"""Consultant in Cline (K30, BL-37): Cline spricht über einen Vermittler mit LM Studio. Mit mitschnitt = true in
werkbank.toml hält der Vermittler jede Anfrage und Antwort für den Architekten fest, nur während der Entwicklung.

Im Kit seit Skizze H, Welle S7, in der Fassung von `Feld H` vor dem Käfig (K42): Entscheid des Owners vor S7,
wörtlich „Ohne Käfig“ — der Käfig bleibt in `Feld H`. Die Vorlage von werkbank.toml trägt die Tabelle
[consultant] nicht (Entscheid vor S5); ohne sie schreibt niemand mit.

Seit Welle S7c weist der Vermittler eine Anfrage ab, wenn Cline in einem anderen Ordner offen ist als dem Projekt: In
der Probe an K44 (2026-12-07) war Cline im Ordner des Kits offen, der Berater fand dort kein Briefing, suchte die
Kaskade selbst und committete in einem anderen Repo."""
import http.client
import http.server
import json
import os
import re
import sys
import threading
import time
import tomllib
import urllib.parse
from datetime import datetime
from pathlib import Path

import lmsteuerung
import openrouter
from modellwahl import MODELL_GROSS

PORT = 1235
CLINE_FENSTER = 73728  # wie LM Studio, lmsteuerung.FENSTER[MODELL_GROSS] (K40: 61440; Entscheid des Owners 2026-12-01)
ORDNER = "consultant"
HOECHSTENS = 4000
UMGEBUNG = re.compile(r"<environment_details>.*?</environment_details>", re.S)
# Clines Systemtext (Cline 4: im Block <env> die Zeile „4. Working Directory: <Ordner>“); ohne <env> die Zeile frei.
ORT_ENV = re.compile(r"<env>.*?Working Directory:[ \t]*([^\n]*?)[ \t]*\n.*?</env>", re.S)
ORT_FREI = re.compile(r"^[ \t]*(?:\d+\.[ \t]*)?(?:Current )?Working Directory:[ \t]*(\S[^\n]*?)[ \t]*$", re.M)
# Clines Bitte um eine Verdichtung kommt in der Rolle user wie der Mensch; im ersten Gespräch in `Feld J` (2026-12-08)
# stand sie im Mitschnitt als „Mensch“ (BL-389).
VERDICHTUNG = "Summarize this session for continuation"


class ConsultantFalsch(Exception):
    """werkbank.toml, Tabelle [consultant], passt nicht (Exit 3)."""


def mitschnitt(wurzel):
    """mitschnitt aus werkbank.toml, Tabelle [consultant] (K30): True oder False; ohne Datei, Tabelle oder Schlüssel
    False. Ein anderer Schlüssel, ein Wert, der nicht true oder false ist, oder eine kaputte Datei ist ein Fehler."""
    pfad = Path(wurzel) / "werkbank.toml"
    if not pfad.exists():
        return False
    try:
        tabelle = tomllib.loads(pfad.read_text(encoding="utf-8-sig")).get("consultant", {})
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as fehler:
        raise ConsultantFalsch(f"werkbank.toml nicht lesbar: {fehler}") from None
    if not isinstance(tabelle, dict):
        raise ConsultantFalsch("werkbank.toml: consultant ist keine Tabelle")
    falsch = [name for name in tabelle if name != "mitschnitt"]
    if falsch:
        raise ConsultantFalsch(f"werkbank.toml [consultant]: unbekannt: {', '.join(falsch)}")
    wert = tabelle.get("mitschnitt", False)
    if not isinstance(wert, bool):
        raise ConsultantFalsch(f"werkbank.toml [consultant]: mitschnitt = {wert!r}, erlaubt true oder false")
    return wert


def _kurz(text):
    """text ohne die Blöcke environment_details von Cline und ohne Leerraum an den Enden, gekürzt auf HOECHSTENS
    Zeichen und dann mit dem Zusatz (gekürzt)."""
    text = UMGEBUNG.sub("", text or "").strip()
    return text if len(text) <= HOECHSTENS else text[:HOECHSTENS] + " ... (gekürzt)"


def _inhalt(inhalt):
    """Der Text einer Nachricht: ein String, oder aus einer Liste je Teil mit type text dessen text, mit Zeilenende
    verbunden; sonst leer."""
    if isinstance(inhalt, str):
        return inhalt
    if isinstance(inhalt, list):
        return "\n".join(t["text"] for t in inhalt
                         if isinstance(t, dict) and t.get("type") == "text" and isinstance(t.get("text"), str))
    return ""


def cline_ordner(daten):
    """Der Ordner, in dem Cline offen ist, aus dem Systemtext einer Anfrage (daten: der Körper als dict; Rolle system
    oder developer), sonst None. Nur der Systemtext zählt: Eine Datei, die der Berater liest, kann denselben Satz
    tragen (Welle S7c)."""
    nachrichten = daten.get("messages") if isinstance(daten, dict) else None
    for nachricht in nachrichten if isinstance(nachrichten, list) else []:
        if isinstance(nachricht, dict) and nachricht.get("role") in ("system", "developer"):
            text = _inhalt(nachricht.get("content"))
            treffer = ORT_ENV.search(text) or ORT_FREI.search(text)
            if treffer and treffer.group(1).strip():
                return treffer.group(1).strip()
    return None


def _norm(ordner):
    return os.path.normcase(os.path.realpath(os.path.expanduser(str(ordner).strip())))


def gleicher_ordner(ordner, wurzel):
    """True, wenn ordner (wie Cline ihn nennt) die Wurzel des Projekts ist: nach Auflösen von ~, Verweisen und dem
    Schrägstrich am Ende, unter Windows ohne Unterschied in Groß- und Kleinschreibung. Ein Unterordner ist es nicht."""
    return _norm(ordner) == _norm(wurzel)


def frage(koerper):
    """(Rolle, Text) der letzten Nachricht aus dem Körper einer Anfrage an /v1/chat/completions (Bytes, JSON), der
    Text nach _kurz; ohne Nachricht oder bei kaputtem JSON ("", "")."""
    try:
        daten = json.loads(koerper or b"")
    except ValueError:
        return "", ""
    nachrichten = daten.get("messages") if isinstance(daten, dict) else None
    if not isinstance(nachrichten, list) or not nachrichten or not isinstance(nachrichten[-1], dict):
        return "", ""
    letzte = nachrichten[-1]
    return str(letzte.get("role") or ""), _kurz(_inhalt(letzte.get("content")))


def antwort(strom):
    """Die Antwort aus dem Körper einer Antwort (Bytes): je Zeile data: {...} des Stroms der content und je
    tool_calls Name und Argumente als [name] argumente, in der Folge des Stroms; ohne Strom der content aus
    choices[0].message eines JSON-Körpers. Das Denken (reasoning_content) fehlt. Der Text nach _kurz."""
    text = (strom or b"").decode("utf-8", "replace")
    teile, werkzeuge = [], {}
    for zeile in text.splitlines():
        zeile = zeile.strip()
        if not zeile.startswith("data:") or zeile[5:].strip() == "[DONE]":
            continue
        try:
            stueck = json.loads(zeile[5:])
        except ValueError:
            continue
        wahlen = stueck.get("choices") if isinstance(stueck, dict) else None
        for wahl in wahlen if isinstance(wahlen, list) else []:
            delta = wahl.get("delta") if isinstance(wahl, dict) else None
            if not isinstance(delta, dict):
                continue
            if isinstance(delta.get("content"), str):
                teile.append(delta["content"])
            aufrufe = delta.get("tool_calls")
            for aufruf in aufrufe if isinstance(aufrufe, list) else []:
                funktion = aufruf.get("function") if isinstance(aufruf, dict) else None
                if not isinstance(funktion, dict):
                    continue
                nr = str(aufruf.get("index", 0))
                name, argumente = werkzeuge.get(nr, ("", ""))
                werkzeuge[nr] = (name + str(funktion.get("name") or ""),
                                 argumente + str(funktion.get("arguments") or ""))
    if not teile and not werkzeuge:
        try:
            teile.append(str(json.loads(text)["choices"][0]["message"].get("content") or ""))
        except (ValueError, KeyError, IndexError, TypeError, AttributeError):
            pass
    return _kurz("".join(teile) + "".join(f"\n[{name}] {argumente}" for name, argumente in werkzeuge.values()))


def eintrag(zeit, rolle, frage_text, antwort_text):
    """Ein Eintrag im Mitschnitt (Markdown): Überschrift mit zeit, dann die Anfrage mit ihrer Rolle (user heißt Mensch,
    Clines Bitte um eine Verdichtung Cline (Verdichtung)) und die Antwort des Consultants, je als Absatz; ein leerer
    Teil als (leer)."""
    if rolle == "user":
        wer = "Cline (Verdichtung)" if (frage_text or "").startswith(VERDICHTUNG) else "Mensch"
    else:
        wer = rolle or "?"
    return f"## {zeit}\n\n**{wer}:** {frage_text or '(leer)'}\n\n**Consultant:** {antwort_text or '(leer)'}\n\n"


class _Vermittler(http.server.BaseHTTPRequestHandler):
    """Reicht jede Anfrage an ziel weiter und die Antwort Stück für Stück zurück (K30). Mit datei hält er jede
    Anfrage an .../chat/completions samt Antwort dort fest (eintrag, angehängt). Einen Rumpf in Stücken
    (Transfer-Encoding chunked) liest er ganz (HM-185); Server und Date schreibt er nicht dazu (HM-189). Der Pfad
    von ziel steht vor dem Pfad der Anfrage, https geht verschlüsselt. Mit schluessel geht es zu OpenRouter
    (lauf_entfernt): Authorization mit diesem Schlüssel statt Clines, im Körper einer Anfrage mit messages das
    Modell modell und nur Anbieter ohne Speichern und Training (openrouter.zusatz). Mit wurzel weist er eine Anfrage
    ab, deren Systemtext einen anderen Ordner nennt (_abweisen, Welle S7c)."""
    ziel = lmsteuerung.VORGABE_URL
    datei = None
    schluessel = None
    modell = None
    wurzel = None
    gemeldet = set()
    sperre = threading.Lock()
    WEG = ("host", "connection", "keep-alive", "content-length", "transfer-encoding", "accept-encoding", "date",
           "server")

    def log_message(self, format, *args):
        pass

    def send_error(self, code, message=None, explain=None):
        self.send_response_only(code, message)
        self.send_header("Content-Type", "text/html;charset=utf-8")
        self.send_header("Connection", "close")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(f"<html><body><h1>{code} {message or ''}</h1></body></html>\n".encode("utf-8"))
            self.wfile.flush()

    def _abweisen(self, ordner):
        """Cline ist in ordner offen, nicht in der Wurzel des Projekts (Welle S7c): Antwort 400 mit einer Meldung im
        JSON, die Cline zeigt, und einmal je Ordner dieselbe Zeile im Terminal; nichts geht weiter."""
        wurzel = os.path.realpath(self.wurzel)
        text = (f"Cline ist in {ordner} offen, der Berater gehört aber zu {wurzel}. Öffne in VSCodium oder VS Code "
                f"den Ordner {wurzel} (etwa: codium {wurzel}) und beginne dort in Cline eine neue Aufgabe.")
        with self.sperre:
            neu = ordner not in self.gemeldet
            self.gemeldet.add(ordner)
        if neu:
            sys.stderr.write(f"[consultant] {text}\n")
            sys.stderr.flush()
        daten = json.dumps({"error": {"message": text, "type": "invalid_request_error", "code": "falscher_ordner"}},
                           ensure_ascii=False).encode("utf-8")
        self.send_response_only(400, "Bad Request")
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(daten)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(daten)
        self.wfile.flush()

    def _strom_ereignis(self, ereignis):
        """Ein SSE-Ereignis (Zeilen ohne den trennenden Leerzeile): reasoning_content aus den
        data:-Zeilen streichen; alle anderen Zeichen bleiben."""
        zeilen = ereignis.split(b"\n")
        ergebnis = []
        for zeile in zeilen:
            if zeile.startswith(b"data:") and b"reasoning_content" in zeile:
                try:
                    daten = json.loads(zeile[5:])
                    if isinstance(daten, dict) and isinstance(daten.get("choices"), list):
                        for wahl in daten["choices"]:
                            delta = wahl.get("delta") if isinstance(wahl, dict) else None
                            if isinstance(delta, dict) and "reasoning_content" in delta:
                                del delta["reasoning_content"]
                    ergebnis.append(b"data: " + json.dumps(daten, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
                except (ValueError, KeyError):
                    ergebnis.append(zeile)
            else:
                ergebnis.append(zeile)
        return b"\n".join(ergebnis)

    def _weiter(self):
        if self.headers.get("Transfer-Encoding", "").lower() == "chunked":
            teile = []
            try:
                while True:
                    zeile = self.rfile.readline().strip()
                    if not zeile:
                        raise ValueError("EOF oder leere Chunk-Größenzeile")
                    groesse = int(zeile.split(b";")[0], 16)
                    if groesse == 0:
                        self.rfile.readline()
                        break
                    teile.append(self.rfile.read(groesse))
                    self.rfile.readline()
                koerper = b"".join(teile) or None
            except (ValueError, OSError):
                self.send_error(400, "Ungültiger chunked Rumpf")
                return
        else:
            laenge = int(self.headers.get("Content-Length") or 0)
            koerper = self.rfile.read(laenge) if laenge > 0 else None
        if koerper is not None:
            try:
                daten = json.loads(koerper)
            except (ValueError, UnicodeDecodeError):
                daten = None
            if isinstance(daten, dict) and isinstance(daten.get("messages"), list):
                ordner = cline_ordner(daten) if self.wurzel is not None else None
                if ordner and not gleicher_ordner(ordner, self.wurzel):
                    self._abweisen(ordner)
                    return
                if any(isinstance(n, dict) and n.get("role") == "assistant" and "reasoning_content" in n
                       for n in daten["messages"]):
                    for n in daten["messages"]:
                        if isinstance(n, dict) and n.get("role") == "assistant" and "reasoning_content" in n:
                            del n["reasoning_content"]
                    koerper = json.dumps(daten, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
                if self.schluessel:
                    daten["model"] = self.modell or daten.get("model")
                    daten["provider"] = openrouter.zusatz(None)["provider"]
                    koerper = json.dumps(daten, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        ort = urllib.parse.urlsplit(self.ziel)
        if ort.scheme == "https":
            verbindung = http.client.HTTPSConnection(ort.hostname, ort.port or 443, timeout=600)
        else:
            verbindung = http.client.HTTPConnection(ort.hostname, ort.port or 80, timeout=600)
        kopf = {k: v for k, v in self.headers.items() if k.lower() not in self.WEG}
        if self.schluessel:
            kopf = {k: v for k, v in kopf.items() if k.lower() != "authorization"}
            kopf["Authorization"] = f"Bearer {self.schluessel}"
        name = "OpenRouter" if self.schluessel else "LM Studio"
        try:
            verbindung.request(self.command, ort.path.rstrip("/") + self.path, body=koerper, headers=kopf)
            erg = verbindung.getresponse()
        except OSError as fehler:
            verbindung.close()
            sys.stderr.write(f"[consultant] {name} nicht erreichbar: {fehler}\n")
            self.send_error(502, f"{name} nicht erreichbar")
            return
        gesammelt = []
        try:
            self.send_response_only(erg.status, erg.reason)
            for name, wert in erg.getheaders():
                if name.lower() not in self.WEG:
                    self.send_header(name, wert)
            self.send_header("Connection", "close")
            self.end_headers()
            inhalt_typ = (erg.getheader("Content-Type") or "").lower()
            if "text/event-stream" in inhalt_typ:
                puffer = b""
                while True:
                    stueck = erg.read1(65536)
                    if not stueck:
                        break
                    puffer += stueck
                    gesammelt.append(stueck)
                    while b"\n\n" in puffer:
                        idx = puffer.index(b"\n\n")
                        ereignis = puffer[:idx]
                        puffer = puffer[idx + 2:]
                        self.wfile.write(self._strom_ereignis(ereignis) + b"\n\n")
                        self.wfile.flush()
                if puffer:
                    self.wfile.write(self._strom_ereignis(puffer))
                    self.wfile.flush()
            else:
                roh = b""
                while stueck := erg.read1(65536):
                    roh += stueck
                if "json" in inhalt_typ and b"reasoning_content" in roh:
                    try:
                        daten = json.loads(roh)
                        if isinstance(daten, dict) and isinstance(daten.get("choices"), list):
                            for wahl in daten["choices"]:
                                nachricht = wahl.get("message") if isinstance(wahl, dict) else None
                                if isinstance(nachricht, dict) and "reasoning_content" in nachricht:
                                    del nachricht["reasoning_content"]
                        roh = json.dumps(daten, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
                    except (ValueError, KeyError):
                        pass
                self.wfile.write(roh)
                self.wfile.flush()
                gesammelt.append(roh)
        except OSError:
            pass
        finally:
            verbindung.close()
        if self.datei and self.command == "POST" and self.path.split("?")[0].rstrip("/").endswith("/chat/completions"):
            rolle, text = frage(koerper)
            zeit = datetime.now().astimezone().isoformat(timespec="seconds")
            try:
                with self.sperre, open(self.datei, "a", encoding="utf-8", newline="\n") as f:
                    f.write(eintrag(zeit, rolle, text, antwort(b"".join(gesammelt))))
            except OSError as fehler:
                sys.stderr.write(f"[consultant] Mitschnitt nicht geschrieben: {fehler}\n")

    do_GET = do_POST = do_PUT = do_DELETE = do_OPTIONS = _weiter


def starte(ziel, datei=None, port=PORT, schluessel=None, modell=None, wurzel=None):
    """Der Vermittler auf 127.0.0.1:port im Hintergrund (K30), zu ziel (Basis von LM Studio), mit datei als
    Mitschnitt oder ohne (None); Port 0 heißt ein freier. Mit schluessel und modell zu OpenRouter (lauf_entfernt).
    Mit wurzel weist er ab, wenn Cline in einem anderen Ordner offen ist (Welle S7c). Den Kern hat _Vermittler, hier
    steht er nicht noch einmal (K31). Liefert den Server; beenden mit shutdown() und server_close(). Ist der Port
    belegt: OSError."""
    klasse = type("Vermittler", (_Vermittler,), {"ziel": ziel, "datei": datei, "schluessel": schluessel,
                                                 "modell": modell, "wurzel": wurzel, "gemeldet": set()})
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), klasse)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def _warten():
    """Wartet, bis Strg+C kommt."""
    while True:
        time.sleep(3600)


CLINE = Path.home() / ".cline" / "data" / "globalState.json"


def cline_abweichungen(pfad, port):
    """Was in Clines Einstellungen vom Vermittler abweicht (K32): pfad ist globalState.json von Cline. Richtig ist je
    Modus (Act, Plan) der Anbieter openai (OpenAI Compatible), die Model ID MODELL_GROSS und als Context Window Size
    die ganze Zahl CLINE_FENSTER, dazu die Base URL http://127.0.0.1:<port>/v1. Liefert je
    Abweichung eine Zeile Warnung: Cline <Feld>: <Wert dort als JSON>, richtig <Wert>; ist die Datei nicht lesbar oder
    kein JSON-Objekt, nur die Zeile Hinweis: Clines Einstellungen nicht lesbar: <pfad>. Wirft nicht."""
    try:
        daten = json.loads(Path(pfad).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        daten = None
    if not isinstance(daten, dict):
        return [f"Hinweis: Clines Einstellungen nicht lesbar: {pfad}"]
    basis, fenster = f"http://127.0.0.1:{port}/v1", CLINE_FENSTER
    soll = [("API Provider (Act)", daten.get("actModeApiProvider"), "openai", "OpenAI Compatible"),
            ("API Provider (Plan)", daten.get("planModeApiProvider"), "openai", "OpenAI Compatible"),
            ("Base URL", daten.get("openAiBaseUrl"), basis, basis),
            ("Model ID (Act)", daten.get("actModeOpenAiModelId"), MODELL_GROSS, MODELL_GROSS),
            ("Model ID (Plan)", daten.get("planModeOpenAiModelId"), MODELL_GROSS, MODELL_GROSS)]
    for modus in ("Act", "Plan"):
        info = daten.get(f"{modus.lower()}ModeOpenAiModelInfo")
        wert = info.get("contextWindow") if isinstance(info, dict) else None
        soll.append((f"Context Window Size ({modus})", wert, fenster, str(fenster)))
    return [f"Warnung: Cline {feld}: {json.dumps(wert, ensure_ascii=False)}, richtig {anzeige}"
            for feld, wert, richtig, anzeige in soll if type(wert) is not type(richtig) or wert != richtig]


def lauf(wurzel, warten=_warten):
    """Der Consultant (K30, BL-37): unter einer Sitzung mit LM Studio (sie startet den Server nur auf 127.0.0.1) das
    Modell MODELL_GROSS laden, den Vermittler auf 127.0.0.1:PORT starten, mit mitschnitt nach
    <Notizordner>/consultant/<Datum>-<Zeit>.md, die Einstellungen für Cline nennen (OpenAI Compatible, K32), je
    Abweichung in Clines Einstellungen unter CLINE eine Zeile (cline_abweichungen) und warten bis Strg+C. Danach ist
    der Vermittler weg, und die Sitzung räumt auf wie bei Strg+C (abbruch). Liefert (0, Meldung); wirft
    ConsultantFalsch, lmsteuerung.LmStudioFehler und OSError (Port belegt)."""
    datei = _datei(wurzel)
    url = os.environ.get("WERKBANK_URL") or lmsteuerung.VORGABE_URL
    with lmsteuerung.Sitzung(url=url) as sitzung:
        sitzung.modell(MODELL_GROSS)
        server = starte(url, datei, PORT, wurzel=wurzel)
        try:
            _ansage(server, datei)
            warten()
            sitzung.abbruch()
        except KeyboardInterrupt:
            sitzung.abbruch()
        finally:
            server.shutdown()
            server.server_close()
    return 0, "consultant beendet" + (f", Mitschnitt {datei}" if datei else "")


def lauf_entfernt(wurzel, warten=_warten):
    """Der Consultant über OpenRouter (Owner 2026-11-20: Zusatz zu lauf, nicht Ersatz, für eine Maschine ohne GPU):
    ohne LM Studio, ohne lokales Modell. Die Sitzung von openrouter prüft Modell (werkbank.toml [openrouter]),
    Schlüssel (OPENROUTER_API_KEY) und Rest; der Vermittler auf 127.0.0.1:PORT reicht an OpenRouter weiter, mit dem
    Schlüssel, dem Modell und nur Anbietern ohne Speichern und Training. Clines Einstellungen und der Mitschnitt
    bleiben wie bei lauf. Nach Strg+C nennt die Meldung den Verbrauch laut Konto (Rest vorher minus nachher; er kann
    nachlaufen). Liefert (0, Meldung); wirft ConsultantFalsch, openrouter.OpenRouterFalsch,
    openrouter.OpenRouterWeg und OSError (Port belegt)."""
    datei = _datei(wurzel)
    with openrouter.Sitzung(wurzel) as sitzung:
        server = starte(openrouter.URL, datei, PORT, schluessel=sitzung.schluessel, modell=sitzung.modell_id,
                        wurzel=wurzel)
        try:
            print(f"Weiter zu OpenRouter, Modell {sitzung.modell_id}; kein lokales Modell geladen", flush=True)
            _ansage(server, datei)
            warten()
        except KeyboardInterrupt:
            pass
        finally:
            server.shutdown()
            server.server_close()
        try:
            rest = openrouter.konto(sitzung.schluessel)[1]
            verbrauch = f", OpenRouter {sitzung.rest_usd - rest:.4f} USD laut Konto, Rest {rest:.2f} USD"
        except (openrouter.OpenRouterFalsch, openrouter.OpenRouterWeg) as fehler:
            verbrauch = f", Verbrauch bei OpenRouter unbekannt: {fehler}"
    return 0, "consultant beendet" + (f", Mitschnitt {datei}" if datei else "") + verbrauch


def _datei(wurzel):
    """Mit mitschnitt = true der Pfad des Mitschnitts <Notizordner>/consultant/<Datum>-<Zeit>.md, der Ordner
    angelegt; sonst None. Wirft ConsultantFalsch."""
    if not mitschnitt(wurzel):
        return None
    ordner = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen") / ORDNER
    ordner.mkdir(parents=True, exist_ok=True)
    return ordner / f"{datetime.now():%Y%m%d-%H%M%S}.md"


def _ansage(server, datei):
    """Die Einstellungen für Cline (OpenAI Compatible, K32), je Abweichung eine Zeile, der Mitschnitt, das Ende."""
    port = server.server_address[1]
    print(f"Cline: API Provider OpenAI Compatible, Base URL http://127.0.0.1:{port}/v1, "
          f"Model ID {MODELL_GROSS}, Context Window Size {CLINE_FENSTER}", flush=True)
    for zeile in cline_abweichungen(CLINE, port):
        print(zeile, flush=True)
    print(f"Mitschnitt: {datei}" if datei else "ohne Mitschnitt", flush=True)
    print("Ende mit Strg+C", flush=True)
