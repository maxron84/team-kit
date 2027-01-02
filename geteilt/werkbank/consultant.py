"""Consultant in Cline (K30, BL-37): Cline spricht über einen Vermittler mit LM Studio. Mit mitschnitt = true in
werkbank.toml hält der Vermittler jede Anfrage und Antwort für den Architekten fest, nur während der Entwicklung.

Im Kit seit Skizze H, Welle S7, in der Fassung von `Feld H` vor dem Käfig (K42): Entscheid des Owners vor S7,
wörtlich „Ohne Käfig“ — der Käfig bleibt in `Feld H`. Die Vorlage von werkbank.toml trägt die Tabelle
[consultant] nicht (Entscheid vor S5); ohne sie schreibt niemand mit.

Seit Welle S7c weist der Vermittler eine Anfrage ab, wenn Cline in einem anderen Ordner offen ist als dem Projekt: In
der Probe an K44 (2026-12-07) war Cline im Ordner des Kits offen, der Berater fand dort kein Briefing, suchte die
Kaskade selbst und committete in einem anderen Repo.

Seit Welle S19 (Kit-BL-430, BL-431) steht je Antwort eine Zeile im Terminal (Dauer, Token, Denken). Eine Anfrage ohne
Denkstufe bekommt zu LM Studio `medium` wie in der Werkbank, nach einer leeren Antwort an der Grenze einmal `low`; eine
solche Antwort meldet der Vermittler als WARNING mit dem Rat für Cline. Schreibt der Berater mit `editor` in den
Produktivcode, die Tests, `team/`, `TEAM.md` oder den Notizordner, meldet er das als WARNING und hängt der nächsten
Anfrage einen Hinweis an das Modell an. Gesperrt wird nichts (Entscheid des Owners vor S7: „Ohne Käfig“).

Seit Welle S37 (Kit-BL-463) fährt der Vermittler auf Freigabe des Menschen die Zeile, die `stand` nennt, selbst im
Terminal des Beraters (Fahrer, werkbank.py fahren). Der Owner, 2026-12-14: „Ich möchte jetzt eine Option über die Hook
oder wie auch immer, in der der Consultant die Option bei meiner Freigabe erhält, im Terminal die Befehle selbständig
auszuführen, das Terminalerlebnis für den Nutzer soll wie vorher gleich bleiben!“ und „Außerdem soll er den Verlauf
abklopfen und am Ende jeweils den Exit Code auswerten, verarbeiten, weiterverfahren, jeweils mit Haltepunkt oder auch
ganz ohne, bis die Kaskade jeweils durch ist.“ Cline 4.1.28 lässt einen Befehl des Beraters höchstens 30 Sekunden
laufen (im Modus backgroundExec; im Terminal von VS Code macht es nach 300 Sekunden ohne ihn weiter), und es handelt
nur auf eine Nachricht des Menschen. Darum fährt nicht Cline den Lauf, sondern der Vermittler: Er gibt die Sperre von
LM Studio ab, fährt die Zeile im Vordergrund seines Terminals (dieselbe Ausgabe, Strg+C hält dort nur den Lauf an),
nimmt Sperre und Modell danach wieder und hält bis dahin die nächste Anfrage des Beraters an; sie geht mit einem
Hinweis des Kits weiter: Exit, Verlauf im Protokoll, der nächste Schritt laut `stand`.

Seit Welle S50 sagt die erste Anfrage nach dem Start dem Berater, wie LM Studio bis eben war (Kit-BL-507), seit
Welle S52 jede weitere bis zum nächsten Lauf zur Erinnerung (Kit-BL-518); fährt er einen Befehl, der LM Studio steuert
oder pytest selbst fährt, sagt ihm die nächste, was dafür gilt (Kit-BL-508, Kit-BL-512).

Seit Welle S77c (Kit-BL-579) trägt der Hinweis nach einem Lauf, der nicht im normalen Gang endet, auch die Meldung des
Kits aus dem Terminal (die letzten Zeilen werkbank: … auf stderr). Im Terminal steht alles wie vorher; der Vermittler
liest stderr nur mit. Nach Kaskade 2 in `Feld M` endete der Frank-Fix mit Exit 3, der Hinweis sagte „Im Protokoll der
Werkbank steht dazu nichts Neues“, und der Berater suchte den Grund sechs Minuten im Code des Kits; im Terminal stand
er in einer Zeile."""
import contextlib
import hmac
import http.client
import http.server
import json
import os
import re
import secrets
import signal
import subprocess
import sys
import threading
import time
import tomllib
import urllib.parse
from datetime import datetime
from pathlib import Path
from typing import ClassVar

import bildmass
import cline_hook
import einstellungen
import kitpfade
import kurzfassung
import lmsteuerung
import lmzeiten
import meldung
import openrouter
import spezialist
import strom
import zugleich
from modellwahl import MODELL_GROSS

PORT = 1235
# wie LM Studio, lmsteuerung.FENSTER[MODELL_GROSS] (K40: 61440; Entscheid des Owners 2026-12-01: 73728); seit Welle
# S30 aus den Einstellungen (werkbank.py einstellen)
CLINE_FENSTER = lmsteuerung.FENSTER[MODELL_GROSS]
ORDNER = "consultant"
HOECHSTENS = 4000
UMGEBUNG = re.compile(r"<environment_details>.*?</environment_details>", re.S)
# Clines Systemtext (Cline 4: im Block <env> die Zeile „4. Working Directory: <Ordner>“); ohne <env> die Zeile frei.
ORT_ENV = re.compile(r"<env>.*?Working Directory:[ \t]*([^\n]*?)[ \t]*\n.*?</env>", re.S)
ORT_FREI = re.compile(r"^[ \t]*(?:\d+\.[ \t]*)?(?:Current )?Working Directory:[ \t]*(\S[^\n]*?)[ \t]*$", re.M)
# Clines Bitte um eine Verdichtung kommt in der Rolle user wie der Mensch; im ersten Gespräch in `Feld J` (2026-12-08)
# stand sie im Mitschnitt als „Mensch“ (BL-389).
VERDICHTUNG = "Summarize this session for continuation"
# Kit-BL-430: Cline schickt keine Denkstufe, und ohne sie dachte das Modell im Feld je Schritt 10000 bis 19000 Token,
# bis an die Grenze von max_tokens. Gemessen am 2026-12-12 an zwei kleinen Aufgaben: ohne Stufe 868 und 592 Denk-Token,
# medium 676 und 455 (beide Antworten richtig), low 454 und 185 (eine falsch). Darum medium wie die Werkbank, low nur
# nach einer leeren Antwort. WERKBANK_BERATER_DENKSTUFE setzt low, medium oder high; aus setzt keine.
DENKSTUFE = "medium"
DENKSTUFE_NACH_LEER = "low"
DENKSTUFEN = ("low", "medium", "high")
# Welle S133 (Kit-BL-811): Manchmal verrennt sich das Modell beim Denken und hört erst am Ende seines Fensters auf; in
# einer Probe zweimal nacheinander, je über acht Minuten, und die Antwort war leer. Dieselbe Anfrage gelang danach in
# einer Minute. Von 4544 guten Antworten aus echten Gesprächen mit Cline brauchte nur eine mehr als 4000 Token, der
# Auftrag für ein ganz neues Aussehen in der Probe 7179. Darum bricht der Vermittler erst weit darüber ab (Zeichen, rund
# 13700 Token, gut zwei Minuten) und fragt gleich noch einmal, mit weniger Denken. Wer high wählt, will langes Denken;
# dort bricht er nicht ab.
DENKGRENZE = 50000
WENIGER_DENKEN = {"medium": "low", "low": "none"}
# Kit-BL-431: Clines Werkzeug, das Dateien schreibt (Cline 4.1.28: editor mit path, old_text, new_text).
SCHREIBEND = ("editor",)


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


def _stuecke(text):
    """Die JSON-Stücke einer Antwort: je data:-Zeile des Stroms eines; ohne Strom der JSON-Körper als ein Stück, seine
    choices[].message als delta."""
    stuecke = []
    for zeile in text.splitlines():
        zeile = zeile.strip()
        if not zeile.startswith("data:") or zeile[5:].strip() == "[DONE]":
            continue
        try:
            stuecke.append(json.loads(zeile[5:]))
        except ValueError:
            continue
    if stuecke:
        return stuecke
    try:
        daten = json.loads(text)
    except ValueError:
        return []
    if not isinstance(daten, dict):
        return []
    wahlen = [{"delta": w.get("message") if isinstance(w.get("message"), dict) else {},
               "finish_reason": w.get("finish_reason")}
              for w in (daten.get("choices") if isinstance(daten.get("choices"), list) else []) if isinstance(w, dict)]
    return [{"choices": wahlen, "usage": daten.get("usage")}]


def auswertung(strom):
    """Was eine Antwort trug (Kit-BL-430, BL-431), aus ihrem Körper (Bytes, Strom oder JSON), samt Denken: text (der
    content), denken (Zeichen in reasoning_content oder reasoning), grund (der letzte finish_reason), aus_token und
    denk_token (aus usage, sonst None) und aufrufe (je Werkzeugaufruf Name und Argumente als Text, in der Folge)."""
    lage = {"text": "", "denken": 0, "grund": None, "aus_token": None, "denk_token": None, "aufrufe": []}
    teile, werkzeuge = [], {}
    for stueck in _stuecke((strom or b"").decode("utf-8", "replace")):
        if not isinstance(stueck, dict):
            continue
        nutzung = stueck.get("usage")
        if isinstance(nutzung, dict):
            lage["aus_token"] = nutzung.get("completion_tokens")
            details = nutzung.get("completion_tokens_details")
            if isinstance(details, dict):
                lage["denk_token"] = details.get("reasoning_tokens")
        for wahl in stueck.get("choices") if isinstance(stueck.get("choices"), list) else []:
            if not isinstance(wahl, dict):
                continue
            delta = wahl.get("delta")
            if isinstance(delta, dict):
                if isinstance(delta.get("content"), str):
                    teile.append(delta["content"])
                for feld in ("reasoning_content", "reasoning"):
                    if isinstance(delta.get(feld), str):
                        lage["denken"] += len(delta[feld])
                aufrufe = delta.get("tool_calls")
                for aufruf in aufrufe if isinstance(aufrufe, list) else []:
                    funktion = aufruf.get("function") if isinstance(aufruf, dict) else None
                    if not isinstance(funktion, dict):
                        continue
                    nr = str(aufruf.get("index", 0))
                    name, argumente = werkzeuge.get(nr, ("", ""))
                    werkzeuge[nr] = (name + str(funktion.get("name") or ""),
                                     argumente + str(funktion.get("arguments") or ""))
            if wahl.get("finish_reason"):
                lage["grund"] = wahl["finish_reason"]
    lage["text"] = "".join(teile)
    lage["aufrufe"] = list(werkzeuge.values())
    return lage


def leer_an_der_grenze(lage):
    """Kit-BL-430: Die Antwort endete an max_tokens (finish_reason length) ohne Text und ohne Werkzeugaufruf: Das
    Modell hat bis an die Grenze gedacht, Cline bekommt nichts und meldet „cut off“."""
    return lage["grund"] == "length" and not lage["text"].strip() and not lage["aufrufe"]


def stumm(lage):
    """Welle S135 (Kit-BL-837): Die Nachricht ist von selbst zu Ende, ohne Text und ohne Werkzeugaufruf. In einer Probe
    dachte das Modell nach einem Halt zwei Minuten lang und schrieb dann nichts; Cline zeigt dafür nur einen Fehler."""
    return lage["grund"] == "stop" and not lage["text"].strip() and not lage["aufrufe"]


def denkstufe(umgebung=None):
    """Die Denkstufe für eine Anfrage ohne eigene (Kit-BL-430): WERKBANK_BERATER_DENKSTUFE, wenn low, medium oder high;
    None bei aus; sonst DENKSTUFE."""
    wert = ((os.environ if umgebung is None else umgebung).get("WERKBANK_BERATER_DENKSTUFE") or "").strip().lower()
    if wert == "aus":
        return None
    return wert if wert in DENKSTUFEN else DENKSTUFE


def _relativ(pfad, wurzel):
    """pfad (wie im Werkzeugaufruf, absolut oder relativ zur Wurzel) relativ zur Wurzel mit `/`; None, wenn er außerhalb
    des Projekts liegt."""
    pfad = str(pfad or "").strip().replace("\\", "/")
    if not pfad:
        return None
    if os.path.isabs(pfad):
        try:
            pfad = Path(os.path.realpath(pfad)).relative_to(os.path.realpath(wurzel)).as_posix()
        except ValueError:
            return None
    teile = [t for t in pfad.split("/") if t not in ("", ".")]
    if not teile or ".." in teile:
        return None
    return "/".join(teile)


def bau_bereich(pfad, wurzel, umgebung=None):
    """Kit-BL-431: (Pfad relativ zur Wurzel, Bereich), wenn ein Schreiben an pfad in einen Teil des Projekts geht, den
    der Berater laut Briefing nie ändert: Produktivcode, Tests, weiterer Code, team/, TEAM.md, Notizordner; sonst
    None, auch für einen Pfad außerhalb des Projekts (eine Wegwerf-Kopie unter /tmp ist erlaubt). Im Notizordner
    gehören ihm der Auftrag für Entwürfe und was das Hausmodell zum gewählten schrieb: In der Probe rügte ihn der
    Vermittler auch dafür, und er schrieb und löschte im Kreis (Welle S132, Kit-BL-801)."""
    rel = _relativ(pfad, wurzel)
    if rel is None:
        return None
    umgebung = os.environ if umgebung is None else umgebung
    notizen = _relativ(umgebung.get("WERKBANK_NOTIZEN") or "notizen", wurzel)
    bereiche = [(kitpfade.produktivcode(), "den Produktivcode"), (kitpfade.testordner(), "die Tests")]
    bereiche += [(w, "den weiteren Code") for w in kitpfade.weiterer_code()]
    bereiche += [("team", "team/"), ("TEAM.md", "TEAM.md")]
    if notizen and not re.fullmatch(rf"{re.escape(notizen)}/{spezialist.ORDNER}/.+\.md", rel):
        bereiche.append((notizen, "den Notizordner"))
    for ordner, name in bereiche:
        if rel.casefold() == ordner.casefold() or kitpfade.unter(rel, ordner):
            return rel, name
    return None


def schreibende_aufrufe(lage, wurzel, umgebung=None):
    """Kit-BL-431: je Aufruf von SCHREIBEND in lage, dessen path in einen Bau-Bereich geht (bau_bereich), (Pfad,
    Bereich), jeder Pfad einmal."""
    funde = []
    for name, argumente in lage["aufrufe"]:
        if name not in SCHREIBEND:
            continue
        try:
            daten = json.loads(argumente or "{}")
        except ValueError:
            continue
        treffer = bau_bereich(daten.get("path") if isinstance(daten, dict) else None, wurzel, umgebung)
        if treffer and treffer not in funde:
            funde.append(treffer)
    return funde


def hinweis_an_das_modell(funde):
    """Kit-BL-431: Der Hinweis, den der Vermittler der nächsten Anfrage anhängt, nachdem der Berater in einen
    Bau-Bereich geschrieben hat."""
    pfade = ", ".join(p for p, _ in funde)
    bereiche = ", ".join(dict.fromkeys(b for _, b in funde))
    return (f"[Hinweis des Kits] Dein Aufruf editor schreibt in {pfade}. Laut Briefing (Deine Grenzen) änderst du "
            f"{bereiche} nie: Das baut der Loop. Hat der Mensch es nicht ausdrücklich verlangt, mach die Änderung "
            f"rückgängig (git restore <Pfad>, eine neue Datei löschen) und sag es ihm.")


# Welle S50 (Kit-BL-508): Im Feld lud der Berater das Modell ein zweites Mal, während sein eigenes geladen war; neben
# seinem passte keins auf die Karte (cudaMalloc failed: out of memory, SIGABRT). Diese Meldung nannte er dreimal als
# Ursache dessen, was der Owner beim Ausprobieren sah; dabei war LM Studio da aus (Kit-BL-507). Am Abend davor hatte
# er sein eigenes Modell über die Schnittstelle von LM Studio entladen und wieder geladen.
LM_STUDIO_SELBST = ("[Hinweis des Kits] Dein Befehl lädt oder entlädt ein Modell in LM Studio oder startet oder stoppt "
                    "den Server (Kit-BL-508). Das tust du nicht: LM Studio steuert nur das Kit, und du läufst selbst "
                    "darauf. Neben deinem passt kein zweites Modell auf die Karte; das Laden bricht dann ab (etwa "
                    "SIGABRT oder out of memory), und das liegt an deinem Versuch, nicht am Programm des Projekts. "
                    "Entladen nimmt dir dein Modell. Wie ein Programm mit LM Studio umgeht, probiert der Mensch aus.")
# Welle S50 (Kit-BL-512): Seit S48 fährt der Berater die Tests nur mit werkbank.py suite; im Feld fuhr er pytest im
# Projektordner, fand dort zwei Tests rot, die eine Datei des Menschen mitlasen, und suchte zehn Minuten nach dem Grund.
PYTEST_SELBST = ("[Hinweis des Kits] Die Tests des Projekts fährst du mit werkbank.py suite, nicht mit pytest selbst "
                 "(Kit-BL-502, BL-512): Im Projektordner liest pytest auch, was git nicht kennt, etwa eine Datei, die "
                 "der Mensch beim Ausprobieren anlegte; dann ist dort rot, was in der Kopie des Kits grün ist. Davon "
                 "löschst und verschiebst du nichts.")
# Welle S118 (Kit-BL-758): Im Feld suchte der Berater elfmal in einer Kaskade so nach mehreren Wörtern und fand nie
# etwas, auch nicht den Fund im Beutebuch, den er suchte; dass es an der Suche lag, merkte er nicht.
SUCHE_WOERTLICH = ("[Hinweis des Kits] Dein git grep suchte das Zeichen | wörtlich, nicht eins von mehreren Wörtern "
                   "(Kit-BL-758): Dass es nichts fand, sagt nichts. Mehrere Wörter auf einmal sucht "
                   "git grep -nE 'eins|zwei' -- <Datei>. Brauchst du die Antwort noch, such so noch einmal.")
# Welle S121 (Kit-BL-775): Im Feld suchte der Berater viermal in einem Plan, der noch nicht committet war. git grep sieht
# ihn dann nicht; einmal hielt er einen Text darum für verloren und verwarf den Plan.
SUCHE_UNBEKANNT = ("[Hinweis des Kits] Dein git grep hat {pfade} nicht angesehen (Kit-BL-775): Die Datei ist noch nicht "
                   "committet, und Git sucht nur, was es kennt. Dass es dort nichts fand, sagt nichts. Mit --untracked "
                   "sieht es auch sie: git grep -nE --untracked 'eins|zwei' -- <Datei>.")
# Welle S129 (Kit-BL-800): Im Feld las der Berater stand mit | head -12. Die Frage, ob er selbst fahren soll, steht am
# Ende; er riet und gab dem Owner einen falschen Befehl. „Du hast mir nicht vorgeschlagen, die Kaskade automatisch laufen
# zu lassen.“ In drei Wochen kürzte er stand 25-mal und las es danach dreimal ganz.
STAND_GEKUERZT = ("[Hinweis des Kits] Du hast stand gekürzt (Kit-BL-800). Was jetzt kommt, steht an seinem Ende: der "
                  "nächste Schritt, die Frage an den Menschen und sein Befehl. Ruf stand noch einmal auf, ohne head und "
                  "tail, bevor du ihm schreibst.")
# Welle S131 (Kit-BL-804): An zwei Tagen schrieb der Owner viermal nur „TL;DR“, jedes Mal nach einer Nachricht mit 160 bis
# 365 Wörtern und einer Frage. Für Fragen galt die Regel im Briefing nicht. Jetzt gilt sie für jede Nachricht, denn
# „ab 120 Wörtern“ hielt das Modell seltener ein als „jede“. Ab LANG_AB Wörtern holt das Kit eine fehlende nach
# (kurzfassung.py), und gelingt das nicht, geht dieser Hinweis mit der nächsten Anfrage.
LANG_AB = 120
OHNE_TLDR = ("[Hinweis des Kits] Deine letzte Nachricht an den Menschen war lang und hatte kein TL;DR (Kit-BL-804). "
             "Wiederhole sie nicht und entschuldige dich nicht. Ab jetzt beginnt jede Nachricht an ihn mit **TL;DR** in "
             "höchstens fünf Zeilen, auch die Frage steht darin; darunter kommt **Ausführlich**.")


# Welle S105 (Kit-BL-714): In der Sprachrunde schrieb der Berater dreimal englische Sätze, jedes Mal nach einem
# misslungenen Aufruf, dessen Ausgabe Englisch war; das Briefing verlangt Deutsch auch zwischen den Aufrufen.
NUR_ENGLISCH = frozenset("""the and is are this that these it of to for with from now let i'll i will have has been
    be you your my not but there which should would can file files""".split())
NUR_DEUTSCH = frozenset("""der das den dem ein eine einen und ist sind nicht ich du dein deine es mit für auf im von
    zu als wird jetzt noch auch dann oder wenn schreibe prüfe lese""".split())
ENGLISCH = ("[Hinweis des Kits] Deine letzte Nachricht an den Menschen war Englisch (Kit-BL-714). Er liest jede, auch "
            "die zwischen deinen Werkzeugaufrufen: Schreib ab jetzt wieder Deutsch. Wiederhole sie nicht.")


def ist_englisch(text):
    """Ob eine Nachricht des Beraters Englisch ist: mindestens vier Wörter aus NUR_ENGLISCH und mehr als doppelt so
    viele wie aus NUR_DEUTSCH. Code in Zäunen und Backticks zählt nicht, Zitate in „…“ auch nicht."""
    satz = re.sub(r"```.*?```|`[^`]*`|„[^“]*“", " ", text or "", flags=re.S)
    woerter = re.findall(r"[a-zäöüß']+", satz.lower())
    englisch, deutsch = (sum(w in liste for w in woerter) for liste in (NUR_ENGLISCH, NUR_DEUTSCH))
    return englisch >= 4 and englisch > 2 * deutsch


def ohne_tldr(text, nachrichten=()):
    """Kit-BL-804: ob eine Nachricht an den Menschen über LANG_AB Wörter hat und kein TL;DR. Befehle in Zäunen zählen
    nicht, und auch keine Zeile, die so in der Ausgabe eines Befehls stand: Vorlagen des Kits gibt er wörtlich weiter."""
    if re.search(r"TL;? ?DR", text or "", re.I):
        return False
    ausgaben = "\n".join(_inhalt(n.get("content")) for n in [n for n in nachrichten or () if isinstance(n, dict)
                                                             and n.get("role") == "tool"][-6:])
    eigene = [z for z in re.sub(r"```.*?```", "", text or "", flags=re.S).splitlines()
              if z.strip() and z.strip() not in ausgaben and json.dumps(z.strip(), ensure_ascii=False)[1:-1] not in ausgaben]
    return len(" ".join(eigene).split()) > LANG_AB


def befehle(lage):
    """Welle S50: die Befehlszeilen der Werkzeugaufrufe in lage, aus commands (run_commands) oder command
    (execute_command), in der Folge."""
    zeilen = []
    for _, argumente in lage["aufrufe"]:
        try:
            daten = json.loads(argumente or "{}")
        except ValueError:
            continue
        if not isinstance(daten, dict):
            continue
        werte = daten.get("commands")
        werte = werte if isinstance(werte, list) else [daten.get("command")]
        zeilen += [ohne_text(w) for w in werte if isinstance(w, str)]
    return zeilen


_LEGACY = re.compile(rf"""(?:^|[\s"'(,:/]){kitpfade.LEGACY}(?![\w.-])""")


def am_alten_projekt(nachrichten, lage, wurzel):
    """Welle S125 (Kit-BL-790): ob es in einer Antwort (lage, auswertung) um das alte Projekt unter legacy/ geht: Sie
    sieht dort nach, oder sie liest, was ihr letzter Aufruf davor dort fand. Danach steht ihr Strom in der Aufstellung.
    Was sie daraus schreibt, etwa den Auftrag, gehört zu den Gesprächen. Hat das Projekt einen eigenen Ordner dieses
    Namens, zählt nur der Befehl des Kits."""
    letzte = next((n for n in reversed(nachrichten if isinstance(nachrichten, list) else [])
                   if isinstance(n, dict) and n.get("role") == "assistant"), {})
    davor = letzte.get("tool_calls")
    funktionen = [a["function"] for a in (davor if isinstance(davor, list) else [])
                  if isinstance(a, dict) and isinstance(a.get("function"), dict)]
    aufrufe = [*lage["aufrufe"], *((str(f.get("name") or ""), str(f.get("arguments") or "")) for f in funktionen)]
    zeilen = befehle({"aufrufe": aufrufe})
    if any(f"werkbank.py {kitpfade.LEGACY}" in z for z in zeilen):
        return True
    zeilen += [argumente for name, argumente in aufrufe if name == "read_files"]
    return bool(wurzel) and any(_LEGACY.search(z) for z in zeilen) and kitpfade.altes_projekt(wurzel)


# Der Text hinter einem Befehl, wie ihn kitpfade.mit_text druckt: ein Heredoc, unter Windows ein Here-String
_HEREDOC = re.compile(r"""(?ms)^([^\n]*?)(?<!<)<<-?[ \t]*(['"]?)([A-Za-z_]\w*)\2([^\n]*)\n.*?(?:^[ \t]*\3[ \t]*$|\Z)""")
_HERESTRING = re.compile(r"""(?ms)^([^\n]*?)@(['"])[ \t]*\n.*?^\2@([^\n]*)""")
_SCHALE = re.compile(r"(?i)(?:\S*/)?(?:(?:ba|da|z)?sh|pwsh|powershell|iex)(?:\.exe)?(?:\s|$)")


def ohne_text(zeile):
    """Welle S121 (Kit-BL-774): die Befehlszeile ohne den Text, den ein Befehl daraus liest, etwa die Antwort hinter
    fakten --antwort: Steht darin pytest, fährt es niemand. Liest ihn eine Shell, bleibt er, denn dann läuft er."""
    def kurz(ganz, vorn, hinten):
        dahinter = [b for teil in re.findall(r"\|([^;&|]*)", hinten) for b in einfache_befehle(teil)]
        schale = any(_SCHALE.match(b) for b in einfache_befehle(vorn)[-1:] + dahinter)
        return ganz if schale else f"{vorn}<text>{hinten}"
    zeile = _HEREDOC.sub(lambda m: kurz(m.group(), m.group(1), m.group(4)), zeile)
    return _HERESTRING.sub(lambda m: kurz(m.group(), m.group(1), m.group(3)), zeile)


def einfache_befehle(zeile):
    """Welle S50: die einfachen Befehle einer Befehlszeile, getrennt an ;, &, |, Zeilenende, Backtick und $(, vorn
    ohne Zuweisungen, time, timeout, env und sudo."""
    teile = []
    for teil in re.split(r"[;&|\n`]|\$\(", zeile):
        teil = teil.strip().lstrip("({!").strip()
        while True:
            m = re.match(r"(?:[A-Za-z_]\w*=\S*|time|timeout\s+\S+|env(?:\s+-u\s+\S+)*|sudo|then|do|else)\s+", teil)
            if not m:
                break
            teil = teil[m.end():]
        if teil:
            teile.append(teil)
    return teile


def steuert_lm_studio(zeile):
    """Kit-BL-508: ob die Befehlszeile ein Modell in LM Studio lädt oder entlädt oder den Server startet oder stoppt:
    lms load, unload, server start oder stop, oder curl, wget oder Invoke-RestMethod (Welle S114) an eine lokale Adresse,
    deren Pfad auf /load oder /unload endet."""
    for befehl in einfache_befehle(zeile):
        if re.match(r"lms(?:\.exe)?\s+(?:load|unload|server\s+(?:start|stop))\b", befehl):
            return True
        if (re.match(r"(?i)(?:curl|wget|irm|iwr|invoke-(?:restmethod|webrequest))\b", befehl)
                and re.search(r"(?:localhost|127\.0\.0\.1)[^\s'\"]*/(?:un)?load\b", befehl)):
            return True
    return False


def faehrt_pytest(zeile):
    """Kit-BL-512: ob die Befehlszeile pytest selbst fährt (pytest, python3 -m pytest), nicht über werkbank.py suite."""
    return any(re.match(r"(?:(?:python3?|py)(?:\s+-[A-Za-z]+)*\s+-m\s+)?pytest\b", befehl)
               for befehl in einfache_befehle(zeile))


# Ein Aufruf von git grep bis zum nächsten |, ; oder & außerhalb von Anführungszeichen
_GIT_GREP = re.compile(r"""\bgit(?:\s+--no-pager)?\s+grep\b((?:'[^'\n]*'|"[^"\n]*"|[^'"|;&\n])*)""")
_IN_ZEICHEN = re.compile(r"""'[^'\n]*'|"[^"\n]*\"""")


def sucht_woertlich(zeile):
    """Kit-BL-758: ob ein git grep in der Befehlszeile Wörter mit | verbindet, ohne -E oder -P: Dann ist | ein Zeichen
    wie jedes andere. Mit Leerzeichen daneben ist es eine Zeile einer Tabelle, mit \\ davor gewollt."""
    for m in _GIT_GREP.finditer(zeile):
        schalter = _IN_ZEICHEN.sub(" ", m.group(1))
        if re.search(r"(?<!\S)(?:-[A-Za-z]*[EPF]|--(?:extended|perl)-regexp\b|--fixed-strings\b)", schalter):
            continue
        if any(re.search(r"[^\\\s|]\|[^\s|]", wort[1:-1]) for wort in _IN_ZEICHEN.findall(m.group(1))):
            return True
    return False


def sucht_unbekanntes(zeile, wurzel):
    """Kit-BL-775: die Dateien und Ordner hinter dem -- eines git grep, die es im Projekt gibt, die Git aber nicht kennt;
    ohne solche, mit --untracked, --no-index oder --cached und nach einem git add in derselben Zeile keine."""
    unbekannt = []
    for m in _GIT_GREP.finditer(zeile):
        vorn, strich, hinten = m.group(1).partition(" -- ")
        if not strich or re.search(r"(?<!\S)--(?:untracked|no-index|cached)\b", _IN_ZEICHEN.sub(" ", vorn)) \
                or re.search(r"\bgit\s+add\b", zeile[:m.start()]):
            continue
        for wort in dict.fromkeys(w.strip("'\"") for w in hinten.split()):
            if not re.search(r"[*?<>:]|^-|^$", wort) and (Path(wurzel) / wort).exists() and wort not in unbekannt:
                r = subprocess.run(["git", "-C", str(wurzel), "ls-files", "--", wort], capture_output=True, text=True,
                                   encoding="utf-8", errors="replace")
                unbekannt += [wort] if r.returncode == 0 and not r.stdout.strip() else []
    return unbekannt


_STAND_TEIL = re.compile(r"(?i)\bwerkbank\.py\s+stand\b(?:\d?>&\d|[^|;&\n])*"
                         r"\|\s*(head|tail|select(?:-object)?)\b([^|;&\n]*)")
# stand hat meist 18 Zeilen, selten über 30; der nächste Schritt bis zum Befehl sind die letzten, bis zu 11
STAND_ZEILEN, STAND_ENDE = 40, 12


def kuerzt_stand(zeile):
    """Kit-BL-800: ob die Befehlszeile stand so kürzt (head, tail, Select-Object), dass von seinem Ende etwas fehlt."""
    for art, rest in _STAND_TEIL.findall(zeile):
        zahl = int((re.findall(r"\d+", rest) or ["10"])[0])
        if zahl < (STAND_ENDE if art.lower() == "tail" or "-last" in rest.lower() else STAND_ZEILEN):
            return True
    return False


def _anhaengen(nachricht, text):
    """text an den Inhalt der Nachricht anhängen: an einen Text mit Leerzeile, an eine Liste als neues Textstück."""
    inhalt = nachricht.get("content")
    if isinstance(inhalt, list):
        nachricht["content"] = inhalt + [{"type": "text", "text": text}]
    else:
        nachricht["content"] = (f"{inhalt}\n\n" if inhalt else "") + text


def eintrag(zeit, rolle, frage_text, antwort_text):
    """Ein Eintrag im Mitschnitt (Markdown): Überschrift mit zeit, dann die Anfrage mit ihrer Rolle (user heißt Mensch,
    Clines Bitte um eine Verdichtung Cline (Verdichtung)) und die Antwort des Consultants, je als Absatz; ein leerer
    Teil als (leer)."""
    if rolle == "user":
        wer = "Cline (Verdichtung)" if (frage_text or "").startswith(VERDICHTUNG) else "Mensch"
    else:
        wer = rolle or "?"
    return f"## {zeit}\n\n**{wer}:** {frage_text or '(leer)'}\n\n**Consultant:** {antwort_text or '(leer)'}\n\n"


# Welle S49 (Kit-BL-506): Der Owner am 2026-12-17: „außerdem möchte ich Timestamps in Cline haben.“ Cline 4.1.28 zeigt
# zu einer Nachricht keine Zeit und hat dafür keine Einstellung. Der Vermittler setzt vor jede Antwort des Beraters mit
# Text Datum und Uhrzeit, in eine eigene Zeile. Aus dem Verlauf, den Cline mit der nächsten Anfrage schickt, nimmt er
# sie wieder heraus, bevor das Modell ihn sieht: So ahmt das Modell den Stempel nicht nach.
STEMPEL = re.compile(r"\A\s*`\d{2}\.\d{2}\. \d{2}:\d{2}`\s+")


def stempel():
    """Der Zeitstempel vor einer Antwort des Beraters: Datum und Uhrzeit des Rechners in Backticks, dann eine
    Leerzeile, etwa `17.12. 18:05` (Kit-BL-506)."""
    return f"`{time.strftime('%d.%m. %H:%M')}`\n\n"


def zeit_an():
    """Ob der Vermittler die Antworten stempelt: ja, außer mit WERKBANK_BERATER_ZEIT=aus (Kit-BL-506). Die Tests von
    vor Welle S49 prüfen den Strom ohne Stempel; ihre conftest schaltet ihn ab."""
    return os.environ.get("WERKBANK_BERATER_ZEIT", "").strip().lower() not in ("aus", "0", "nein", "off")


def ohne_stempel(inhalt):
    """(der Inhalt einer Nachricht des Beraters ohne den Zeitstempel vorn, ob einer dort stand): ein Text, oder eine
    Liste, deren erstes Textstück ihn trägt (Kit-BL-506)."""
    if isinstance(inhalt, str):
        neu = STEMPEL.sub("", inhalt, count=1)
        return neu, neu != inhalt
    if isinstance(inhalt, list):
        for i, teil in enumerate(inhalt):
            if isinstance(teil, dict) and teil.get("type") == "text" and isinstance(teil.get("text"), str):
                neu = STEMPEL.sub("", teil["text"], count=1)
                if neu == teil["text"]:
                    break
                return inhalt[:i] + [dict(teil, text=neu)] + inhalt[i + 1:], True
    return inhalt, False


def verdichtung(nachrichten):
    """Ob die Anfrage Clines Bitte um eine Verdichtung ist: Die letzte Nachricht, von user, beginnt mit VERDICHTUNG.
    Ihre Antwort bekommt keinen Zeitstempel (Kit-BL-506)."""
    letzte = nachrichten[-1] if isinstance(nachrichten, list) and nachrichten else None
    return (isinstance(letzte, dict) and letzte.get("role") == "user"
            and _inhalt(letzte.get("content")).lstrip().startswith(VERDICHTUNG))


def hat_bild(nachrichten):
    """Ob eine Nachricht des Gesprächs ein Bild trägt (Welle S96, Kit-BL-694)."""
    return any(isinstance(teil, dict) and "image" in str(teil.get("type")) for n in nachrichten if isinstance(n, dict)
               and isinstance(n.get("content"), list) for teil in n["content"])


def _verbindung(ort, frist):
    """Eine Verbindung zu ort (aus urlsplit), http oder https, mit frist Sekunden Geduld."""
    art = http.client.HTTPSConnection if ort.scheme == "https" else http.client.HTTPConnection
    return art(ort.hostname, ort.port or (443 if ort.scheme == "https" else 80), timeout=frist)


class _Vermittler(http.server.BaseHTTPRequestHandler):
    """Reicht jede Anfrage an ziel weiter und die Antwort Stück für Stück zurück (K30). Mit datei hält er jede
    Anfrage an .../chat/completions samt Antwort dort fest (eintrag, angehängt). Einen Rumpf in Stücken
    (Transfer-Encoding chunked) liest er ganz (HM-185); Server und Date schreibt er nicht dazu (HM-189). Der Pfad
    von ziel steht vor dem Pfad der Anfrage, https geht verschlüsselt. Mit schluessel geht es zu OpenRouter
    (lauf_entfernt): Authorization mit diesem Schlüssel statt Clines, im Körper einer Anfrage mit messages das
    Modell modell und nur Anbieter ohne Speichern und Training (openrouter.zusatz). Mit wurzel weist er eine Anfrage
    ab, deren Systemtext einen anderen Ordner nennt (_abweisen, Welle S7c). Lokal mit modell nimmt er das Modell
    der Werkbank, was Cline auch schickt, und mit anmeldung den Schlüssel des lokalen Servers statt Clines (Welle
    S30)."""
    ziel = lmsteuerung.VORGABE_URL
    datei = None
    schluessel = None
    modell = None
    anmeldung = None
    wurzel = None
    fahrer = None  # Kit-BL-463: der Fahrer des Beraters (Fahrer), sonst nichts davon
    gespraech = None  # Welle S91 (Kit-BL-422): bucht den Strom seiner Antworten (strom.Gespraech), nur lokal
    halter = None  # Welle S96 (Kit-BL-694): hält das Modell für jede Anfrage bereit (_Halter.rein)
    gemeldet = set()
    zustand: ClassVar[dict] = {"leer": False, "hinweise": []}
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
                f"den Ordner {wurzel} (etwa: {kitpfade.editor()} {wurzel}) und beginne dort in Cline eine neue Aufgabe.")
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

    def _melden(self, status, lage, dauer, anfrage, stufe, name, gesetzt=False, verrannt=False):
        """Kit-BL-430, BL-431: je Antwort eine Zeile INFO im Terminal; WARNING für eine Antwort mit Fehler, für eine
        leere an der Grenze und je Schreiben in einen Bau-Bereich (die nächste Anfrage trägt dann
        hinweis_an_das_modell). Nach einer leeren Antwort, oder wenn sich das Modell verrannt hat, geht es mit
        DENKSTUFE_NACH_LEER weiter, bis der Berater dem Menschen antwortet: In der Probe gelang der nächste Schritt so,
        und der übernächste mit vollem Denken verrannte sich wieder (Kit-BL-811)."""
        if status >= 400:
            meldung.warnung("consultant", f"{name} antwortete nach {dauer:.0f} s mit {status}: "
                                          f"{(lage['text'] or 'ohne Text')[:160]}")
            return
        grenze = anfrage.get("max_tokens") or anfrage.get("max_completion_tokens")
        if lage["denk_token"] is not None:
            denken = f"davon {lage['denk_token']} Denken"
        else:
            denken = f"Denken {lage['denken']} Zeichen" if lage["denken"] else "ohne Denken"
        meldung.info("consultant", f"Antwort nach {dauer:.0f} s: {lage['aus_token'] or '?'} Token, {denken}"
                                   + (f", Denkstufe {stufe}" if stufe else "")
                                   + (f", max_tokens {grenze}" if grenze else "")
                                   + (f", {len(lage['aufrufe'])} Werkzeugaufruf(e)" if lage["aufrufe"] else ""))
        leer = leer_an_der_grenze(lage)
        with self.sperre:
            self.zustand["leer"] = leer or bool(lage["aufrufe"]) and (verrannt or self.zustand["leer"])
        if leer:
            danach = f" Die nächste Anfrage geht mit Denkstufe {DENKSTUFE_NACH_LEER}." if gesetzt else ""
            meldung.warnung("consultant", f"Antwort leer: Das Modell hat bis an die Grenze gedacht (max_tokens "
                                          f"{grenze or '?'}), Cline meldet „cut off“.{danach} Hält es wieder an, in "
                                          f"Cline /compact oder /newtask (Kit-BL-430).")
        zeilen = befehle(lage)  # Welle S50 (Kit-BL-508, BL-512): was der Berater fährt
        neu = []
        lm = [z for z in zeilen if steuert_lm_studio(z)]
        if lm:
            meldung.warnung("consultant", f"Der Berater steuert LM Studio selbst ({' '.join(lm[0].split())[:100]}): "
                                          "Das tut nur das Kit (Kit-BL-508). Er bekommt mit der nächsten Anfrage "
                                          "einen Hinweis.")
            neu.append(LM_STUDIO_SELBST)
        if any(faehrt_pytest(z) for z in zeilen):
            neu.append(PYTEST_SELBST)
        if any(sucht_woertlich(z) for z in zeilen):
            neu.append(SUCHE_WOERTLICH)
        if any(kuerzt_stand(z) for z in zeilen):
            neu.append(STAND_GEKUERZT)
        unbekannt = [d for z in zeilen for d in sucht_unbekanntes(z, self.wurzel)] if self.wurzel is not None else []
        if unbekannt:
            neu.append(SUCHE_UNBEKANNT.format(pfade=", ".join(dict.fromkeys(unbekannt))))
        # Welle S121 (Kit-BL-773): Clines Zusammenfassung ist immer Englisch und keine Nachricht an den Menschen. Im
        # Feld hing der Hinweis darauf an seinem A; der Berater entschuldigte sich und tippte den Lauf selbst
        if ist_englisch(lage["text"]) and not verdichtung(anfrage.get("messages")):
            neu.append(ENGLISCH)
        if (not lage["aufrufe"] and not verdichtung(anfrage.get("messages"))
                and ohne_tldr(lage["text"], anfrage.get("messages"))):
            neu.append(OHNE_TLDR)
        if neu:
            with self.sperre:
                self.zustand["hinweise"].extend(neu)
        if self.wurzel is None:
            return
        funde = schreibende_aufrufe(lage, self.wurzel)
        for pfad, bereich in funde:
            meldung.warnung("consultant", f"Der Berater schreibt in {pfad}: {bereich} ändert er laut Briefing nie, das "
                                          f"baut der Loop (Kit-BL-431). Er bekommt mit der nächsten Anfrage einen "
                                          f"Hinweis; zurück von Hand: git restore {pfad}")
        if funde:
            with self.sperre:
                self.zustand["hinweise"].append(hinweis_an_das_modell(funde))

    def _stempeln(self, nachricht):
        """Welle S49 (Kit-BL-506): der Zeitstempel vor den Text von nachricht (ein delta des Stroms oder die message
        ohne Strom), wenn er das erste Stück Text der Antwort ist; danach nicht mehr."""
        text = nachricht.get("content")
        if getattr(self, "_gestempelt", True) or not isinstance(text, str) or not text.strip():
            return
        nachricht["content"] = stempel() + text
        self._gestempelt = True

    def _strom_ereignis(self, ereignis):
        """Ein SSE-Ereignis (Zeilen ohne den trennenden Leerzeile): reasoning_content aus den
        data:-Zeilen streichen und vor das erste Stück Text den Zeitstempel (Welle S49); alle anderen Zeichen
        bleiben."""
        zeilen = ereignis.split(b"\n")
        ergebnis = []
        for zeile in zeilen:
            offen = not getattr(self, "_gestempelt", True) and b'"content"' in zeile
            if zeile.startswith(b"data:") and (b"reasoning_content" in zeile or offen):
                try:
                    daten = json.loads(zeile[5:])
                    if isinstance(daten, dict) and isinstance(daten.get("choices"), list):
                        for wahl in daten["choices"]:
                            delta = wahl.get("delta") if isinstance(wahl, dict) else None
                            if isinstance(delta, dict) and "reasoning_content" in delta:
                                del delta["reasoning_content"]
                            if isinstance(delta, dict):
                                self._stempeln(delta)
                    ergebnis.append(b"data: " + json.dumps(daten, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
                except (ValueError, KeyError):
                    ergebnis.append(zeile)
            else:
                ergebnis.append(zeile)
        return b"\n".join(ergebnis)

    def _fahren_anfrage(self, nur_fragen=False, spezialist=False):
        """Kit-BL-463: werkbank.py fahren bittet um einen Lauf, mit dem Schlüssel aus fahren_datei im Kopf
        KOPF_SCHLUESSEL; ohne ihn 403. Die Antwort ist JSON mit ok und text (Fahrer.annehmen). Mit nur_fragen startet
        nichts: ok sagt, ob das A des Menschen für die Kaskade in der Anfrage noch gilt (Welle S105, Kit-BL-714). Mit
        spezialist bittet werkbank.py spezialist um seine Arbeit (Welle S132, Kit-BL-801)."""
        laenge = int(self.headers.get("Content-Length") or 0)
        roh = self.rfile.read(laenge) if laenge > 0 else b""
        schluessel = self.headers.get(KOPF_SCHLUESSEL) or ""
        if self.command != "POST" or not hmac.compare_digest(schluessel, self.fahrer.schluessel):
            status, ok, text = 403, False, "Nicht erlaubt: nur werkbank.py fahren mit dem Schlüssel des Vermittlers."
        else:
            status = 200
            if spezialist:
                ok, text = self.fahrer.annehmen_spezialist(roh)
            else:
                ok, text = (self.fahrer.gilt(roh), "") if nur_fragen else self.fahrer.annehmen()
        daten = json.dumps({"ok": ok, "text": text}, ensure_ascii=False).encode("utf-8")
        self.send_response_only(status, "OK" if status == 200 else "Forbidden")
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(daten)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(daten)
        self.wfile.flush()

    def _halten(self, strom):
        """Kit-BL-463: Während eines Laufs wartet die Anfrage des Beraters, bis er endet und Sperre und Modell wieder da
        sind. Mit strom gehen der Kopf gleich und alle LEBENSZEICHEN_S Sekunden ein Kommentar an Cline: So lebt die
        Verbindung, und das Modell sieht nichts davon. False, wenn Cline gegangen ist oder der Vermittler endet."""
        try:
            if strom:
                self.send_response_only(200, "OK")
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Connection", "close")
                self.end_headers()
                self.wfile.flush()

            def lebenszeichen():
                if strom:
                    self.wfile.write(LEBENSZEICHEN)
                    self.wfile.flush()

            self.fahrer.warten_bis_frei(lebenszeichen)
        except OSError:
            return False
        return not self.fahrer.ende

    def _strom_fehler(self, text):
        """Kit-BL-463: Ein Fehler, nachdem der Kopf schon ging (_halten): als Ereignis error im Strom, wie OpenAI ihn
        schickt; Cline zeigt ihn."""
        daten = json.dumps({"error": {"message": text, "type": "server_error"}}, ensure_ascii=False)
        try:
            self.wfile.write(b"data: " + daten.encode("utf-8") + b"\n\n")
            self.wfile.flush()
        except OSError:
            pass

    def _noch_einmal(self, anfrage, stufe, ort, kopf, name, zu_lang=True):
        """Welle S133 (Kit-BL-811): Das Modell hat sich beim Denken verrannt (zu_lang), oder es dachte zu Ende und sagte
        nichts (stumm). Stellt dieselbe Anfrage noch einmal, mit der nächsten Stufe aus WENIGER_DENKEN; Cline merkt davon
        nichts, sein Strom läuft weiter. Liefert (Verbindung, Antwort, Stufe), ohne Antwort None an ihrer Stelle; dann
        steht der Fehler schon im Strom."""
        weniger = WENIGER_DENKEN[stufe]
        meldung.warnung("consultant", ("Der Berater verrennt sich beim Denken. Das Kit bricht ab und fragt gleich noch "
                                       f"einmal, mit Denkstufe {weniger} (Kit-BL-811)." if zu_lang else
                                       "Der Berater hat zu Ende gedacht und nichts gesagt. Das Kit fragt gleich noch "
                                       f"einmal, mit Denkstufe {weniger} (Kit-BL-837)."))
        anfrage["reasoning_effort"] = weniger
        koerper = json.dumps(anfrage, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        verbindung = _verbindung(ort, 600)
        try:
            verbindung.request(self.command, ort.path.rstrip("/") + self.path, body=koerper, headers=kopf)
            erg = verbindung.getresponse()
        except (OSError, http.client.HTTPException) as fehler:
            sys.stderr.write(f"[consultant] {name} nicht erreichbar: {fehler}\n")
            self._strom_fehler(f"{name} nicht erreichbar")
            return verbindung, None, weniger
        if erg.status >= 400:
            self._strom_fehler(f"{name} antwortete mit {erg.status}: {erg.read()[:300].decode('utf-8', 'replace')}")
            return verbindung, None, weniger
        return verbindung, erg, weniger

    def _kurze_fassung(self, anfrage, lage, schluss, ort, kopf):
        """Welle S131 (Kit-BL-804): Ist die Nachricht an den Menschen lang und hat kein TL;DR, fragt der Vermittler das
        Modell gleich danach und liefert das Ereignis, das es anhängt; sonst und bei jedem Fehler None. Nur lokal: Zu
        OpenRouter kostete es Geld, dort bleibt der Hinweis OHNE_TLDR an der nächsten Anfrage."""
        if (self.schluessel or lage["aufrufe"] or verdichtung(anfrage.get("messages"))
                or not ohne_tldr(lage["text"], anfrage.get("messages"))):
            return None
        anfang = time.monotonic()
        verbindung = _verbindung(ort, kurzfassung.ZEIT_S)
        try:
            koerper = json.dumps(kurzfassung.anfrage(anfrage, lage["text"]), ensure_ascii=False).encode("utf-8")
            verbindung.request("POST", ort.path.rstrip("/") + self.path, body=koerper, headers=kopf)
            erg = verbindung.getresponse()
            text = kurzfassung.fassung(erg.read(), lage["text"]) if erg.status == 200 else ""
        except (OSError, http.client.HTTPException):
            text = ""
        finally:
            verbindung.close()
        meldung.info("consultant", f"Kurze Fassung (TL;DR) nach {time.monotonic() - anfang:.0f} s "
                                   f"{'angehängt' if text else 'nicht bekommen'} (Kit-BL-804)")
        return kurzfassung.angehaengt(schluss, text) if text else None

    def _bearbeiten(self):
        """Die Anfrage weiterreichen und die Antwort zurück (der Kern, K31); _weiter ruft ihn."""
        self._gestempelt = True  # Welle S49 (Kit-BL-506): einen Stempel bekommt nur die Antwort auf einen Chat
        if self.fahrer is not None and self.path.split("?")[0].rstrip("/") in (FAHREN_PFAD, FREIGABE_PFAD,
                                                                                      SPEZIALIST_PFAD):
            self._fahren_anfrage(nur_fragen=self.path.startswith(FREIGABE_PFAD),
                                 spezialist=self.path.startswith(SPEZIALIST_PFAD))
            return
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
        anfrage, stufe, gesetzt, kopf_gesendet = None, None, False, False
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
                if self.fahrer is not None:  # Kit-BL-463: die Freigabe merken; während eines Laufs warten
                    self.fahrer.eingabe_merken(daten["messages"])
                    if self.fahrer.belegt():
                        kopf_gesendet = bool(daten.get("stream"))
                        if not self._halten(kopf_gesendet):
                            return
                geaendert = False
                if any(isinstance(n, dict) and n.get("role") == "assistant" and "reasoning_content" in n
                       for n in daten["messages"]):
                    for n in daten["messages"]:
                        if isinstance(n, dict) and n.get("role") == "assistant" and "reasoning_content" in n:
                            del n["reasoning_content"]
                    geaendert = True
                for n in daten["messages"]:  # Welle S49 (Kit-BL-506): den Zeitstempel sieht nur Cline
                    if isinstance(n, dict) and n.get("role") == "assistant":
                        inhalt, weg = ohne_stempel(n.get("content"))
                        if kurzfassung.geteilt(_inhalt(inhalt))[1] is not None:  # Welle S131 (Kit-BL-804)
                            inhalt, weg = kurzfassung.oben(_inhalt(inhalt)), True
                        if weg:
                            n["content"], geaendert = inhalt, True
                self._gestempelt = verdichtung(daten["messages"]) or not zeit_an()
                if not self.schluessel:  # Welle S131 (Kit-BL-805): ein Bild des ganzen Bildschirms sprengt die Karte
                    kleiner, saetze = bildmass.einpassen(daten["messages"], self.zustand.setdefault("bilder", {}))
                    geaendert = geaendert or kleiner
                    for satz in saetze:
                        meldung.info("consultant", satz)
                if not self.schluessel and self.modell and daten.get("model") != self.modell:
                    daten["model"] = self.modell  # Welle S30: das Modell der Werkbank, was Cline auch schickt
                    geaendert = True
                if not self.schluessel and self.modell and lmsteuerung.HOSTER == "lmstudio" and "ttl" not in daten:
                    # Welle S51 (Kit-BL-513): Hat LM Studio das Modell nach LEERLAUF_S entladen, lädt es die nächste
                    # Anfrage selbst nach (JIT); mit ttl gilt dann die Frist des Kits, nicht seine von 60 Minuten
                    daten["ttl"] = lmsteuerung.LEERLAUF_S
                    geaendert = True
                if self.schluessel:
                    daten["model"] = self.modell or daten.get("model")
                    daten["provider"] = openrouter.zusatz(None)["provider"]
                    geaendert = True
                elif "reasoning_effort" in daten or "reasoning" in daten:
                    stufe = daten.get("reasoning_effort")
                else:
                    # Kit-BL-430: zu LM Studio eine Denkstufe, nach einer leeren Antwort an der Grenze einmal low
                    stufe = denkstufe()
                    with self.sperre:
                        if stufe and self.zustand["leer"]:
                            stufe = DENKSTUFE_NACH_LEER
                    if stufe:
                        daten["reasoning_effort"] = stufe
                        geaendert = gesetzt = True
                with self.sperre:
                    hinweise, self.zustand["hinweise"] = self.zustand["hinweise"], []
                if self.fahrer is not None:
                    neu = self.fahrer.hinweise_abholen()  # Kit-BL-463: das Ende des Laufs
                    erinnerung = None if neu else self.fahrer.erinnerung_abholen()  # Kit-BL-501: und danach
                    noch = None if neu else self.fahrer.vorher_abholen()  # Kit-BL-518: LM Studio vor dem Start
                    da = self.fahrer.freigabe_abholen()  # Kit-BL-773: seine Freigabe, und was der Berater jetzt ruft
                    hinweise = neu + hinweise + [h for h in (erinnerung, noch, None if neu else da) if h]
                if hinweise and daten["messages"] and isinstance(daten["messages"][-1], dict):
                    _anhaengen(daten["messages"][-1], "\n\n".join(hinweise))  # Kit-BL-431
                    geaendert = True
                if geaendert:
                    koerper = json.dumps(daten, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
                anfrage = daten
        ort = urllib.parse.urlsplit(self.ziel)
        verbindung = _verbindung(ort, 600)
        kopf = {k: v for k, v in self.headers.items() if k.lower() not in self.WEG}
        if self.schluessel or self.anmeldung:
            kopf = {k: v for k, v in kopf.items() if k.lower() != "authorization"}
            kopf["Authorization"] = f"Bearer {self.schluessel or self.anmeldung}"
        name = "OpenRouter" if self.schluessel else lmsteuerung.HOSTER_NAME
        gesendet = time.monotonic()
        # Welle S91 (Kit-BL-422): erst hier; die Zeit in _halten gehört dem Lauf, und der bucht selbst
        gespraech, halter = (self.gespraech, self.halter) if anfrage is not None and self.command == "POST" else (
            None, None)
        if gespraech:
            gespraech.rein()
        if halter:  # Welle S96 (Kit-BL-694): das Modell in der Form, die diese Anfrage braucht
            halter.rein(hat_bild(anfrage["messages"]))
        try:
            verbindung.request(self.command, ort.path.rstrip("/") + self.path, body=koerper, headers=kopf)
            erg = verbindung.getresponse()
        except OSError as fehler:
            verbindung.close()
            if gespraech:
                gespraech.raus()
            if halter:
                halter.raus()
            sys.stderr.write(f"[consultant] {name} nicht erreichbar: {fehler}\n")
            if kopf_gesendet:
                self._strom_fehler(f"{name} nicht erreichbar")
            else:
                self.send_error(502, f"{name} nicht erreichbar")
            return
        gesammelt, verrannt = [], False
        try:
            if not kopf_gesendet:  # nach _halten ging der Kopf schon (Kit-BL-463)
                self.send_response_only(erg.status, erg.reason)
                for kopfname, wert in erg.getheaders():
                    if kopfname.lower() not in self.WEG:
                        self.send_header(kopfname, wert)
                self.send_header("Connection", "close")
                self.end_headers()
            inhalt_typ = (erg.getheader("Content-Type") or "").lower()
            if kopf_gesendet and erg.status >= 400:
                roh = erg.read()
                gesammelt.append(roh)
                self._strom_fehler(f"{name} antwortete mit {erg.status}: {roh[:300].decode('utf-8', 'replace')}")
            elif "text/event-stream" in inhalt_typ:
                puffer, schluss = b"", []  # schluss: das Ende der Nachricht, solange noch etwas dazu kann (BL-804)
                gedacht = 0 if gesetzt else None  # Zeichen Denken; None, sobald er antwortet (Welle S133, Kit-BL-811)
                while True:
                    stueck = erg.read1(65536)
                    puffer += stueck
                    gesammelt.append(stueck)
                    while b"\n\n" in puffer:
                        idx = puffer.index(b"\n\n")
                        ereignis = puffer[:idx]
                        puffer = puffer[idx + 2:]
                        if gedacht is not None:
                            teil = auswertung(ereignis)
                            gedacht = None if teil["text"] or teil["aufrufe"] else gedacht + teil["denken"]
                        teile = kurzfassung.ende(ereignis) if anfrage is not None and not schluss else None
                        if teile is not None:
                            ereignis = teile[0]
                            schluss.append(teile[1])
                        elif schluss:
                            schluss.append(ereignis)
                            continue
                        if ereignis is not None:
                            self.wfile.write(self._strom_ereignis(ereignis) + b"\n\n")
                            self.wfile.flush()
                    zu_lang = gedacht is not None and gedacht > DENKGRENZE
                    if gesetzt and stufe in WENIGER_DENKEN and (
                            zu_lang or not stueck and stumm(auswertung(b"".join(gesammelt)))):
                        erg.close()  # erst beide zusammen schließen die Leitung, und LM Studio hört auf zu rechnen
                        verbindung.close()
                        verbindung, erg, stufe = self._noch_einmal(anfrage, stufe, ort, kopf, name, zu_lang)
                        puffer, gedacht, verrannt = b"", 0, True
                        gesammelt.clear()
                        schluss.clear()  # das Ende der stummen Nachricht ging noch nicht an Cline
                        if erg is not None:
                            continue
                    if erg is None or not stueck:
                        break
                if schluss:
                    kurz = self._kurze_fassung(anfrage, auswertung(b"".join(gesammelt)), schluss[0], ort, kopf)
                    if kurz:
                        gesammelt.append(kurz + b"\n\n")
                        schluss.insert(0, kurz)
                    self.wfile.write(b"".join(ereignis + b"\n\n" for ereignis in schluss))
                    self.wfile.flush()
                if puffer:
                    self.wfile.write(self._strom_ereignis(puffer))
                    self.wfile.flush()
            else:
                roh = b""
                while stueck := erg.read1(65536):
                    roh += stueck
                if "json" in inhalt_typ and (b"reasoning_content" in roh or not self._gestempelt):
                    try:
                        daten = json.loads(roh)
                        if isinstance(daten, dict) and isinstance(daten.get("choices"), list):
                            for wahl in daten["choices"]:
                                nachricht = wahl.get("message") if isinstance(wahl, dict) else None
                                if isinstance(nachricht, dict) and "reasoning_content" in nachricht:
                                    del nachricht["reasoning_content"]
                                if isinstance(nachricht, dict):
                                    self._stempeln(nachricht)  # Welle S49 (Kit-BL-506)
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
            lage = auswertung(b"".join(gesammelt))
            if gespraech:
                gespraech.raus(am_alten_projekt(anfrage.get("messages"), lage, self.wurzel))
            if halter:
                halter.raus()
        if anfrage is not None and self.command == "POST" and self.path.split("?")[0].rstrip("/").endswith(
                "/chat/completions"):
            self._melden(erg.status if erg else 502, lage, time.monotonic() - gesendet, anfrage, stufe, name, gesetzt,
                         verrannt)
        if self.datei and self.command == "POST" and self.path.split("?")[0].rstrip("/").endswith("/chat/completions"):
            rolle, text = frage(koerper)
            zeit = datetime.now().astimezone().isoformat(timespec="seconds")
            try:
                with self.sperre, open(self.datei, "a", encoding="utf-8", newline="\n") as f:
                    f.write(eintrag(zeit, rolle, text, antwort(b"".join(gesammelt))))
            except OSError as fehler:
                sys.stderr.write(f"[consultant] Mitschnitt nicht geschrieben: {fehler}\n")

    def _weiter(self):
        """Jede Anfrage: seit Welle S51 (Kit-BL-514) zählt sie beim Fahrer als Arbeit des Beraters (anfrage);
        weitergereicht wird sie in _bearbeiten."""
        if self.fahrer is None:
            return self._bearbeiten()
        with self.fahrer.anfrage():
            return self._bearbeiten()

    do_GET = do_POST = do_PUT = do_DELETE = do_OPTIONS = _weiter


def starte(ziel, datei=None, port=PORT, schluessel=None, modell=None, wurzel=None, anmeldung=None):
    """Der Vermittler auf 127.0.0.1:port im Hintergrund (K30), zu ziel (Basis von LM Studio), mit datei als
    Mitschnitt oder ohne (None); Port 0 heißt ein freier. Mit schluessel und modell zu OpenRouter (lauf_entfernt).
    Mit wurzel weist er ab, wenn Cline in einem anderen Ordner offen ist (Welle S7c). Lokal mit modell und anmeldung
    das Modell und der Schlüssel der Werkbank (Welle S30). Den Kern hat _Vermittler, hier steht er nicht noch einmal
    (K31). Liefert den Server; beenden mit shutdown() und server_close(). Ist der Port belegt: OSError."""
    klasse = type("Vermittler", (_Vermittler,), {"ziel": ziel, "datei": datei, "schluessel": schluessel,
                                                 "modell": modell, "wurzel": wurzel, "gemeldet": set(),
                                                 "anmeldung": anmeldung,
                                                 "zustand": {"leer": False, "hinweise": []}})
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), klasse)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


# --- Welle S37 (Kit-BL-463): Der Berater fährt auf Freigabe -----------------------------------------------------------

FAHREN_PFAD = "/werkbank/fahren"
FREIGABE_PFAD = "/werkbank/freigabe"  # Welle S105 (Kit-BL-714): gilt das A noch? startet nichts
SPEZIALIST_PFAD = "/werkbank/spezialist"  # Welle S132 (Kit-BL-801): ein anderes Modell braucht die Karte
LAEUFT_SCHON = "Es läuft schon ein Lauf; deine nächste Anfrage wartet, bis er endet (Kit-BL-463)."
KOPF_SCHLUESSEL = "X-Werkbank-Fahren"
LEBENSZEICHEN = b": werkbank: der Lauf laeuft\n\n"  # ein Kommentar im Strom; Cline und das Modell sehen ihn nicht
FAHREN_ZEIT_S = 25  # so lange wartet werkbank.py fahren auf den Vermittler; Cline bricht einen Befehl nach 30 s ab
LEBENSZEICHEN_S = 15  # Abstand der Lebenszeichen an Cline, solange ein Lauf läuft
WIEDER_S = 120  # so lange sucht der Vermittler nach einem Lauf die Sperre von LM Studio, bevor er aufgibt
# Welle S77c (Kit-BL-579): so viel vom Ende von stderr eines Laufs behält der Vermittler, so viel davon kommt in den
# Hinweis, und so lange wartet er nach dem Ende des Laufs auf den Rest von stderr
STDERR_REST_BYTE = 16384
MELDUNG_ZEICHEN = 900
NACHLESEN_S = 2.0
_FARBE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")


class StderrMitschnitt:
    """Welle S77c (Kit-BL-579): reicht stderr eines Laufs unverändert ans Terminal weiter und behält das Ende."""

    def __init__(self, ziel=None, grenze=STDERR_REST_BYTE):
        self.ziel = ziel
        self.grenze = grenze
        self.rest = bytearray()

    def lesen(self, quelle):
        """Liest quelle (ein Dateiobjekt mit fileno) bis zum Ende; jedes Stück geht sofort ans Terminal."""
        ziel = self.ziel if self.ziel is not None else getattr(sys.stderr, "buffer", None)
        try:
            while True:
                stueck = os.read(quelle.fileno(), 4096)
                if not stueck:
                    break
                if ziel is not None:
                    try:
                        ziel.write(stueck)
                        ziel.flush()
                    except (OSError, ValueError):
                        ziel = None
                self.rest.extend(stueck)
                if len(self.rest) > self.grenze:
                    del self.rest[:len(self.rest) - self.grenze]
        except (OSError, ValueError):
            pass

    def text(self):
        return bytes(self.rest).decode("utf-8", errors="replace")


def meldung_im_terminal(stderr):
    """Welle S77c (Kit-BL-579): die Meldung des Kits am Ende von stderr eines Laufs, für den Hinweis an den Berater:
    die letzten drei Zeilen, die mit werkbank: beginnen, sonst die letzten drei Zeilen überhaupt; ohne Farben, je Zeile
    nach dem letzten Wagenrücklauf, höchstens MELDUNG_ZEICHEN Zeichen. Leer, wenn stderr leer ist. Unter Windows endet
    jede Zeile mit einem Wagenrücklauf; der zählt nicht (Welle S114)."""
    zeilen = [z.rstrip("\r").rsplit("\r", 1)[-1].strip() for z in _FARBE.sub("", stderr).split("\n")]
    zeilen = [z for z in zeilen if z]
    kit = [z for z in zeilen if z.startswith("werkbank:")]
    text = " ".join((kit or zeilen)[-3:])
    return text if len(text) <= MELDUNG_ZEICHEN else "…" + text[-MELDUNG_ZEICHEN:]


def startgruende(wurzel):
    """Welle S136 (Kit-BL-839): warum die Startprüfung einer Sequenz anhielt, je Grund seine Zeile mit ⚠ oder ✗ und die
    eingerückten danach, ohne Uhrzeit, höchstens MELDUNG_ZEICHEN Zeichen; "", wenn sie jetzt nichts findet. Sie schreibt
    nach stdout, also nur ins Terminal, und ins Protokoll gar nicht: In der Probe suchte der Berater danach 27 Schritte
    und sieben Minuten lang und fand es nicht. Darum fragt das Kit sie noch einmal; sie startet nichts."""
    import aushaertung  # spät: die Zeilen des Kits
    try:
        r = subprocess.run(in_der_shell(aushaertung.befehl_startpruefung()), cwd=wurzel, capture_output=True,
                           stdin=subprocess.DEVNULL, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return ""
    gruende, offen = [], False
    for zeile in _FARBE.sub("", r.stdout.decode("utf-8", errors="replace")).splitlines():
        zeile = re.sub(r"^\[[\d:]+\] ", "", zeile)
        offen = zeile.startswith(("⚠", "✗")) or offen and zeile.startswith("  ")
        if offen:
            gruende.append(" ".join(zeile.split()))
    text = " ".join(gruende)
    return text if len(text) <= MELDUNG_ZEICHEN else text[:MELDUNG_ZEICHEN] + "…"


def start_hielt(auftrag):
    """Welle S136 (Kit-BL-839): der Satz nach einem Halt der Startprüfung, mit ihrem Grund (auftrag["start"], aus
    startgruende). Er steht im Hinweis und in der Erinnerung: Den Hinweis trägt nur eine Anfrage, und in der Probe suchte
    der Berater schon ab der nächsten wieder, 38-mal in denselben zwei Ordnern, und schrieb dem Menschen nichts."""
    darf = auftrag.get("freigabe") == "A" and auftrag.get("halte", 1) <= WIEDER_NACH_HALT
    return ("Das ist ein Halt vor dem Start, gebaut ist nichts. Schon eine Warnung (⚠) hält eine Sequenz an, auch wenn "
            f"darin steht, der Lauf starte trotzdem. Der ganze Grund (Kit-BL-839): „{auftrag['start']}“ Im Protokoll und "
            "in notizen/ steht dazu nichts; such nicht weiter. Kannst du ihn selbst richten, etwa committen, was dir "
            "gehört, dann tu es und "
            + ("fahr denselben Befehl ohne neue Frage mit werkbank.py fahren." if darf else
               "frag den Menschen wieder; denselben Befehl fährt das Kit erst nach seiner neuen Antwort.")
            + " Kannst du es nicht, schreib ihm jetzt in zwei Sätzen, was den Start anhielt und was hilft. Eine geänderte "
              "Datei des Kits fasst du nicht an: Die stellt das nächste Update des Kits wieder her, und das fährt er.")


# Welle S51 (Kit-BL-514): so lange ohne Anfrage und ohne Lauf, dann endet der Berater wie mit Strg+C. Der Owner am
# 2026-12-18: „wenn das der Fall ist, dann brauchen wir einen Timeout, in dem der Consultant sich selbst STRG+C'ed und
# damit alles entlädt. 30 Minuten?“
LEERLAUF_ENDE_S = 30 * 60
# Welle S72 (Kit-BL-571): so oft fährt das Kit denselben Befehl nach einem Halt mit der Freigabe A ohne neue Antwort
# noch einmal. Der Owner am 2026-12-22, nach zwei Halten von plan in Kaskade 7: „der Plan scheiterte mal wieder, dann
# werde ich ein weiteres mal gefragt ob ich den Lauf starten möchte, das reicht wenn ich einmal A wähle für JA.“ Die
# Grenze bleibt aus Kit-BL-479: Am 2026-12-15 lief plan an einem Tag fünfmal.
WIEDER_NACH_HALT = 2


class Leerlauf(Exception):
    """Welle S51 (Kit-BL-514): Der Berater hatte LEERLAUF_ENDE_S Sekunden lang keine Anfrage und keinen Lauf."""
HOOK_RAHMEN = re.compile(r"<hook_context\b.*?</hook_context>", re.S)
# Cline 4.1.28 schickt jede Nachricht des Menschen als <user_input mode="act">…</user_input>, nach einem Wechsel des
# Modus mit <mode_notice>…</mode_notice> davor (im Feld gesehen am 2026-12-15, Kaskade 8).
EINGABE_RAHMEN = re.compile(r"<user_input\b[^>]*>(.*?)</user_input>", re.S)
MODUS_HINWEIS = re.compile(r"<mode_notice\b.*?</mode_notice>", re.S)
# Seit Welle S121 (Kit-BL-773) mehr: „Okay, verstehe. A“ lehnte das Kit im Feld ab, und er musste A noch einmal schreiben
FUELLWORTE = frozenset("""bitte gerne ok okay danke verstehe verstanden alles klar gut super prima passt klingt dann also
    genau perfekt ich nehme nehmen wir wähle hab habe jetzt einfach mal so das mach los na jo""".split())
# Ein Satz davor nimmt dem A nichts, außer er fragt etwas oder hält auf
EINWAND = frozenset("""nicht nichts kein keine keinen nein nö aber erst zuerst vorher davor außer wenn falls stopp stop warte
    halt statt doch oder ohne lieber""".split())
OPTION = re.compile(r"\W*[AaBb]\W{1,5}ja\b")  # die Option aus der Frage, ganz abgetippt oder angeklickt
NOCHMAL = frozenset("""du versuch versuche versuchst versuchs es nochmal noch einmal mal erneut wieder probier probiere
    probierst probiers machs fahr fahre starte start den befehl lauf plan ihn negativ nein""".split())
OHNE_FREIGABE = ("Seine letzte Nachricht ist keine Antwort A, B oder ja auf die Frage aus stand, und ohne "
                 "Freigabe fährt das Kit keinen Lauf (Kit-BL-463). Frag den Menschen mit der Frage aus stand (Selbst "
                 "fahren) und ruf werkbank.py fahren erst nach seiner Antwort A, B oder ja; auf C gibst du ihm die "
                 "Zeile aus stand.")
OHNE_BERATER = ("Der Vermittler des Beraters ist nicht zu erreichen, oder er läuft mit einem Kit von vor Welle S37: "
                "Gib dem Menschen die Zeile aus stand; er fährt sie selbst (Kit-BL-463).")


# Welle S40 (Kit-BL-479): was ein Exit nach einem Lauf heißt (wie im Howto und in TEAM.md) und welche der normale
# Gang sind. Der Owner, 2026-12-15: „Wird auf die jeweiligen Exit Codes entsprechend reagiert vom fahrer?“ Bis dahin
# nannte der Hinweis nur die Zahl; hielt der Bau an, nannte stand denselben Befehl wieder, und mit der Freigabe A hätte
# der Berater ihn ohne den Menschen noch einmal fahren können.
EXIT_BEDEUTUNG = {
    0: "fertig",
    1: "ein echter Fehler oder ohne Ergebnis, etwa ein Plan, dessen Prüfung rot blieb",
    2: "kein Lauf gestartet: falsch bedient, oder die Startprüfung hielt an",
    3: "die Startprüfung hielt an, etwa an einem Baum, der nicht leer ist, oder an einer Lücke bei den Kosten",
    4: "das Modell war nicht erreichbar",
    6: ("nicht behoben: ein Fehler ohne roten Test, oder Frank und Axel schafften ihn nicht; die Zeilen je Fehler "
        "nennen den Grund (Frank-Fix, Kit-BL-552)"),
    42: "das Modell war nicht erreichbar, oder ein abgebrochener Aufruf ließ Arbeit liegen",
    43: "fertig gebaut, aber die Quittung fehlt",
    44: "der Lauf ist durch, aber die Suite ist rot",
    46: "offen: der Lauf braucht den Menschen; den Grund nennt die Meldung, stand sagt, wie es weitergeht",
    47: ("nicht quittiert: eine Stufe ist nicht gebaut, etwa weil alte Tests rot wurden, oder ein Lauf schrieb, wo er nicht "
         "durfte; den Grund nennt die Meldung"),
    130: "abgebrochen mit Strg+C",
}
NORMAL = {"plan": {0}, "aushaertung": {0}, "sequenz": {0, 46}, "abschluss": {0, 46}, "buchen": {0}, "frankfix": {0}}
# Welle S118 (Kit-BL-757): So endet jede gebaute Sequenz. Der Hinweis nach dem Lauf sagte es, die Erinnerung an jeder
# weiteren Anfrage nannte nur die Zahl. Im Feld suchte der Berater sie in TEAM.md, las dort „Fund an den Menschen
# eskaliert“ und suchte anderthalb Minuten und ein Dutzend Aufrufe lang einen Fund, den es nicht gab.
NUR_FRAGEN_OFFEN = (" Das ist hier das normale Ende: 46 heißt nur, dass danach noch Fragen für den Abschluss offen "
                    "waren. Ein Fund, der den Menschen braucht, ist es nicht; den nennt stand (Kit-BL-757).")
# Welle S65 (Kit-BL-554): nach einem Frank-Fix, statt der Sätze über die Kaskade
FRANKFIX_ENDE = ("Der Frank-Fix ist zu Ende. Sag dem Menschen je Fehler in einem Satz, was herauskam (die Zeilen "
                 "Fehler <n> im Terminal: behoben mit dem Fund, kein Fund, oder an Axel oder an ihn), und zeig ihm das "
                 "neue Diagramm (die Zeile Anzeigen im Terminal). Einen weiteren Lauf fährst du erst nach seiner neuen "
                 "Antwort.")


def art_der_zeile(zeile, plan):
    """Welche Zeile von stand das ist (Kit-BL-479): plan, aushaertung (Welle S98), sequenz, abschluss, buchen, frankfix
    (Welle S64) oder ?."""
    import aushaertung  # spät: die Zeilen des Kits
    if "werkbank.py frankfix" in zeile:
        return "frankfix"
    if zeile == aushaertung.befehl_plan(plan):
        return "plan"
    if zeile == aushaertung.befehl_aushaertung(plan):
        return "aushaertung"
    if zeile == aushaertung.befehl(plan):
        return "sequenz"
    if zeile == aushaertung.befehl_abschluss(plan):
        return "abschluss"
    return "buchen" if "--rollen-abschluss" in zeile else "?"


def bewertung(art, code):
    """Welle S40 (Kit-BL-479): (der normale Gang?, Satz, was der Exit heißt) für die Zeile der Art art."""
    if code == 46 and art in ("sequenz", "abschluss"):
        bedeutung = ("der Abschluss legte die Fragen an, oder sie sind noch nicht alle beantwortet; weiter mit den "
                     "Antworten (werkbank.py fakten)")
    else:
        bedeutung = EXIT_BEDEUTUNG.get(code, "ein Exit, den das Kit nicht kennt; die Meldung im Terminal sagt mehr")
    return code in NORMAL.get(art, {0}), f"Exit {code} heißt: {bedeutung}."


def in_der_shell(befehl):
    """Die Zeile des Kits als Aufruf der Shell, in der sie der Mensch sonst von Hand fährt: bash, unter Windows pwsh
    (Welle S114, Kit-BL-387). Der Exit ist der des letzten Programms darin; ließ sich gar keins starten, 127 wie in bash.
    Was pwsh selbst meldet, kommt in UTF-8."""
    if sys.platform != "win32":
        return ["bash", "-c", befehl]
    return ["pwsh", "-NoProfile", "-Command",
            f"[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false); {befehl}\n$gut = $?; "
            "if ($LASTEXITCODE) { exit $LASTEXITCODE }; if (-not $gut) { exit 127 }; exit 0"]


def fahren_datei():
    """Wo werkbank.py fahren den Vermittler findet (Kit-BL-463): neben der Sperre von LM Studio mit der Endung .fahren;
    JSON mit Port, Schlüssel, Wurzel und pid, nur für den Nutzer lesbar."""
    return lmsteuerung.sperrdatei().with_suffix(".fahren")


def _klartext(inhalt):
    """Der Text einer Nachricht (_inhalt); ein JSON-Text, wie Cline ein Werkzeugergebnis schickt, ausgepackt: der Wert
    unter answer, response, text oder result, sonst alle Texte darin."""
    text = _inhalt(inhalt).strip()
    if text[:1] not in ('"', "{", "["):
        return text
    try:
        wert = json.loads(text)
    except ValueError:
        return text
    if isinstance(wert, dict):
        for schluessel in ("answer", "response", "text", "result"):
            if isinstance(wert.get(schluessel), str):
                return wert[schluessel].strip()
    teile = []

    def sammeln(w):
        if isinstance(w, str):
            teile.append(w)
        elif isinstance(w, dict):
            for v in w.values():
                sammeln(v)
        elif isinstance(w, list):
            for v in w:
                sammeln(v)

    sammeln(wert)
    return "\n".join(teile).strip()


def letzte_eingabe(nachrichten):
    """Die letzte Eingabe des Menschen in den Nachrichten einer Anfrage von Cline (Kit-BL-463) als (Stelle, Text):
    eine Nachricht mit Rolle user ohne Clines Umgebung und ohne Zusatz eines Hooks, die keine Wiederaufnahme und keine
    Bitte um Verdichtung ist, oder seine Antwort auf Clines Werkzeug ask_question (Rolle tool); sonst None. Den
    Rahmen <user_input …>, in dem Cline 4.1.28 jede Nachricht schickt, nimmt sie ab, ebenso <mode_notice>."""
    if not isinstance(nachrichten, list):
        return None
    fragen = set()
    for n in nachrichten:
        if isinstance(n, dict) and n.get("role") == "assistant" and isinstance(n.get("tool_calls"), list):
            for aufruf in n["tool_calls"]:
                funktion = aufruf.get("function") if isinstance(aufruf, dict) else None
                if isinstance(funktion, dict) and funktion.get("name") == "ask_question" and aufruf.get("id"):
                    fragen.add(aufruf["id"])
    for stelle in range(len(nachrichten) - 1, -1, -1):
        n = nachrichten[stelle]
        if not isinstance(n, dict):
            continue
        if n.get("role") == "tool" and n.get("tool_call_id") in fragen:
            return stelle, _klartext(n.get("content"))
        if n.get("role") != "user":
            continue
        text = MODUS_HINWEIS.sub("", HOOK_RAHMEN.sub("", UMGEBUNG.sub("", _inhalt(n.get("content")))))
        innen = EINGABE_RAHMEN.findall(text)
        text = (innen[-1] if innen else text).strip()
        if text and not text.startswith(("[TASK RESUMPTION]", VERDICHTUNG)):
            return stelle, text
    return None


def freigabe(text):
    """Die Freigabe in einer Eingabe des Menschen auf die Frage aus stand (Kit-BL-463): "A" für A oder ja (die Kaskade
    durchfahren), "B" für B (nur dieser Lauf), sonst None. Es zählt nur eine kurze Antwort (Füllworte wie bitte
    zählen nicht mit) oder eine Option aus ask_question, die mit A oder B und einem Zeichen danach beginnt (A:, A),
    A., A – …); was anderes, auch C, ist keine."""
    roh = re.sub(r"[*_`]", "", text or "").strip()  # Welle S39 (Kit-BL-478): **A** wie aus der Frage von stand
    roh = re.sub(r"^[-•]\s+", "", roh).lstrip("„“\"'").strip()
    m = re.match(r"([AaBb])\s*(?:[:)]|[.\-–—](?:\s|$))", roh)
    if m:
        return m.group(1).upper()
    kurz = nur_freigabe(roh)
    if kurz or "?" in roh:
        return kurz
    # Welle S121 (Kit-BL-773): „Sieht gut aus. A“
    *davor, letzter = [s for s in re.split(r"[.!\n]+", roh) if s.strip()] or [""]
    worte = re.findall(r"[a-zäöüß]+", " ".join(davor).lower())
    return nur_freigabe(letzter) if davor and len(worte) <= 12 and not EINWAND & set(worte) else None


def nur_freigabe(text):
    """Welle S121 (Kit-BL-773): "A" oder "B", wenn in text außer der Freigabe nur Füllworte stehen, sonst None."""
    woerter = [w for w in re.findall(r"[a-zäöüß]+", (text or "").lower()) if w not in FUELLWORTE]
    if woerter in (["a"], ["ja"], ["ja", "a"], ["a", "ja"]):
        return "A"
    if woerter in (["b"], ["ja", "b"], ["b", "ja"]):
        return "B"
    return None


def sagt_weiter(text):
    """Welle S105 (Kit-BL-714): „Weiter.“ oder „mach weiter“ als ganze Nachricht. In einer Kaskade, für die schon ein A
    kam, zählt es wie das A; bisher musste der Berater dann die Frage aus stand noch einmal stellen. Seit Welle S121
    (Kit-BL-773) auch „versuch es nochmal“; ein Nein dazu nur mit du davor: „Negativ, du versuchst es nochmal.“"""
    alle = re.findall(r"[a-zäöüß]+", (text or "").lower())
    if [w for w in alle if w not in FUELLWORTE] in (["weiter"], ["fahr", "weiter"], ["weitermachen"]):
        return True
    worte = set(alle) - FUELLWORTE
    return ("?" not in (text or "") and worte <= NOCHMAL and len(alle) <= 10
            and bool({"nochmal", "erneut"} & worte or {"noch", "einmal"} <= worte)
            and ("du" in worte or not {"nein", "negativ"} & worte))


# Welle S91 (Kit-BL-637): die Frage aus stand (stand.FRAGE, stand.FRAGE_FRANKFIX) in einem Text ohne Auszeichnung; für
# „den Befehl“ darf auch „den Plan“ stehen. In allen Sitzungen im Feld stellte der Berater sie im Wortlaut. AUSWAHL:
# eine andere Frage ohne Fragezeichen, eine Zeile beginnt mit A und eine mit B.
STARTFRAGE = re.compile(r"soll ich (.{1,60}?) selbst im terminal fahren")
AUSWAHL = (re.compile(r"(?m)^\W*A\b"), re.compile(r"(?m)^\W*B\b"))


def _schlicht(text):
    """Klein, ohne Sterne, Unterstriche und Backticks, jeder Leerraum ein Zeichen."""
    return re.sub(r"\s+", " ", re.sub(r"[*_`]", "", text)).strip().lower()


def texte_davor(nachrichten, stelle):
    """Welle S91 (Kit-BL-637): was der Berater vor der Eingabe an dieser Stelle schrieb, der letzte Text zuerst, zurück
    bis zur letzten Antwort A, B oder ja des Menschen: Sie beantwortete schon, was vor ihr stand. Dazu zählen Frage
    und Optionen aus Clines Werkzeug ask_question, nicht aber die kurze Fassung, die das Kit anhängte (Kit-BL-804)."""
    texte, ende = [], stelle
    while True:
        vorher = letzte_eingabe(nachrichten[:ende])
        for n in reversed(nachrichten[vorher[0] + 1 if vorher else 0:ende]):
            if not isinstance(n, dict) or n.get("role") != "assistant":
                continue
            teile = [kurzfassung.geteilt(_inhalt(n.get("content")))[0]]
            for aufruf in n["tool_calls"] if isinstance(n.get("tool_calls"), list) else []:
                funktion = aufruf.get("function") if isinstance(aufruf, dict) else None
                if isinstance(funktion, dict) and funktion.get("name") == "ask_question":
                    teile.append(_klartext(str(funktion.get("arguments") or "")))
            texte.append("\n".join(teile))
        if vorher is None or freigabe(vorher[1]):
            return texte
        ende = vorher[0]


def gestellte_frage(texte):
    """Welle S91 (Kit-BL-637): welche Frage aus stand der Mensch beantwortet hat (texte: texte_davor): "kaskade",
    "frankfix" oder "", wenn die letzte Frage davor eine andere war oder keine da ist (STARTFRAGE, AUSWAHL)."""
    for text in texte:
        frage = STARTFRAGE.search(_schlicht(text))
        if frage:
            return "frankfix" if "fix" in frage.group(1) else "kaskade"
        if "?" in text or all(m.search(text) for m in AUSWAHL):
            return ""
    return ""


def kaskade_der_frage(texte):
    """Welle S121 (Kit-BL-773): welche Kaskade der Text mit der Frage aus stand zuletzt davor nennt; None ohne eine.
    Steht die Frage zweimal da, oben im TL;DR und unten im Wortlaut, zählt die letzte (Kit-BL-804)."""
    for text in texte:
        fragen = list(STARTFRAGE.finditer(_schlicht(text)))
        if fragen:
            nummern = re.findall(r"\bkaskade (\d+)\b", _schlicht(text)[:fragen[-1].start()])
            return int(nummern[-1]) if nummern else None
    return None


# Welle S121 (Kit-BL-773): Im Feld verdichtete Cline das Gespräch gleich nach dem A des Menschen. Danach wusste der Berater
# nur noch den Befehl, tippte ihn selbst, lief in die eigene Sperre und bat den Menschen, ihn zu beenden und den Befehl
# abzutippen.
FREIGABE_DA = ("[Hinweis des Kits] Das ist seine Freigabe für den Lauf (Kit-BL-773). Ruf jetzt "
               f"{kitpfade.PYTHON} team/werkbank/werkbank.py fahren auf, allein in einem Aufruf; den Befehl aus stand "
               "tippst du nie selbst.")


def andere_frage(lage, frankfix):
    """Welle S91 (Kit-BL-637): die Antwort an den Berater, wenn das A, B oder ja des Menschen zu einer anderen Frage
    gehört: was er ihm sagt und fragt, wörtlich aus stand, damit er dafür nichts mehr nachlesen muss."""
    import stand
    jetzt = next((z[len(stand.WAS_JETZT):].strip() for z in lage["text"].split("\n")
                  if z.startswith(stand.WAS_JETZT)), "")
    return ("Die letzte Antwort des Menschen gehört zu einer anderen Frage. Ob "
            + ("der Frank-Fix" if frankfix else f"Kaskade {lage['kaskade']}")
            + " im Terminal läuft, hat er noch nicht entschieden, und ohne das fährt das Kit nichts (Kit-BL-637). "
            + (f"Sag ihm jetzt, was kommt: „{jetzt}“ Dann frag ihn" if jetzt else "Frag ihn jetzt")
            + ", genau in diesen vier Zeilen:\n"
            + (stand.FRAGE_BLOCK_FRANKFIX if frankfix else stand.FRAGE_BLOCK)
            + "\nwerkbank.py fahren rufst du erst nach seiner Antwort darauf wieder auf.")


def _git_offen(wurzel):
    """Die Pfade aus git status (je Datei, auch in neuen Ordnern), ohne Anführungszeichen; ohne Git leer."""
    r = subprocess.run(["git", "-C", str(wurzel), "status", "--porcelain", "--untracked-files=all"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        return []
    return [z[3:].split(" -> ", 1)[-1].strip().strip('"') for z in r.stdout.split("\n") if len(z) > 3]


def _buchung_committen(wurzel, n):
    """Welle S121 (Kit-BL-773): Liegt nur die Buchung des letzten Laufs offen, committet das Kit sie selbst. Im Feld lehnte
    es den Lauf darum viermal ab, und der Berater committete sie jedes Mal von Hand und rief noch einmal."""
    return not kitpfade.committen(wurzel, [".budget-ledger"], f"chore(budget): Buchungen bis hierher, Kaskade {n}")


def _dauer(sekunden):
    minuten = int(sekunden // 60)
    return f"{minuten} min {int(sekunden % 60)} s" if minuten else f"{int(sekunden)} s"


class Fahrer:
    """Kit-BL-463 (Welle S37): fährt auf Freigabe des Menschen die Zeile, die stand nennt, im Terminal des Beraters.

    werkbank.py fahren fragt über den Vermittler an (annehmen): Das Kit prüft die Freigabe in der letzten Eingabe des
    Menschen (freigabe; A gilt bis zum Ende der Kaskade, B für einen Lauf), dass sie die Frage aus stand beantwortet
    (gestellte_frage, Welle S91), dass stand eine Zeile nennt und der Baum nichts Offenes trägt, was der Lauf nicht
    selbst schreibt. Den Lauf fährt der Hauptfaden (schleife): Sperre ab, die Zeile ohne die Exit-Zahl in der Shell im
    Vordergrund, „Exit N“ wie von Hand, danach stand, Sperre und Modell wieder. Strg+C hält dort nur den Lauf an, und
    die Freigabe endet. Die Anfragen des Beraters warten so lange (warten_bis_frei) und bekommen dann den Hinweis des
    Kits (hinweise_abholen); jede weitere bis zur nächsten Eingabe des Menschen eine Erinnerung daran
    (erinnerung_abholen, Welle S48)."""

    def __init__(self, wurzel, werkbank=None):
        self.wurzel = Path(wurzel)
        self.werkbank = Path(werkbank) if werkbank else Path(__file__).resolve().parent / "werkbank.py"
        self.schluessel = secrets.token_hex(16)
        self.bedingung = threading.Condition()
        self.auftrag = None
        self.laeuft = False
        self.ende = False
        self.hinweise = []
        self.erinnerung = None  # Welle S48 (Kit-BL-501): Text, ob zugestellt, und die Eingabe dabei
        self.vorher = None  # Welle S52 (Kit-BL-518): wie LM Studio vor dem Start war: voll, Erinnerung, zugestellt
        self.eingabe = None
        self.davor = ()  # Welle S91 (Kit-BL-637): was der Berater vor dieser Eingabe schrieb (texte_davor)
        self.freigegeben = set()  # ("kaskade" oder "frankfix", Kaskade): mit A auf die Frage aus stand freigegeben
        self.gefahren = set()  # Eingaben, auf die schon ein Lauf ging (B gilt für einen)
        self.gezeichnet = set()  # Welle S132 (Kit-BL-801): Eingaben, auf die schon Entwürfe entstanden
        self.neue_freigabe = False  # Welle S121 (Kit-BL-773): Die nächste Anfrage trägt FREIGABE_DA
        self.zu_ende = set()  # Eingaben, deren Freigabe mit Strg+C endete
        self.kaskade_der = {}  # Eingabe mit A: die Kaskade, für die sie gilt
        self.letzter = None  # Welle S40 (Kit-BL-479): Zeile, Exit, Halt und Eingabe des letzten Laufs
        self.strg_c = False
        self.offen = 0  # Welle S51 (Kit-BL-514): Anfragen, die gerade laufen
        self.zuletzt = time.time()  # wann zuletzt eine lief oder ein Lauf endete; die Uhr zählt auch den Ruhezustand
        self.leerlauf_s = LEERLAUF_ENDE_S  # None: kein Ende im Leerlauf

    @contextlib.contextmanager
    def anfrage(self):
        """Welle S51 (Kit-BL-514): Solange eine Anfrage läuft, zählt kein Leerlauf; mit ihrem Ende beginnt er neu."""
        with self.bedingung:
            self.offen += 1
            self.zuletzt = time.time()
        try:
            yield
        finally:
            with self.bedingung:
                self.offen -= 1
                self.zuletzt = time.time()

    def eingabe_merken(self, nachrichten):
        """Die letzte Eingabe des Menschen (letzte_eingabe), für die eine Freigabe gilt. Seit Welle S52 (Kit-BL-520)
        bleibt es dieselbe, wenn Cline den Verlauf verdichtet: Die Bitte um die Verdichtung ändert nichts, und
        derselbe Text an einer anderen Stelle ist dieselbe Eingabe, solange er nicht als letzte Nachricht neu kommt.
        Im Feld rückte das A des Owners nach einer Verdichtung von Stelle 69 auf 19; das Kit nahm es für eine neue
        Antwort und fuhr den Plan, der eben angehalten hatte, ohne ihn noch einmal. Neu ist eine Eingabe seit Welle S91
        (Kit-BL-637), solange der Berater danach nichts schrieb: Nach einer Antwort auf ask_question hängt Cline noch
        eine Nachricht eines Hooks an, und ein zweites A galt darum als das alte. Mit ihr merkt sich das Kit, was der
        Berater davor schrieb (texte_davor)."""
        if verdichtung(nachrichten):
            return
        eingabe = letzte_eingabe(nachrichten)
        neu = eingabe is not None and not any(isinstance(n, dict) and n.get("role") == "assistant"
                                              for n in nachrichten[eingabe[0] + 1:])
        davor = texte_davor(nachrichten, eingabe[0]) if eingabe else ()
        with self.bedingung:
            alt = self.eingabe
            if eingabe and alt and eingabe[1] == alt[1] and not neu:
                return
            self.eingabe, self.davor = eingabe, davor
            # Welle S121 (Kit-BL-773): Das A gilt, sobald es da ist, nicht erst, wenn der Berater fahren ruft
            frage = gestellte_frage(davor) if neu else ""
            self.neue_freigabe = bool(frage and (nur_freigabe(eingabe[1]) or OPTION.match(eingabe[1])))
            if frage == "kaskade" and freigabe(eingabe[1]) == "A" and kaskade_der_frage(davor) is not None:
                self.freigegeben.add(("kaskade", kaskade_der_frage(davor)))

    def belegt(self):
        with self.bedingung:
            return self.laeuft

    def hinweise_abholen(self):
        with self.bedingung:
            hinweise, self.hinweise = self.hinweise, []
            if hinweise and self.erinnerung is not None and not self.erinnerung["zugestellt"]:
                self.erinnerung.update(zugestellt=True, eingabe=self.eingabe)  # Kit-BL-501
            if self.vorher is not None and self.vorher["voll"] in hinweise:
                self.vorher["zugestellt"] = True  # Kit-BL-518
        return hinweise

    def freigabe_abholen(self):
        """Welle S121 (Kit-BL-773): FREIGABE_DA, wenn die Anfrage die Freigabe des Menschen trägt und noch nichts
        danach, sonst None."""
        with self.bedingung:
            da, self.neue_freigabe = self.neue_freigabe, False
        return FREIGABE_DA if da else None

    def vorher_merken(self, voll, erinnerung):
        """Welle S52 (Kit-BL-518): wie LM Studio vor dem Start war. Den Hinweis voll trägt die erste Anfrage
        (hinweise), jede weitere bis zum nächsten Lauf die Erinnerung (vorher_abholen)."""
        with self.bedingung:
            self.hinweise.append(voll)
            self.vorher = {"voll": voll, "erinnerung": erinnerung, "zugestellt": False}

    def vorher_abholen(self):
        """Welle S52 (Kit-BL-518): die Erinnerung, wie LM Studio vor dem Start war, sobald der volle Hinweis
        zugestellt ist, bis der nächste Lauf beginnt (annehmen); sonst None."""
        with self.bedingung:
            v = self.vorher
            return v["erinnerung"] if v and v["zugestellt"] else None

    def erinnerung_abholen(self):
        """Welle S48 (Kit-BL-501): Die Erinnerung an das Ende des letzten Laufs, solange die Anfrage dieselbe
        Eingabe des Menschen trägt wie die, mit der der Hinweis ging; mit einer neuen Eingabe fällt sie weg, ebenso
        mit dem nächsten Lauf (annehmen). Im Feld sah der Berater den Hinweis nur in der einen Anfrage: In der
        nächsten schrieb er dem Menschen, der Lauf laufe noch, und eine Stunde später fragte er nach der Freigabe,
        die noch galt."""
        with self.bedingung:
            e = self.erinnerung
            if e is None or not e["zugestellt"]:
                return None
            if e["eingabe"] != self.eingabe:
                self.erinnerung = None
                return None
            return e["text"]

    def beenden(self):
        """Der Vermittler endet: Wartende Anfragen gehen nicht mehr weiter."""
        with self.bedingung:
            self.ende = True
            self.bedingung.notify_all()

    def warten_bis_frei(self, lebenszeichen):
        """Wartet, bis kein Lauf mehr läuft oder der Vermittler endet; dazwischen alle LEBENSZEICHEN_S Sekunden
        lebenszeichen() (ein OSError daraus geht an den Aufrufer: Cline ist gegangen)."""
        while True:
            with self.bedingung:
                if not self.laeuft or self.ende:
                    return
                self.bedingung.wait(LEBENSZEICHEN_S)
                if not self.laeuft or self.ende:
                    return
            lebenszeichen()

    def lage(self):
        """stand als eigener Prozess, wie der Berater es fährt, nur ohne Beweise in Kopien (stand.OHNE_BEWEIS), gelesen
        mit stand.lage_aus_text; dazu der Text unter text."""
        import stand  # spät: stand zieht den Planer nach
        umgebung = dict(os.environ, **{stand.OHNE_BEWEIS: "1"})  # ohne Beweise in Kopien: eine Sekunde
        try:
            r = subprocess.run([sys.executable, str(self.werkbank), "stand"], cwd=self.wurzel, capture_output=True,
                               text=True, encoding="utf-8", errors="replace", timeout=FAHREN_ZEIT_S - 5,
                               env=umgebung)
            text = r.stdout
        except (OSError, subprocess.SubprocessError) as fehler:
            text = f"stand nicht gelaufen: {fehler}"
        lage = stand.lage_aus_text(text)
        lage["text"] = text
        return lage

    def gilt(self, anfrage):
        """Welle S105 (Kit-BL-714): ob das A des Menschen für die ganze Kaskade in anfrage (JSON mit kaskade) noch gilt,
        nach denselben Regeln wie in annehmen. stand sagt dem Berater dann „fahr weiter“ statt der Frage; im Probelauf
        ließ er sonst den Menschen den Befehl für die Kosten abtippen."""
        try:
            n = json.loads(anfrage or b"{}").get("kaskade")
        except (ValueError, AttributeError):
            return False
        with self.bedingung:
            eingabe, davor, letzter = self.eingabe, self.davor, self.letzter
        if eingabe is None or eingabe in self.zu_ende or self.kaskade_der.get(eingabe, n) != n:
            return False
        if letzter and letzter["halt"] and letzter["eingabe"] == eingabe and letzter.get("halte", 1) > WIEDER_NACH_HALT:
            return False
        art = freigabe(eingabe[1])
        if art == "A" and gestellte_frage(davor) == "kaskade":
            return True
        return ("kaskade", n) in self.freigegeben and (art == "A" or art is None and sagt_weiter(eingabe[1]))

    def annehmen(self):
        """Prüft Freigabe, Zeile und Baum und nimmt den Lauf an (aus dem Faden der Anfrage von werkbank.py fahren);
        liefert (True, Text für den Berater) oder (False, Grund)."""
        import aushaertung  # spät: die Zeilen des Kits
        with self.bedingung:
            if self.laeuft:
                return False, LAEUFT_SCHON
            eingabe, davor = self.eingabe, self.davor
        art = freigabe(eingabe[1]) if eingabe else None
        weiter_ = art is None and eingabe is not None and sagt_weiter(eingabe[1])  # Welle S105 (Kit-BL-714)
        if art is None and not weiter_:
            return False, OHNE_FREIGABE
        if eingabe in self.zu_ende:
            return False, ("Der Mensch hat den letzten Lauf mit Strg+C angehalten; damit endete seine Freigabe. Frag "
                           "ihn, wie es weitergeht (Kit-BL-463).")
        if art == "B" and eingabe in self.gefahren:
            return False, ("Die Freigabe B galt für einen Lauf, und der lief schon. Sag dem Menschen, wie er endete, "
                           "und frag vor dem nächsten wieder mit der Frage aus stand (Kit-BL-463).")
        lage = self.lage()
        zeile, plan, n = lage["zeile"], lage["plan"], lage["kaskade"]
        if weiter_:
            if ("kaskade", n) not in self.freigegeben or art_der_zeile(zeile, plan) == "frankfix":
                return False, OHNE_FREIGABE
            art = "A"
        if not zeile:
            return False, (f"stand nennt keinen Befehl für einen Lauf, also gibt es nichts zu fahren: "
                           f"{lage['schritt'] or lage['text'].strip()[:300]}")
        if art == "A" and self.kaskade_der.setdefault(eingabe, n) != n:
            return False, (f"Die Freigabe A galt für Kaskade {self.kaskade_der[eingabe]}; das ist Kaskade {n}. Frag "
                           "den Menschen wieder mit der Frage aus stand (Kit-BL-463).")
        # Welle S91 (Kit-BL-637): Kaskade 4 im Feld begann ohne die Frage aus stand; das A galt der Frage davor, wie
        # etwas gebaut wird. Der Owner am 2026-12-27: „ich glaube ich wurde als Nutzer garnicht mehr gefragt ob ich
        # die Kaskade automatisch durchlaufen lassen möchte.“ Hat er sie mit A beantwortet, zählt in derselben Kaskade
        # wie bisher auch sein A oder B auf eine andere Frage, etwa nach einem Halt.
        frankfix = art_der_zeile(zeile, plan) == "frankfix"
        lauf = ("frankfix" if frankfix else "kaskade", n)
        if gestellte_frage(davor) == lauf[0]:
            if art == "A":
                self.freigegeben.add(lauf)
        elif lauf not in self.freigegeben:
            return False, andere_frage(lage, frankfix)
        letzter = self.letzter
        # Welle S72 (Kit-BL-571): Bis zur Grenze gilt A nach einem Halt weiter; der Frank-Fix bleibt, wie er war
        grenze = 0 if frankfix else WIEDER_NACH_HALT
        if (letzter and letzter["halt"] and letzter["zeile"] == zeile and letzter["eingabe"] == eingabe
                and letzter.get("halte", 1) > grenze):
            mal = f", zum {letzter['halte']}. Mal hintereinander" if letzter.get("halte", 1) > 1 else ""
            return False, (f"Derselbe Befehl hielt eben an (Exit {letzter['code']}){mal}. Leg dem Menschen Ursache "
                           "und Vorschlag vor; noch einmal fährt ihn das Kit erst nach seiner neuen Antwort "
                           "(Kit-BL-479, Kit-BL-571).")
        erlaubt = set()
        if zeile == aushaertung.befehl_abschluss(plan):
            erlaubt = {".budget-ledger", (Path(plan).parent / f"kaskade-{n}-abschluss-fragen.md").as_posix()}
        elif "team-status" in zeile and "--rollen-abschluss" in zeile:
            erlaubt = {".budget-ledger"}
        offen = [p for p in _git_offen(self.wurzel) if p not in erlaubt]
        if offen == [".budget-ledger"] and _buchung_committen(self.wurzel, n):
            offen = []
        if offen:
            return False, (f"Im Baum liegt noch etwas offen: {', '.join(offen[:5])}{' …' if len(offen) > 5 else ''}. "
                           "Erst committen, was stand nennt (eine Datei des Menschen erst auf seine Antwort), dann "
                           "werkbank.py fahren noch einmal; die Freigabe gilt weiter (Kit-BL-463).")
        with self.bedingung:
            if self.laeuft:
                return False, LAEUFT_SCHON
            self.auftrag = {"zeile": zeile, "freigabe": art, "kaskade": n, "eingabe": eingabe,
                            "art": art_der_zeile(zeile, plan)}
            self.laeuft = True
            self.erinnerung = None  # Kit-BL-501: Sie galt dem Lauf davor
            self.vorher = None  # Kit-BL-518: Sie galt der Zeit bis zum ersten Lauf
            self.gefahren.add(eingabe)
            self.bedingung.notify_all()
        if art_der_zeile(zeile, plan) == "frankfix":  # Welle S65 (Kit-BL-554): Frank-Fix, nicht Kaskade
            weiter = "für den Frank-Fix" if art == "A" else "für diesen einen Lauf"
        else:
            weiter = (f"bis Kaskade {n} durch ist" if art == "A" else "für diesen einen Lauf")
        return True, (f"Der Lauf startet jetzt im Terminal des Beraters (Freigabe {art}, {weiter}): {zeile}\n"
                      "Er läuft ohne dich. Deine nächste Anfrage wartet, bis er endet; dann trägt sie einen Hinweis "
                      "des Kits mit Exit, Verlauf und dem nächsten Schritt von stand. Ruf bis dahin nichts weiter auf "
                      "(Kit-BL-463).")

    def annehmen_spezialist(self, anfrage):
        """Welle S132 (Kit-BL-801): Der Berater holt einen Spezialisten dazu (spezialist.design, spezialist.nimm). Der
        braucht die Karte, also ruht der Berater so lange wie bei einem Lauf; danach trägt seine Anfrage den Hinweis
        (spezialist.hinweis). Ein A braucht es nicht: Es entstehen nur Dateien unter dem Notizordner. Auf eine Eingabe
        des Menschen zeichnet es einmal; was anders werden soll, sagt er, nicht der Berater."""
        try:
            daten = json.loads(anfrage or b"{}")
            was, ordner, nr = daten["was"], str(daten["ordner"]), daten.get("nr")
            auftrag = {"art": "spezialist", "was": was, "ordner": ordner, "nr": nr,
                       "aufruf": spezialist.aufruf(self.werkbank, was, ordner, nr)}
        except (ValueError, KeyError, TypeError, AttributeError):
            return False, "Die Anfrage an den Spezialisten ist nicht in Form (Kit-BL-801)."
        with self.bedingung:
            if self.laeuft:
                return False, LAEUFT_SCHON
            if was == "zeichne" and self.eingabe in self.gezeichnet:
                return False, spezialist.SCHON_GEZEICHNET
            if was == "zeichne":
                self.gezeichnet.add(self.eingabe)
            self.auftrag = dict(auftrag, eingabe=self.eingabe)
            self.laeuft = True
            self.erinnerung = None
            self.bedingung.notify_all()
        return True, spezialist.angenommen(auftrag, self.wurzel)

    def schleife(self, halter):
        """Der Hauptfaden des Vermittlers: wartet bis Strg+C und fährt dazwischen jeden angenommenen Lauf."""
        while True:
            self.ein_lauf(halter, self.naechster())

    def naechster(self):
        """Wartet auf den nächsten angenommenen Lauf und nimmt ihn (Strg+C kommt dazwischen: KeyboardInterrupt). Lief
        leerlauf_s Sekunden lang keine Anfrage und kein Lauf, wirft er Leerlauf (Welle S51, Kit-BL-514)."""
        with self.bedingung:
            while self.auftrag is None:
                if (self.leerlauf_s and not self.offen and not self.laeuft
                        and time.time() - self.zuletzt >= self.leerlauf_s):
                    raise Leerlauf(f"{self.leerlauf_s // 60} Minuten ohne Anfrage")
                self.bedingung.wait(1.0)
            auftrag, self.auftrag = self.auftrag, None
        return auftrag

    def ein_lauf(self, halter, auftrag):
        """Fährt den Lauf (fahren); danach, auch nach einem Fehler, gehen die wartenden Anfragen weiter, und der
        Leerlauf beginnt neu (Welle S51)."""
        try:
            return (self.spezialist if auftrag.get("art") == "spezialist" else self.fahren)(halter, auftrag)
        finally:
            with self.bedingung:
                self.laeuft = False
                self.zuletzt = time.time()
                self.bedingung.notify_all()

    def _strg_c(self, *_):
        self.strg_c = True

    def im_terminal(self, aufruf):
        """Fährt aufruf im Vordergrund des Terminals und zeigt „Exit N“ wie von Hand; Strg+C trifft nur ihn, der Berater
        bleibt (self.strg_c). Liefert (Exit, Sekunden, Mitschnitt von stderr)."""
        self.strg_c, alt = False, None
        try:
            alt = signal.signal(signal.SIGINT, self._strg_c)  # Strg+C trifft den Lauf, der Berater bleibt
        except ValueError:  # nicht im Hauptfaden (nur in Tests)
            pass
        start = time.monotonic()
        mit = StderrMitschnitt()  # Welle S77c (Kit-BL-579): stderr wie vorher im Terminal, das Ende für den Hinweis
        faden = None
        try:
            prozess = subprocess.Popen(aufruf, cwd=self.wurzel, stderr=subprocess.PIPE)
            faden = threading.Thread(target=mit.lesen, args=(prozess.stderr,), daemon=True)
            faden.start()
            code = prozess.wait()
            if code < 0:  # vom Signal beendet: wie die Shell 128 und die Nummer, nach Strg+C also 130
                code = 128 - code
            elif self.strg_c and sys.platform == "win32":  # dort endet die Kette nach Strg+C mit 1 oder 3221225786
                code = 130
        except OSError as fehler:
            sys.stderr.write(f"[consultant] Lauf nicht gestartet: {fehler}\n")
            code = 127
        finally:
            if faden is not None:
                faden.join(NACHLESEN_S)
                if not faden.is_alive():  # hält ein Kind des Laufs stderr noch offen, bleibt der Faden bis dahin
                    prozess.stderr.close()
            if alt is not None:
                signal.signal(signal.SIGINT, alt)
        dauer = time.monotonic() - start
        print(f"Exit {code}", flush=True)
        return code, dauer, mit

    def spezialist(self, halter, auftrag):
        """Welle S132 (Kit-BL-801): Der Spezialist arbeitet im Terminal des Beraters, mit der Karte für sich; danach
        Sperre und Modell wieder und der Hinweis für die nächste Anfrage."""
        meldung.info("consultant", "Der Berater holt einen Spezialisten dazu (Kit-BL-801): " + auftrag["ordner"])
        halter.frei()
        code, dauer, _ = self.im_terminal(auftrag["aufruf"])
        code = 130 if self.strg_c else code
        with self.bedingung:
            self.hinweise.append(spezialist.hinweis(auftrag, code, dauer, self.wurzel))
            self.erinnerung = {"text": spezialist.erinnern(auftrag, code, time.strftime("%H:%M")), "zugestellt": False,
                               "eingabe": None}
        meldung.info("consultant", f"Der Spezialist ist fertig nach {_dauer(dauer)}, Exit {code}; der Berater macht "
                                   "weiter, sobald Sperre und Modell wieder da sind")
        halter.wieder(WIEDER_S)
        return code

    def fahren(self, halter, auftrag):
        """Ein Lauf: Sperre ab (das Modell bleibt geladen), die Zeile ohne die Exit-Zahl in bash, unter Windows in pwsh
        (in_der_shell), im Vordergrund des Terminals, „Exit N“, dann stand, Sperre und Modell wieder und der Hinweis für
        die nächste Anfrage."""
        import aushaertung
        import protokoll
        notizen = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen")
        notizen = notizen if notizen.is_absolute() else self.wurzel / notizen
        try:
            vorher = len(protokoll.lies(notizen))
        except (OSError, ValueError):
            vorher = None
        befehl = aushaertung.ohne_ende(auftrag["zeile"])
        meldung.info("consultant", f"Lauf auf Freigabe {auftrag['freigabe']} des Menschen (Kit-BL-463): {befehl}")
        halter.frei()
        code, dauer, mit = self.im_terminal(in_der_shell(befehl))
        abgebrochen = self.strg_c or code == 130
        if abgebrochen:
            self.zu_ende.add(auftrag["eingabe"])
        halt = abgebrochen or not bewertung(auftrag.get("art", "?"), code)[0]
        davor, halte = self.letzter, 0  # Welle S72 (Kit-BL-571): Halte desselben Befehls mit derselben Eingabe
        if halt:
            gleich = bool(davor and davor["halt"] and davor["zeile"] == auftrag["zeile"]
                          and davor["eingabe"] == auftrag["eingabe"])
            halte = (davor.get("halte", 1) if gleich else 0) + 1
        self.letzter = {"zeile": auftrag["zeile"], "code": code, "eingabe": auftrag["eingabe"], "halt": halt,
                        "halte": halte}
        if auftrag.get("art") == "frankfix" and not halt:  # Kit-BL-637: Der nächste Frank-Fix braucht die Frage neu
            with self.bedingung:
                self.freigegeben.discard(("frankfix", auftrag.get("kaskade")))
                if self.eingabe == auftrag["eingabe"]:
                    self.davor = ()
        auftrag = dict(auftrag, halte=halte)
        try:
            neu = protokoll.lies(notizen)[vorher:] if vorher is not None else []
        except (OSError, ValueError):
            neu = []
        lage = self.lage()
        if auftrag.get("art") == "sequenz" and code in (2, 3) and not abgebrochen:  # Welle S136 (Kit-BL-839)
            auftrag["start"] = startgruende(self.wurzel)
        if auftrag.get("art") == "frankfix":  # Welle S124 (Kit-BL-784): womit er es sich ansieht
            import handabnahme  # spät, wie stand
            lage["ansehen"] = handabnahme.ansehen(self.wurzel)
        with self.bedingung:  # vor der Sperre: Kommt sie nicht wieder, trägt die wartende Anfrage ihn trotzdem
            self.hinweise.append(self.hinweis(auftrag, befehl, code, dauer, abgebrochen, neu, lage,
                                              terminal=meldung_im_terminal(mit.text())))
            self.erinnerung = {"text": self.erinnern(auftrag, befehl, code, abgebrochen, time.strftime("%H:%M")),
                               "zugestellt": False, "eingabe": None}
        meldung.info("consultant", f"Lauf zu Ende nach {_dauer(dauer)}, Exit {code}; der Berater macht weiter, sobald "
                                   "Sperre und Modell wieder da sind")
        halter.wieder(WIEDER_S)
        return code

    @staticmethod
    def hinweis(auftrag, befehl, code, dauer, abgebrochen, eintraege, lage, terminal=""):
        """Der Hinweis des Kits an den Berater nach einem Lauf: Exit und was er heißt (Welle S40), Verlauf im
        Protokoll, stand, Freigabe. Endet der Lauf nicht im normalen Gang, auch die Meldung im Terminal (terminal,
        meldung_im_terminal; Welle S77c, Kit-BL-579)."""
        import protokoll
        import stand  # spät: stand zieht den Planer nach
        normal, bedeutung = bewertung(auftrag.get("art", "?"), code)
        teile = [f"[Hinweis des Kits] Der Lauf ist zu Ende (Kit-BL-463): {befehl} endete nach {_dauer(dauer)} mit "
                 f"Exit {code}" + (", der Mensch hat ihn mit Strg+C angehalten." if abgebrochen else ".")
                 + ("" if abgebrochen else f" {bedeutung}")]
        if terminal and not normal and not abgebrochen and not auftrag.get("start"):
            teile.append(f"Die Meldung im Terminal (Kit-BL-579): „{terminal}“ Lies sie zuerst; den Code des Kits "
                         "brauchst du dafür nicht.")
        if eintraege:
            zeilen = [f"{e.get('art') or '?'} {protokoll.lesbar(e)}"[:160] for e in eintraege[-8:]]
            davor = f" (dazu {len(eintraege) - 8} davor)" if len(eintraege) > 8 else ""
            teile.append(f"Protokoll des Laufs{davor}: " + "; ".join(zeilen) + ".")
        else:
            teile.append("Im Protokoll der Werkbank steht dazu nichts Neues.")
        if lage.get("schritt"):
            teile.append(f"stand sagt jetzt: {lage['schritt']}"
                         + (f" Befehl: {lage['zeile']}" if lage.get("zeile") else ""))
        if abgebrochen:
            teile.append("Damit ist die Freigabe zu Ende: Frag den Menschen, wie es weitergeht; fahr nichts ohne seine "
                         "neue Antwort.")
        elif auftrag.get("start"):
            teile.append(start_hielt(auftrag))
        elif auftrag.get("art") == "frankfix":  # Welle S65 (Kit-BL-554)
            teile.append(FRANKFIX_ENDE + ("" if normal else " Bei Exit 6 legst du ihm je Fehler ohne Fix vor, was "
                                          "der Test zeigte oder wo der Fund steht, mit deinem Vorschlag."))
            if normal and lage.get("ansehen"):  # Welle S124 (Kit-BL-784)
                teile.append(lage["ansehen"])
        elif stand.ROTE_TESTS in str(lage.get("schritt") or ""):  # Welle S105 (Kit-BL-724)
            teile.append("Das ist ein Halt, den nur der Mensch löst, auch wenn sein A noch gilt: Stell ihm die Frage aus "
                         "dem Schritt von stand, mit dem, was der Test verlangt und was das Programm heute tut, und "
                         "warte auf seine Antwort. Am Auftrag liegt es nicht; ändere ihn nicht.")
        elif not normal and auftrag.get("freigabe") == "A" and auftrag.get("halte", 1) <= WIEDER_NACH_HALT:
            teile.append(f"Das ist ein Halt, kein normaler Gang. Die Freigabe A gilt weiter, bis Kaskade "
                         f"{auftrag.get('kaskade')} durch ist (Kit-BL-571): Such die Ursache in der Meldung im "
                         "Terminal, im Protokoll und, hielt plan an, im Entwurf unter notizen/plan/. Richte, was du "
                         "belegen kannst und richten darfst, etwa die Form eines Texts im Auftrag; lag es am Modell, "
                         "richtest du nichts. Dann committest du, sagst dem Menschen in einem Satz, was hielt und was "
                         "du getan hast, und fährst denselben Befehl ohne neue Frage mit werkbank.py fahren. Braucht "
                         "die Ursache ihn (eine Entscheidung, ein Fund an ihn, eine Ursache, die du nicht belegen "
                         "kannst), legst du ihm Ursache und Vorschlag vor und wartest auf seine Antwort. Hält derselbe "
                         f"Befehl {WIEDER_NACH_HALT + 1}-mal hintereinander an, fährt ihn das Kit erst nach seiner "
                         "neuen Antwort.")
        elif not normal:
            teile.append("Das ist ein Halt, kein normaler Gang: Leg dem Menschen Ursache und Vorschlag vor"
                         + (f", auch mit Freigabe A: Derselbe Befehl hielt jetzt {auftrag.get('halte', 1)}-mal "
                            "hintereinander an. Noch einmal fährt ihn das Kit erst nach seiner neuen Antwort "
                            "(Kit-BL-479, Kit-BL-571)." if auftrag.get("freigabe") == "A" else
                            "; denselben Befehl fährt das Kit erst nach seiner neuen Antwort (Kit-BL-479)."))
        elif auftrag["freigabe"] == "A":
            teile.append(f"Das ist der normale Gang. Die Freigabe A gilt weiter, bis Kaskade {auftrag['kaskade']} "
                         "durch ist: Nennt stand wieder "
                         "einen Befehl, committest du vorher, was stand nennt, und fährst ihn ohne neue Frage mit "
                         "werkbank.py fahren. Braucht ein Schritt den Menschen (eine Entscheidung, ein Fund an ihn, "
                         "ein Halt, dessen Ursache du nicht belegen kannst), hältst du an und fragst ihn.")
        else:
            teile.append("Die Freigabe B galt für diesen Lauf: Sag dem Menschen kurz, wie er endete, und frag vor dem "
                         "nächsten wieder mit der Frage aus stand.")
        return " ".join(teile)

    @staticmethod
    def erinnern(auftrag, befehl, code, abgebrochen, uhrzeit):
        """Welle S48 (Kit-BL-501): die Erinnerung an das Ende des Laufs, die jede weitere Anfrage bis zur nächsten
        Eingabe des Menschen trägt; kurz und nur, was bis dahin wahr bleibt. Den Stand nennt stand."""
        normal = bewertung(auftrag.get("art", "?"), code)[0]
        satz = (f"[Hinweis des Kits] Zur Erinnerung (Kit-BL-501): Der Lauf {befehl} ist um {uhrzeit} zu Ende gegangen, "
                f"mit Exit {code}.{NUR_FRAGEN_OFFEN if normal and code == 46 else ''} Es läuft nichts mehr, und du "
                "wartest auf keinen Lauf.")
        if abgebrochen:
            satz += (" Der Mensch hat ihn mit Strg+C angehalten, und seine Freigabe ist zu Ende: Frag ihn, wie es "
                     "weitergeht.")
        elif auftrag.get("start"):  # stand weiß davon nichts
            return satz + " " + start_hielt(auftrag)
        elif auftrag.get("art") == "frankfix":  # Welle S65 (Kit-BL-554)
            satz += " " + FRANKFIX_ENDE
        elif not normal and auftrag.get("freigabe") == "A" and auftrag.get("halte", 1) <= WIEDER_NACH_HALT:
            satz += (" Das war ein Halt; die Freigabe A des Menschen gilt weiter, bis Kaskade "
                     f"{auftrag.get('kaskade')} durch ist (Kit-BL-571): Richte, was du belegen kannst, sag ihm in "
                     "einem Satz, was hielt, und fahr denselben Befehl ohne neue Frage mit werkbank.py fahren; braucht "
                     "die Ursache ihn, legst du ihm Ursache und Vorschlag vor.")
        elif not normal:
            satz += (" Das war ein Halt: Leg dem Menschen Ursache und Vorschlag vor; denselben Befehl fährt das Kit "
                     "erst nach seiner neuen Antwort.")
        elif auftrag["freigabe"] == "A":
            satz += (f" Die Freigabe A des Menschen gilt weiter, bis Kaskade {auftrag['kaskade']} durch ist: Nennt "
                     "stand einen Befehl, fährst du ihn ohne neue Frage mit werkbank.py fahren.")
        else:
            satz += " Die Freigabe B galt diesem Lauf: Vor dem nächsten fragst du den Menschen wieder."
        return satz + " Was jetzt gilt, sagt werkbank.py stand."


class _Halter:
    """Die Sitzung des Beraters mit LM Studio (Kit-BL-463): frei() gibt für einen Lauf die Sperre ab, ohne das Modell
    zu entladen; wieder() nimmt eine neue Sitzung und das Modell. Strg+C außerhalb eines Laufs räumt auf wie vorher.
    anfang hält fest, wie LM Studio beim ersten Start war (Kit-BL-507): server_aus und ohne_modell, sonst None."""

    def __init__(self, url, modell):
        self.url, self.modell, self.sitzung, self.anfang = url, modell, None, None
        self.takt, self.laufend, self.bild, self.zuletzt = threading.Condition(), 0, False, 0.0  # Welle S96
        self.gestoppt = False  # Welle S53 (Kit-BL-523): ob der Austritt den Server stoppte, den das Kit gestartet hatte

    def __enter__(self):
        self.wieder()
        return self

    def wieder(self, frist_s=0):
        """Eine neue Sitzung mit dem Modell; ist die Sperre belegt, bis frist_s Sekunden lang alle 2 s noch einmal."""
        ende = time.monotonic() + frist_s
        while True:
            sitzung = lmsteuerung.Sitzung(url=self.url)
            try:
                sitzung = sitzung.__enter__() or sitzung
            except lmsteuerung.LmStudioFehler:
                if time.monotonic() >= ende:
                    raise
                time.sleep(2)
                continue
            if self.anfang is None and lmsteuerung.HOSTER == "lmstudio" and hasattr(sitzung, "server_gestartet"):
                # Welle S50 (Kit-BL-507): vorher und benutzt sind, was beim Eintritt geladen war
                da = set(getattr(sitzung, "vorher", None) or ()) | set(getattr(sitzung, "benutzt", None) or ())
                self.anfang = {"server_aus": bool(sitzung.server_gestartet), "ohne_modell": not da}
            try:
                sitzung.bild = self.bild  # Welle S96: nach einem Lauf wieder so wie davor
                sitzung.modell(self.modell)
            except BaseException:
                sitzung.__exit__(*sys.exc_info())
                raise
            self.sitzung, self.zuletzt = sitzung, time.monotonic()
            return

    def rein(self, bild=False):
        """Vor jeder Anfrage des Beraters (Welle S96, Kit-BL-694): Sein Modell ist geladen, ohne den Teil für Bilder,
        dann schreibt es doppelt so schnell, oder mit ihm, wenn das Gespräch ein Bild trägt. Nach einer Pause sieht es
        nach, ob LM Studio es entladen hat. Geht es nicht, steht der Grund auf stderr, und die Anfrage geht weiter wie
        bis Welle S95. Danach raus."""
        with self.takt:
            while self.laufend and bild != self.bild:
                self.takt.wait()
            if self.sitzung is not None and (bild != self.bild or not self.laufend and time.monotonic() - self.zuletzt
                                             > zugleich.NEU_PRUEFEN_S):
                self.sitzung.bild = bild
                try:
                    self.sitzung.modell(self.modell)
                except lmsteuerung.LmStudioFehler as fehler:
                    sys.stderr.write(f"[consultant] Modell nicht geladen: {fehler}\n")
            self.bild, self.zuletzt = bild, time.monotonic()
            self.laufend += 1

    def raus(self):
        with self.takt:
            self.laufend, self.zuletzt = self.laufend - 1, time.monotonic()
            self.takt.notify_all()

    def frei(self):
        sitzung, self.sitzung = self.sitzung, None
        if sitzung is not None:
            sitzung.__exit__(None, None, None)

    def abbruch(self):
        if self.sitzung is not None:
            self.sitzung.abbruch()

    def __exit__(self, *fehler):
        sitzung, self.sitzung = self.sitzung, None
        self.gestoppt = bool(sitzung is not None and getattr(sitzung, "server_gestartet", False))  # Kit-BL-523
        return sitzung.__exit__(*fehler) if sitzung is not None else False


class _OhneSitzung:
    """Der Halter über OpenRouter (lauf_entfernt): keine Sperre, kein Modell (Kit-BL-463)."""

    def frei(self):
        pass

    def wieder(self, frist_s=0):
        pass


# Welle S45 (Kit-BL-493): Nach dem Update auf S44 startete Cline den Berater mit der Antwort des Menschen neu; er
# handelte aus seinem alten Verlauf, schrieb den nächsten Auftrag und las den Stand erst danach.
NEU_GESTARTET = ("[Hinweis des Kits] Der Berater ist eben neu gestartet, etwa nach einem Update des Kits (Kit-BL-493): "
                 "Was in deinem Verlauf über den Stand steht, kann veraltet sein. Fahr zuerst werkbank.py stand, dann "
                 "handelst du auf die Nachricht des Menschen, mit dem nächsten Schritt, den stand nennt.")

# Welle S50 (Kit-BL-507): Für die Handabnahme beendete der Owner den Berater; das Kit entlud dabei das Modell und
# stoppte den Server von LM Studio, den es gestartet hatte. Neu gestartet fand der Berater beides wieder an, sah den
# Zustand nicht, den der Owner beim Ausprobieren gesehen hatte, und erklärte ihn mit einem Absturz, den er selbst
# ausgelöst hatte (Kit-BL-508). Die erste Anfrage nach dem Start sagt ihm jetzt, wie LM Studio bis eben war.
LM_STUDIO_AUS = ("[Hinweis des Kits] Bis eben lief LM Studio nicht (Kit-BL-507): Für dich hat das Kit den Server "
                 "gestartet und dein Modell geladen; beendet der Mensch dich oder endest du nach "
                 f"{LEERLAUF_ENDE_S // 60} Minuten ohne Anfrage von selbst (Kit-BL-514), entlädt es das Modell und "
                 "stoppt den Server wieder. Hat er in der Zeit ein Programm ausprobiert, das LM Studio braucht, "
                 "fand es weder Server noch Modell. Das siehst du nicht nach: Solange du läufst, ist LM Studio an "
                 "und dein Modell geladen. Was er von seinem Lauf berichtet, ist die Tatsache.")
OHNE_MODELL = ("[Hinweis des Kits] Bis eben war in LM Studio kein Modell geladen (Kit-BL-507): Für dich hat das Kit "
               "eben dein Modell geladen. Hat der Mensch in der Zeit ein Programm ausprobiert, das LM Studio braucht, "
               "fand es den Server, aber kein Modell. Das siehst du nicht nach: Solange du läufst, ist dein Modell "
               "geladen. Was er von seinem Lauf berichtet, ist die Tatsache.")


def lm_studio_vorher(anfang, fenster=None, start=None):
    """Kit-BL-507: der Hinweis für die erste Anfrage, wie LM Studio vor dem Start des Beraters war (anfang aus
    _Halter.anfang): LM_STUDIO_AUS, OHNE_MODELL oder None (es war schon ein Modell geladen, oder es ist unbekannt).
    Seit Welle S53 (Kit-BL-523) mit fenster (lmzeiten.bis_eben zu start) LM_STUDIO_AUS_FENSTER mit den Zeiten."""
    if not anfang:
        return None
    if anfang.get("server_aus"):
        return LM_STUDIO_AUS_FENSTER.format(**_fenster_werte(fenster, start)) if fenster else LM_STUDIO_AUS
    return OHNE_MODELL if anfang.get("ohne_modell") else None


# Welle S52 (Kit-BL-518): Den Hinweis von Kit-BL-507 trug nur die erste Anfrage; Cline speichert die Nachricht ohne ihn,
# und schon die nächste Anfrage trug ihn nicht mehr. Im Feld meldete der Owner danach, sein Programm habe zweimal keinen
# Aufruf an LM Studio durchbekommen; der Berater sah selbst nach, fand LM Studio an, riet, das Laden dauere zu lange,
# und schnitt darauf die nächste Kaskade. Der Server war von 19:42 bis zu seinem Start um 22:22 aus gewesen (das Log
# von LM Studio zeigt keine einzige Anfrage). Bis zum nächsten Lauf trägt jede weitere Anfrage jetzt diese Erinnerung.
LM_STUDIO_AUS_NOCH = ("[Hinweis des Kits, bis zum nächsten Lauf] Bis zu deinem Start am {zeit} lief LM Studio nicht "
                      "(Kit-BL-507, Kit-BL-518): Was der Mensch davor ausprobierte, fand keinen Server. Kein Aufruf "
                      "an LM Studio kam an, auch kein Befehl, ein Modell zu laden. Das siehst du nicht nach: Seit "
                      "deinem Start läuft LM Studio. Was er von seinem Lauf berichtet, ist die Tatsache.")
OHNE_MODELL_NOCH = ("[Hinweis des Kits, bis zum nächsten Lauf] Bis zu deinem Start am {zeit} war in LM Studio kein "
                    "Modell geladen (Kit-BL-507, Kit-BL-518): Was der Mensch davor ausprobierte, fand den Server, aber "
                    "kein Modell. Das siehst du nicht nach: Seit deinem Start ist dein Modell geladen. Was er von "
                    "seinem Lauf berichtet, ist die Tatsache.")


def lm_studio_noch(anfang, zeit, fenster=None, start=None):
    """Welle S52 (Kit-BL-518): die Erinnerung, wie LM Studio vor dem Start war, für jede Anfrage nach der ersten bis
    zum nächsten Lauf; zeit wie „18.12. um 22:22“. None, wo lm_studio_vorher nichts sagt. Seit Welle S53 (Kit-BL-523)
    mit fenster die Zeiten, in denen LM Studio aus war (LM_STUDIO_AUS_FENSTER_NOCH)."""
    vorher = lm_studio_vorher(anfang)
    if vorher is None:
        return None
    if vorher == LM_STUDIO_AUS and fenster:
        return LM_STUDIO_AUS_FENSTER_NOCH.format(**_fenster_werte(fenster, start))
    return (LM_STUDIO_AUS_NOCH if vorher == LM_STUDIO_AUS else OHNE_MODELL_NOCH).format(zeit=zeit)


# Welle S53 (Kit-BL-522, Kit-BL-523): Im Feld beendete der Owner den Berater für die Handabnahme von Kaskade 13, damit
# kein Modell geladen sei; das Kit stoppte dabei auch den Server, und sein Programm fand keinen. Jede Anfrage danach
# trug den Hinweis von Kit-BL-518, und doch schrieb der Berater, es gehe nicht, „selbst wenn der Server läuft“,
# und schlug darauf die nächste Kaskade vor; um 14:07 bezog er den Hinweis eines späteren Starts (LM Studio aus seit
# seinem Ende im Leerlauf um 13:19) auf dieselbe Handabnahme. Kennt das Kit die Zeiten (lmzeiten), nennt der Hinweis
# sie und sagt, was aus einem Versuch in ihnen folgt und was nicht.
FENSTER_FOLGE = ("Was der Mensch {wann} ausprobierte und LM Studio braucht, fand keinen Server; kein Aufruf kam an, "
                 "auch kein Befehl, ein Modell zu laden. Das siehst du nicht nach: Seit deinem Start läuft LM Studio. "
                 "Was er sah, ist die Tatsache; dass sein Programm mit laufendem LM Studio nicht geht, folgt daraus "
                 "nicht, und darauf schneidest du keine Kaskade (Kit-BL-522). Schlug es {wann} fehl, fragst du ihn "
                 "zuerst, mit einer Frage: **A** — es soll auch gehen, wenn LM Studio ganz aus ist, so wie eben; das "
                 "wird der Auftrag der nächsten Kaskade. **B** — es reicht, wenn LM Studio läuft; dann probiert er es "
                 "noch einmal und beendet dich dafür nicht.")
LM_STUDIO_AUS_FENSTER = ("[Hinweis des Kits] LM Studio war aus {fenster} (Kit-BL-507, Kit-BL-523): Für dich hat das "
                         "Kit den Server gestartet und dein Modell geladen; beendet der Mensch dich oder endest du "
                         f"nach {LEERLAUF_ENDE_S // 60} Minuten ohne Anfrage von selbst (Kit-BL-514), entlädt es "
                         "das Modell und stoppt den Server wieder. " + FENSTER_FOLGE)
LM_STUDIO_AUS_FENSTER_NOCH = ("[Hinweis des Kits, bis zum nächsten Lauf] LM Studio war aus {fenster} (Kit-BL-507, "
                              "Kit-BL-518, Kit-BL-523). " + FENSTER_FOLGE)


def _fenster_werte(fenster, start):
    return {"fenster": lmzeiten.satz(fenster, start), "wann": "in dieser Zeit" if len(fenster) == 1 else
            "in diesen Zeiten"}


def _fahrer_anbinden(server, fahrer, wurzel):
    """Hängt den Fahrer an den Vermittler und legt fahren_datei an (Kit-BL-463); eine Attrappe ohne
    RequestHandlerClass bleibt ohne. Die erste Anfrage danach trägt NEU_GESTARTET (Kit-BL-493). Liefert den Pfad der
    Datei oder None. Rechnet das Modell auf diesem Rechner, bucht der Vermittler auch den Strom der Gespräche (Welle
    S91, Kit-BL-422)."""
    klasse = getattr(server, "RequestHandlerClass", None)
    if not (isinstance(klasse, type) and issubclass(klasse, _Vermittler)):
        return None
    klasse.fahrer = fahrer
    if klasse.schluessel is None and strom.hier(klasse.ziel):
        klasse.gespraech = strom.Gespraech(strom.notizen(wurzel))
    with fahrer.bedingung:
        fahrer.hinweise.append(NEU_GESTARTET)
    pfad = fahren_datei()
    daten = {"port": server.server_address[1], "schluessel": fahrer.schluessel, "pid": os.getpid(),
             "wurzel": os.path.realpath(str(wurzel))}
    try:
        pfad.unlink(missing_ok=True)
        griff = os.open(pfad, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(griff, "w", encoding="utf-8") as datei:
            json.dump(daten, datei)
    except OSError as fehler:
        sys.stderr.write(f"[consultant] Selbst fahren nicht möglich, {pfad}: {fehler}\n")
        return None
    print("Selbst fahren auf Freigabe (Kit-BL-463): Der Berater fährt die Zeile von stand hier; Strg+C hält dann nur "
          "den Lauf an" + (". Fragt Windows danach „Terminate batch job (Y/N)?“ oder „Batchvorgang abbrechen (J/N)?“, "
                           "tippe Y oder J und Enter (Kit-BL-744)" if sys.platform == "win32" else ""), flush=True)
    return pfad


def _fahrer_abbauen(pfad, fahrer):
    """Löscht fahren_datei, wenn sie noch die dieses Vermittlers ist."""
    if pfad is None:
        return
    try:
        if json.loads(pfad.read_text(encoding="utf-8")).get("schluessel") == fahrer.schluessel:
            pfad.unlink()
    except (OSError, ValueError, AttributeError):
        pass


def freigabe_gilt(wurzel, n):
    """Welle S105 (Kit-BL-714): ob der laufende Vermittler sagt, dass das A des Menschen für die ganze Kaskade n noch
    gilt (Fahrer.gilt). False auch ohne ihn, für ein anderes Projekt oder mit einem von vor dieser Welle."""
    try:
        daten = json.loads(fahren_datei().read_text(encoding="utf-8"))
        port, schluessel, ort = int(daten["port"]), str(daten["schluessel"]), str(daten["wurzel"])
    except (OSError, ValueError, KeyError, TypeError):
        return False
    if not gleicher_ordner(ort, wurzel):
        return False
    verbindung = http.client.HTTPConnection("127.0.0.1", port, timeout=3)
    try:
        verbindung.request("POST", FREIGABE_PFAD, body=json.dumps({"kaskade": n}).encode("utf-8"),
                           headers={KOPF_SCHLUESSEL: schluessel, "Content-Type": "application/json"})
        antwort = json.loads(verbindung.getresponse().read() or b"{}")
    except (OSError, ValueError, http.client.HTTPException):
        return False
    finally:
        verbindung.close()
    return isinstance(antwort, dict) and antwort.get("ok") is True


def _bitten(wurzel, pfad, daten, wer, ohne_berater):
    """Bittet den laufenden Vermittler dieses Projekts unter pfad um etwas. Liefert (Exit, Text): 0 angenommen, 3
    abgelehnt (der Grund im Text), 4 ohne erreichbaren Vermittler (ohne_berater)."""
    try:
        datei = json.loads(fahren_datei().read_text(encoding="utf-8"))
        port, schluessel, ort = int(datei["port"]), str(datei["schluessel"]), str(datei["wurzel"])
    except (OSError, ValueError, KeyError, TypeError):
        return 4, ohne_berater
    if not gleicher_ordner(ort, wurzel):
        return 3, (f"Der Berater läuft für {ort}, nicht für {os.path.realpath(str(wurzel))}: {wer} "
                   "startet nur aus der Wurzel seines Projekts (Kit-BL-463).")
    verbindung = http.client.HTTPConnection("127.0.0.1", port, timeout=FAHREN_ZEIT_S)
    try:
        verbindung.request("POST", pfad, body=json.dumps(daten).encode("utf-8"),
                           headers={KOPF_SCHLUESSEL: schluessel, "Content-Type": "application/json"})
        antwort = json.loads(verbindung.getresponse().read() or b"{}")
    except (OSError, ValueError):
        return 4, ohne_berater
    finally:
        verbindung.close()
    if not isinstance(antwort, dict) or "ok" not in antwort:
        return 4, ohne_berater
    return (0 if antwort["ok"] is True else 3), str(antwort.get("text") or "")


def fahren_rufen(wurzel):
    """werkbank.py fahren (Kit-BL-463): bittet den laufenden Vermittler, die Zeile von stand zu fahren. Liefert (Exit,
    Text): 0 angenommen, 3 abgelehnt (der Grund im Text), 4 ohne erreichbaren Vermittler."""
    return _bitten(wurzel, FAHREN_PFAD, {}, "werkbank.py fahren", OHNE_BERATER)


def spezialist_rufen(wurzel, daten):
    """werkbank.py spezialist (Welle S132, Kit-BL-801): bittet ihn, einen Spezialisten arbeiten zu lassen (daten: was,
    ordner, nr); sonst wie fahren_rufen."""
    return _bitten(wurzel, SPEZIALIST_PFAD, daten, "werkbank.py spezialist",
                   "Der Vermittler des Beraters ist nicht zu erreichen; der Mensch startet den Berater neu (Kit-BL-801).")


def _warten():
    """Wartet, bis Strg+C kommt."""
    while True:
        time.sleep(3600)


CLINE = Path.home() / ".cline" / "data" / "globalState.json"


def cline_pfad():
    """Clines Einstellungen: WERKBANK_CLINE (für die Tests), sonst CLINE."""
    return Path(os.environ.get("WERKBANK_CLINE") or CLINE)


def aus_cline(pfad):
    """Modell und Fenster aus Clines Einstellungen (OpenAI Compatible, für Act und Plan gleich) als Zuweisungen für
    einstellungen.setzen (Welle S30, werkbank.py einstellen --aus-cline, nur auf Befehl). Adresse und Schlüssel nie:
    Clines Base URL ist der Vermittler, sein Schlüssel ein Wort. Wirft einstellungen.EinstellungFalsch."""
    try:
        daten = json.loads(Path(pfad).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        daten = None
    if not isinstance(daten, dict):
        raise einstellungen.EinstellungFalsch(f"Clines Einstellungen nicht lesbar: {pfad}")
    modell = {m: daten.get(f"{m.lower()}ModeOpenAiModelId") for m in ("Act", "Plan")}
    fenster = {m: (daten.get(f"{m.lower()}ModeOpenAiModelInfo") or {}).get("contextWindow") for m in ("Act", "Plan")}
    if not modell["Act"] or modell["Act"] != modell["Plan"]:
        raise einstellungen.EinstellungFalsch(f"In Cline ist die Model ID für Act und Plan nicht dieselbe: {modell}")
    if not isinstance(fenster["Act"], int) or fenster["Act"] != fenster["Plan"]:
        raise einstellungen.EinstellungFalsch(f"In Cline ist die Context Window Size für Act und Plan nicht dieselbe "
                                              f"ganze Zahl: {fenster}")
    return [f"modell={modell['Act']}", f"fenster={fenster['Act']}"]


def cline_abweichungen(pfad, port, modell=None, fenster=None):
    """Was in Clines Einstellungen vom Vermittler abweicht (K32): pfad ist globalState.json von Cline. Richtig ist je
    Modus (Act, Plan) der Anbieter openai (OpenAI Compatible), die Model ID MODELL_GROSS und als Context Window Size
    die ganze Zahl CLINE_FENSTER, dazu die Base URL http://127.0.0.1:<port>/v1. Liefert je
    Abweichung eine Zeile Warnung: Cline <Feld>: <Wert dort als JSON>, richtig <Wert>; ist die Datei nicht lesbar oder
    kein JSON-Objekt, nur die Zeile Hinweis: Clines Einstellungen nicht lesbar: <pfad>. Wirft nicht. Mit modell und
    fenster gegen diese statt MODELL_GROSS und CLINE_FENSTER (werkbank.py einstellen, Welle S30)."""
    try:
        daten = json.loads(Path(pfad).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        daten = None
    if not isinstance(daten, dict):
        return [f"Hinweis: Clines Einstellungen nicht lesbar: {pfad}"]
    basis, fenster, modell = f"http://127.0.0.1:{port}/v1", fenster or CLINE_FENSTER, modell or MODELL_GROSS
    soll = [("API Provider (Act)", daten.get("actModeApiProvider"), "openai", "OpenAI Compatible"),
            ("API Provider (Plan)", daten.get("planModeApiProvider"), "openai", "OpenAI Compatible"),
            ("Base URL", daten.get("openAiBaseUrl"), basis, basis),
            ("Model ID (Act)", daten.get("actModeOpenAiModelId"), modell, modell),
            ("Model ID (Plan)", daten.get("planModeOpenAiModelId"), modell, modell)]
    for modus in ("Act", "Plan"):
        info = daten.get(f"{modus.lower()}ModeOpenAiModelInfo")
        wert = info.get("contextWindow") if isinstance(info, dict) else None
        soll.append((f"Context Window Size ({modus})", wert, fenster, str(fenster)))
    return [f"Warnung: Cline {feld}: {json.dumps(wert, ensure_ascii=False)}, richtig {anzeige}"
            for feld, wert, richtig, anzeige in soll if type(wert) is not type(richtig) or wert != richtig]


def cline_startet_ihn(wurzel):
    """Ob der Hook den Berater in diesem Terminal wieder starten kann: in tmux, unter Windows mit der gemerkten Shell
    (berater_terminal.merken; Welle S114)."""
    return bool(cline_hook.gemerkt(wurzel) if sys.platform == "win32" else os.environ.get("TMUX"))


def lauf(wurzel, warten=_warten):
    """Der Consultant (K30, BL-37): unter einer Sitzung mit LM Studio (sie startet den Server nur auf 127.0.0.1) das
    Modell MODELL_GROSS laden, den Vermittler auf 127.0.0.1:PORT starten, mit mitschnitt nach
    <Notizordner>/consultant/<Datum>-<Zeit>.md, die Einstellungen für Cline nennen (OpenAI Compatible, K32), je
    Abweichung in Clines Einstellungen unter CLINE eine Zeile (cline_abweichungen) und warten bis Strg+C. Danach ist
    der Vermittler weg, und die Sitzung räumt auf wie bei Strg+C (abbruch). Liefert (0, Meldung); wirft
    ConsultantFalsch, lmsteuerung.LmStudioFehler und OSError (Port belegt). Seit Welle S37 (Kit-BL-463) fährt er
    dazwischen auf Freigabe die Zeile von stand (Fahrer); ein Test, der warten gibt, wartet ohne ihn. Seit Welle S51
    (Kit-BL-514) endet er nach LEERLAUF_ENDE_S Sekunden ohne Anfrage und ohne Lauf von selbst, wie mit Strg+C, und die
    Meldung sagt es; mit einem anderen Hoster als LM Studio nicht, dort lädt die Werkbank nichts."""
    datei = _datei(wurzel)
    url = os.environ.get("WERKBANK_URL") or lmsteuerung.VORGABE_URL
    fahrer = Fahrer(wurzel)
    if lmsteuerung.HOSTER != "lmstudio":
        fahrer.leerlauf_s = None
    leerlauf = False
    with _Halter(url, MODELL_GROSS) as halter:
        # Welle S30: das Modell der Werkbank, mit einem Schlüssel des lokalen Servers auch der (nur dann als Wort,
        # damit eine ältere Attrappe von starte weiter passt)
        weiter = {"anmeldung": lmsteuerung.SCHLUESSEL} if lmsteuerung.SCHLUESSEL else {}
        server = starte(url, datei, PORT, wurzel=wurzel, modell=MODELL_GROSS, **weiter)
        pfad = None
        try:
            _ansage(server, datei)
            pfad = _fahrer_anbinden(server, fahrer, wurzel)
            klasse = getattr(server, "RequestHandlerClass", None)
            if isinstance(klasse, type) and issubclass(klasse, _Vermittler):
                klasse.halter = halter  # Welle S96 (Kit-BL-694)
            fenster, start = [], None
            if halter.anfang and halter.anfang.get("server_aus"):  # Welle S53 (Kit-BL-523): seit wann es aus war
                start = datetime.now().replace(microsecond=0)
                lmzeiten.an_merken(wurzel, start)
                fenster = lmzeiten.bis_eben(wurzel, start)
            vorher = lm_studio_vorher(halter.anfang, fenster, start)  # Welle S50 (Kit-BL-507): nach NEU_GESTARTET
            if vorher and not lmzeiten.programm_nutzt_modell(wurzel):  # Welle S61 (Kit-BL-545): sonst führt es irre
                vorher = ""
            if vorher:  # Welle S52 (Kit-BL-518): und bis zum nächsten Lauf als Erinnerung
                fahrer.vorher_merken(vorher, lm_studio_noch(halter.anfang, time.strftime("%d.%m. um %H:%M"),
                                                            fenster, start))
            if warten is _warten:
                fahrer.schleife(halter)
            else:
                warten()
            halter.abbruch()
        except Leerlauf:
            halter.abbruch()
            leerlauf = True
        except KeyboardInterrupt:
            halter.abbruch()
        finally:
            fahrer.beenden()
            _fahrer_abbauen(pfad, fahrer)
            server.shutdown()
            server.server_close()
    if halter.gestoppt:  # Welle S53 (Kit-BL-523): wann das Kit den Server gestoppt hat, und warum
        lmzeiten.aus_merken(wurzel, "leerlauf" if leerlauf else "beendet", LEERLAUF_ENDE_S // 60 if leerlauf else None)
    meldung_ende = "consultant beendet" + (f", Mitschnitt {datei}" if datei else "")
    if leerlauf:
        meldung_ende += (f"\nNach {LEERLAUF_ENDE_S // 60} Minuten ohne Anfrage hat sich der Berater selbst "
                         "beendet, wie mit Strg+C (Kit-BL-514): Die Werkbank hat sein Modell entladen und den "
                         "Server von LM Studio gestoppt, wenn sie ihn gestartet hatte. " + (
                             "Deine nächste Nachricht in Cline startet ihn wieder; hält Cline sie an, starte ihn hier "
                             "mit demselben Befehl." if cline_startet_ihn(wurzel) else
                             "Hier startet Cline ihn nicht von selbst: Starte ihn mit demselben Befehl, dann schick die "
                             "Nachricht noch einmal (Kit-BL-387)." if sys.platform == "win32" else
                             # Welle S59 (Kit-BL-540): Ohne tmux tippt der Hook nichts; das Versprechen war falsch.
                             "Ohne tmux startet Cline ihn nicht von selbst: Starte ihn hier mit demselben Befehl, dann "
                             "schick die Nachricht noch einmal (Kit-BL-540)."))
    elif halter.gestoppt:  # Welle S53 (Kit-BL-522): Im Feld wusste der Owner nicht, dass LM Studio jetzt aus war
        meldung_ende += ("\nDie Werkbank hat das Modell des Beraters entladen und den Server von LM Studio gestoppt "
                         "(Kit-BL-522): Ein Programm, das LM Studio braucht, findet jetzt keinen Server, bis der "
                         "Berater wieder läuft.")
    return 0, meldung_ende


def lauf_entfernt(wurzel, warten=_warten):
    """Der Consultant über OpenRouter (Owner 2026-11-20: Zusatz zu lauf, nicht Ersatz, für eine Maschine ohne GPU):
    ohne LM Studio, ohne lokales Modell. Die Sitzung von openrouter prüft Modell (werkbank.toml [openrouter]),
    Schlüssel (OPENROUTER_API_KEY) und Rest; der Vermittler auf 127.0.0.1:PORT reicht an OpenRouter weiter, mit dem
    Schlüssel, dem Modell und nur Anbietern ohne Speichern und Training. Clines Einstellungen und der Mitschnitt
    bleiben wie bei lauf. Nach Strg+C nennt die Meldung den Verbrauch laut Konto (Rest vorher minus nachher; er kann
    nachlaufen). Liefert (0, Meldung); wirft ConsultantFalsch, openrouter.OpenRouterFalsch,
    openrouter.OpenRouterWeg und OSError (Port belegt)."""
    datei = _datei(wurzel)
    fahrer = Fahrer(wurzel)  # Kit-BL-463: auch hier auf Freigabe; ohne Sperre gibt es nichts abzugeben
    fahrer.leerlauf_s = None  # Welle S51 (Kit-BL-514): ohne lokales Modell gibt es im Leerlauf nichts zu entladen
    with openrouter.Sitzung(wurzel) as sitzung:
        server = starte(openrouter.URL, datei, PORT, schluessel=sitzung.schluessel, modell=sitzung.modell_id,
                        wurzel=wurzel)
        pfad = None
        try:
            print(f"Weiter zu OpenRouter, Modell {sitzung.modell_id}; kein lokales Modell geladen", flush=True)
            _ansage(server, datei)
            pfad = _fahrer_anbinden(server, fahrer, wurzel)
            if warten is _warten:
                fahrer.schleife(_OhneSitzung())
            else:
                warten()
        except KeyboardInterrupt:
            pass
        finally:
            fahrer.beenden()
            _fahrer_abbauen(pfad, fahrer)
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
    for zeile in cline_abweichungen(cline_pfad(), port):
        print(zeile, flush=True)
    print(f"Mitschnitt: {datei}" if datei else "ohne Mitschnitt", flush=True)
    print("Ende mit Strg+C", flush=True)
