"""nachzug.py — Nach jeder Stufe lässt sich die App übersetzen, auch wenn ein Rückruf mehr mitgibt als bisher.

Welle S92a (Kit-BL-654). Eine Stufe ändert eine Datei. Gibt ein Widget über einen Rückruf mehr mit als bisher, etwa
onEintreten(text, datum) statt onEintreten(text), passt die Funktion nicht mehr, die eine andere Datei ihm übergibt.
Dart kennt die Typen und übersetzt dann nichts mehr, was diese Datei braucht, bis deren eigene Stufe kommt: Alle alten
Tests der Seite sind rot, und kein Test kann etwas dafür. In der Generalprobe machte das Modell daraufhin neun alte
Prüfungen stumm (try … except RuntimeError: pass), und plan hielt nach 34 Minuten.

Das Kit zieht die eine Stelle deshalb selbst nach, wie ein Mensch, der die Seite erst als Nächstes anpasst:

    EingabeWidget(onEintreten: _eintragen)
    EingabeWidget(onEintreten: (wert, _ /* neuer Wert, noch ungenutzt */) => _eintragen(wert))

Der neue Wert kommt an und bleibt liegen, alles Bisherige läuft weiter. Die Stufe, die diese Datei ändert, übergibt
wieder ihre eigene Funktion, und die nimmt den Wert an; steht MARKE danach noch da, lehnt bau den Versuch ab. plan und
bau rufen dieselbe Funktion: plan in seiner Kopie, bau nach der Antwort des Modells im Projekt. Ob es passt,
entscheidet jedes Mal der Prüfer von Dart (dartguete.fehler, rund eine Sekunde): Was sich auch so nicht übersetzen
lässt, bleibt, wie es war, und plan legt es dem Modell vor.
"""
import re
from pathlib import Path

import dartguete

MARKE = "/* neuer Wert, noch ungenutzt */"
_TYPEN = re.compile(r"The argument type '([^']+)' can't be assigned to the parameter type '([^']+)'")
_KURZ = ((re.compile(r"(?:ValueChanged|ValueSetter)<(.*)>"), r"void Function(\1)"),
         (re.compile(r"VoidCallback|GestureTapCallback"), "void Function()"))
_AUF, _ZU = "<([{", ">)]}"


def _liste(text):
    """Der Text an den Kommas zerlegt, die in keiner Klammer stehen."""
    teile, tiefe, stueck = [], 0, ""
    for z in text:
        tiefe += (z in _AUF) - (z in _ZU)
        if z == "," and tiefe == 0:
            teile.append(stueck.strip())
            stueck = ""
        else:
            stueck += z
    return [t for t in [*teile, stueck.strip()] if t]


def angaben(typ):
    """Was ein Rückruf mitgibt, aus seinem Typ, wie Dart ihn meldet: (wie viele Werte ohne Namen, wie viele der letzten
    davon in eckigen Klammern stehen, {Name: ob er sein muss}). None, wenn darin keine Funktion steht, etwa bei einem
    eigenen Namen für den Typ (typedef)."""
    typ = typ.removesuffix("?")
    for muster, lang in _KURZ:
        if muster.fullmatch(typ):
            typ = muster.sub(lang, typ)
    m = re.search(r"\bFunction\((.*)\)$", typ)
    if not m:
        return None
    ohne, frei, namen = 0, 0, {}
    for teil in _liste(m.group(1)):
        if teil[0] == "{":
            namen.update({x.split()[-1]: x.startswith("required ") for x in _liste(teil[1:-1])})
        elif teil[0] == "[":
            frei = len(_liste(teil[1:-1]))
        else:
            ohne += 1
    return ohne + frei, frei, namen


def _ende_der_klammer(text):
    """Die Stelle hinter der Klammer, mit der text beginnt; 0, wenn sie nicht zugeht."""
    tiefe = 0
    for i, z in enumerate(text):
        tiefe += (z in "([{") - (z in ")]}")
        if tiefe == 0:
            return i + 1
    return 0


def umschlag(ausdruck, alt, neu):
    """Der Ausdruck, der als Rückruf übergeben wird (Typ alt), so, dass er den Typ neu hat: Was neu dazukommt, nimmt er
    entgegen und lässt es liegen. None, wenn neu nicht mehr mitgibt als alt. Kennt angaben den alten Typ nicht, gilt:
    Ein Wert kam dazu."""
    danach = angaben(neu)
    if danach is None:
        return None
    ohne, frei, namen = danach
    schon, _, namen_alt = angaben(alt) or (ohne if namen else ohne - 1, 0, {})
    if namen_alt or schon < 0 or schon > ohne or schon == ohne and not namen:
        return None
    dazu = ["_"] * (ohne - schon)
    if namen:
        dazu.append("{" + ", ".join(f"required {n}" if muss else n for n, muss in namen.items()) + f" {MARKE}" + "}")
    elif frei and dazu:
        muss = max(0, len(dazu) - frei)
        dazu[muss:] = [f"[{', '.join(['Object? _'] * (len(dazu) - muss))} {MARKE}]"]
    else:
        dazu[-1] += f" {MARKE}"
    ende = _ende_der_klammer(ausdruck) if ausdruck.startswith("(") else 0
    if ende and re.match(r"\s*(?:async\b|=>|\{)", ausdruck[ende:]):  # (text) => … oder (text) { … }
        innen = ausdruck[1:ende - 1].strip().rstrip(",").strip()
        if any(t[0] in "[{" for t in _liste(innen)):
            return None
        return f"({', '.join([innen] * bool(innen) + dazu)}){ausdruck[ende:]}"
    werte = ["wert"] if schon == 1 else [f"wert{n}" for n in range(1, schon + 1)]
    ruf = ausdruck if re.fullmatch(r"[\w$.!]+", ausdruck) else f"({ausdruck})"
    return f"({', '.join(werte + dazu)}) => {ruf}{'?.call' if alt.endswith('?') else ''}({', '.join(werte)})"


def _stelle(text, ort):
    """Die Stelle (Zeile, Spalte) aus dem Prüfer im Text; er zählt ein 🙂 als zwei Zeichen."""
    zeilen = text.split("\n")
    davor = zeilen[ort[0] - 1].encode("utf-16-le")[:2 * (ort[1] - 1)].decode("utf-16-le", "ignore")
    return sum(len(z) + 1 for z in zeilen[:ort[0] - 1]) + len(davor)


def _paare(text, funde):
    """Was in text nachzuziehen ist, damit keiner der Funde (dartguete.fehler) bleibt: (der neue Text, [(alte Zeilen,
    neue Zeilen)]), von hinten nach vorn. None, wenn einer davon kein Rückruf ist, der mehr mitgibt."""
    paare = []
    for _, regel, meldung, von, bis in sorted(funde, key=lambda f: f[3], reverse=True):
        m = _TYPEN.search(meldung) if regel == "argument_type_not_assignable" else None
        a, b = _stelle(text, von), _stelle(text, bis)
        neu = umschlag(text[a:b], *m.groups()) if m else None
        if neu is None:
            return None
        anfang, ende = text.rfind("\n", 0, a) + 1, text.find("\n", b)
        ende = len(text) if ende < 0 else ende
        paare.append((text[anfang:ende], text[anfang:a] + neu + text[b:ende]))
        text = text[:a] + neu + text[b:]
    return text, paare


def nachziehen(wurzel, datei, erlaubt=None):
    """Zieht in den anderen Dateien der App nach, was die neue Fassung von datei an ihnen bricht, soweit es ein Rückruf
    ist, der mehr mitgibt als bisher; erlaubt: nur in diesen Dateien, None heißt in jeder. Schreibt sie unter wurzel.
    Liefert ({Datei: [(alte Zeilen, neue Zeilen)]}, die Fehler in anderen Dateien, die bleiben). Eine Datei, die sich
    auch danach nicht übersetzen lässt, bleibt, wie sie war. dartguete.OhneDart, wenn dart nicht gelaufen ist."""
    wurzel = Path(wurzel)

    def offen():
        return [f for f in dartguete.fehler(wurzel) if f[0] != datei]
    funde, getan, vorher = offen(), {}, {}
    for name in dict.fromkeys(f[0] for f in funde):
        if erlaubt is not None and name not in erlaubt:
            continue
        alt = (wurzel / name).read_bytes()
        neu = _paare(alt.decode("utf-8", "replace"), [f for f in funde if f[0] == name])
        if neu:
            vorher[name], getan[name] = alt, neu[1]
            (wurzel / name).write_bytes(neu[0].encode("utf-8"))
    if not getan:
        return {}, funde
    rest = offen()
    for name in {f[0] for f in rest} & set(getan):
        (wurzel / name).write_bytes(vorher[name])
        del getan[name]
        rest = [f for f in rest if f[0] != name] + [f for f in funde if f[0] == name]
    return getan, rest


def anwenden(text, paare):
    """Der Text mit den Zeilen, die nachziehen lieferte."""
    for alt, neu in paare:
        text = text.replace(alt, neu, 1)
    return text


def zuruecknehmen(text, paare):
    """Der Text ohne sie: So sieht ihn die Stufe, die diese Datei selbst ändert."""
    for alt, neu in reversed(paare):
        text = text.replace(neu, alt, 1)
    return text


def noch_da(text):
    """Die erste Zeile, in der das Kit etwas nachzog und die noch so dasteht; leer ohne."""
    return next((z.strip() for z in text.split("\n") if MARKE in z), "")
