"""Welle S131 (Kit-BL-804): die kurze Fassung zu einer langen Nachricht des Beraters, wenn er sie vergisst.

An zwei Tagen schrieb der Owner viermal nur „TL;DR“, jedes Mal nach einer Nachricht mit 160 bis 365 Wörtern. Das
Briefing verlangt die kurze Fassung, aber darauf allein ist kein Verlass: An fünf Stellen aus echten Gesprächen noch
einmal gefragt, hatten sie mit der Regel von damals 2 von 5 langen Nachrichten, mit „ab 120 Wörtern“ 4 von 11, mit der
von heute, „jede Nachricht beginnt mit TL;DR“, 8 von 11. Fehlt sie, fragt der Vermittler (consultant.py) dasselbe Modell
gleich noch einmal, nur danach, und hängt sie an dieselbe Nachricht, bevor er Cline deren Ende meldet. In Cline steht sie
dann unten, direkt über dem Feld, in das der Mensch schreibt. Im Verlauf, den das Modell mit der nächsten Anfrage sieht,
steht sie oben, wo sie hingehört (oben): Sonst schaute es sich ab, sie ans Ende zu setzen. Misslingt das Nachreichen,
bleibt die Nachricht, wie sie ist, und der nächsten Anfrage hängt der Vermittler einen Hinweis an (OHNE_TLDR); mit ihm
waren es 11 von 11."""
import json
import re

ZEIT_S = 60
MAX_TOKEN = 2000
ZEILEN, ANTEIL = 8, 0.6  # höchstens so viele Zeilen und dieser Teil der Wörter: Was länger ist, hilft nicht
KOPF = "**TL;DR** (vom Kit nachgereicht)"  # so schreibt ihn nur das Kit; daran erkennt es, was es selbst anhängte
BITTE = ("[Kit] Schreib jetzt die kurze Fassung deiner letzten Nachricht, für einen Menschen, der nur sie liest: auf "
         "Deutsch, höchstens fünf kurze Zeilen als Liste, das Wichtigste zuerst, nichts Neues. Hast du ihn etwas "
         "gefragt, steht die Frage in der letzten Zeile, mit allen Antworten zur Wahl. Gib nur diese Zeilen aus: keine "
         "Überschrift, keine Entschuldigung, kein Werkzeug.")
_STOP = re.compile(rb'"finish_reason"\s*:\s*"stop"')
_ANGEHAENGT = re.compile(r"\s*\n-{3,}\s*" + re.escape(KOPF) + r"\s*")
_UEBERSCHRIFT = re.compile(r"\A[\s#*_]*(?:TL;? ?DR|Kurzfassung|Kurze Fassung)[\s*_:]*(?:\n|(?<=[:*])\s*)", re.I)


def _daten(ereignis):
    """Das JSON eines SSE-Ereignisses (Bytes, mit data: davor), oder None."""
    try:
        daten = json.loads(ereignis.split(b"data:", 1)[1])
        return daten if isinstance(daten["choices"][0], dict) else None
    except (ValueError, LookupError, TypeError):
        return None


def _ereignis(daten, delta, grund):
    wahl = {"index": 0, "delta": delta, "finish_reason": grund}
    return b"data: " + json.dumps(dict(daten, choices=[wahl]), ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def ende(ereignis):
    """Ist ereignis das, mit dem eine Nachricht von selbst endet (finish_reason stop), liefert ende den Text darin als
    eigenes Ereignis (oder None) und das Ende ohne ihn; sonst None. LM Studio schickt das Ende allein, vLLM gern mit dem
    letzten Stück Text."""
    daten = _daten(ereignis) if _STOP.search(ereignis) else None
    if daten is None or daten["choices"][0].get("finish_reason") != "stop":
        return None
    delta = daten["choices"][0].get("delta")
    if not isinstance(delta, dict) or not delta.get("content"):
        return None, ereignis
    return _ereignis(daten, delta, None), _ereignis(daten, {}, "stop")


def anfrage(daten, text):
    """Die Anfrage nach der kurzen Fassung: dasselbe Gespräch samt text, der Nachricht, die es gerade wurde, und der
    Bitte. Modell, Werkzeuge und Denkstufe bleiben: Sie stehen am Anfang des Prompts, und ändert sich dort etwas, liest
    das Modell alles noch einmal, bei einem langen Gespräch 20 Sekunden."""
    neu = {k: v for k, v in daten.items() if k not in ("stream", "stream_options", "max_completion_tokens", "stop")}
    neu["messages"] = [*daten["messages"], {"role": "assistant", "content": text}, {"role": "user", "content": BITTE}]
    neu["max_tokens"] = MAX_TOKEN
    return neu


def fassung(antwort, nachricht):
    """Die kurze Fassung von nachricht aus der Antwort (JSON als Bytes), ohne eigene Überschrift; "" ohne Text, mit
    einem Werkzeugaufruf oder wenn sie zu lang ist (ZEILEN, ANTEIL)."""
    try:
        teil = json.loads(antwort)["choices"][0]["message"]
        text = "" if teil.get("tool_calls") else teil.get("content") or ""
        text = _UEBERSCHRIFT.sub("", text.strip()).strip()
    except (ValueError, LookupError, TypeError, AttributeError):
        return ""
    zeilen = [z for z in text.splitlines() if z.strip()]
    return text if len(zeilen) <= ZEILEN and len(text.split()) <= ANTEIL * len(nachricht.split()) else ""


def angehaengt(schluss, text):
    """Das Ereignis, das text als kurze Fassung an die Nachricht hängt; schluss ist ihr Ende, von dort kommen id und
    Modell."""
    return _ereignis(_daten(schluss) or {}, {"content": f"\n\n---\n\n{KOPF}\n\n{text}"}, None)


def geteilt(text):
    """(die Nachricht, wie der Berater sie schrieb, die kurze Fassung), wenn das Kit eine anhängte, sonst (text, None)."""
    teile = _ANGEHAENGT.split(text, maxsplit=1)
    return (teile[0], teile[1]) if len(teile) == 2 else (text, None)


def oben(text):
    """text, wie das Modell ihn im Verlauf sieht: eine angehängte kurze Fassung oben, wie das Briefing sie verlangt."""
    nachricht, kurz = geteilt(text)
    return text if kurz is None else f"**TL;DR**\n\n{kurz}\n\n**Ausführlich**\n\n{nachricht}"
