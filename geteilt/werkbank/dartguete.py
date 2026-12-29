"""Die Mindestqualität für Dart (Skizze H, Welle S92, Kit-BL-396): feste Regeln der Werkbank und der Prüfer von Dart.

Für Bash prüft der Bau mit shellcheck, für Python mit ruff (guete.py), für JavaScript und PHP mit eigenen Regeln
(jsguete.py, phpguete.py). In Flutter liegt ein Prüfer auf der Maschine: dart analyze kennt die Typen und findet in
einer halben Sekunde, was sonst erst beim Übersetzen oder auf dem Handy auffällt. Darum zwei Teile:

1. Eigene Regeln (befunde, DART01 bis DART10) auf der Maske von dartteile, in der Zeichenketten und Kommentare nicht
   zählen: was die Vorgabe des Planers nennt und dart analyze nicht oder nicht sicher sieht, etwa ein catch, das einen
   Fehler verschluckt, oder ein setState nach einem await.
2. dart analyze (von_dart) in der Werkstatt der Brücke (tests/flutterbruecke.py), denn eine Datei in Dart versteht man
   nur mit ihren Nachbarn und den Paketen. Gemeldet wird jeder Fehler, dazu eine feste Liste von Warnungen und
   Hinweisen (MELDEN), die sagen, dass der Code nicht tut, was dasteht. Reine Stilfragen fehlen, ebenso Vorsicht, die
   nie gebraucht wird (_vorsicht), und unused_element und unused_field: Eine Stufe legt oft an, was erst die nächste
   benutzt. Die Einstellungen des Projekts zählen nicht.

Aufruf wie ein Werkzeug, im Ordner des Projekts: python3 dartguete.py <datei.dart> …; je Befund eine Zeile
<datei>:<zeile>:<spalte>: <Regel> <Meldung>, die Fehler von Dart zuerst. Exit 1 mit Befund, sonst 0, 2 ohne Datei.
Liegt die Datei nicht im Projekt (guete.neue prüft so ihren Stand von vorher), nennt DARTGUETE_WURZEL den Ordner des
Projekts: Dann steht sie für die Prüfung in der Werkstatt an ihrem Platz, danach wieder die des Projekts. Fehlen die
Brücke, pubspec.yaml oder Flutter, gelten die eigenen Regeln allein, und stderr nennt den Grund. Eine Datei, die sich
nicht zerlegen lässt, hat keinen eigenen Befund: Den Syntaxfehler meldet dart format vorher.
"""
import importlib.util
import json
import os
import posixpath
import re
import subprocess
import sys
from pathlib import Path

import dartteile
import kitpfade

FRIST_S = 100  # unter der von guete.py, damit die eigenen Regeln auch dann gelten, wenn dart hängt
_N = dartteile._N
_G = r"(?:\s*<[^;=()]*>)?"  # die Typen hinter einem Namen: <int>


# --- Hilfen auf der Maske ---------------------------------------------------------------------------------------------

def _stelle(text, i):
    """(Zeile, Spalte) ab 1 zur Stelle i."""
    return text.count("\n", 0, i) + 1, i - (text.rfind("\n", 0, i) + 1) + 1


def _auf(maske, i):
    """Die Stelle der innersten Klammer, die vor i aufgeht und dort noch offen ist; -1 auf oberster Ebene."""
    tief = 0
    for k in range(i - 1, -1, -1):
        if maske[k] in ")]}":
            tief += 1
        elif maske[k] in "([{":
            if not tief:
                return k
            tief -= 1
    return -1


def _davor(maske, i, muster):
    """Der Treffer von muster direkt vor der Stelle i (muster endet mit $), sonst None."""
    return re.search(muster, maske[max(0, i - 300):i])


def _ende(maske, i, bis, zeichen):
    """Die Stelle des ersten der zeichen ab i außerhalb von Klammern, höchstens bis."""
    while i < bis and maske[i] not in zeichen:
        i = dartteile._zu(maske, i) + 1 if maske[i] in "([{" else i + 1
    return min(i, bis)


def _flach(maske, von, bis):
    """Der Code von bis bis mit Leerzeichen statt allem, was darin in Klammern steht; gleich lang."""
    raus, i = [], von
    while i < bis:
        zu = dartteile._zu(maske, i) if maske[i] in "([{" else i
        raus.append(maske[i] if zu == i else maske[i] + " " * (zu - i - 1) + maske[zu])
        i = zu + 1
    return "".join(raus)


def _argumente(maske, auf):
    """Die benannten Argumente eines Aufrufs mit der Klammer an auf: {Name: sein Wert in der Maske}."""
    zu, raus, von = dartteile._zu(maske, auf), {}, auf + 1
    flach = _flach(maske, von, zu)
    for stueck in flach.split(","):
        m = re.match(rf"\s*({_N})\s*:", stueck)
        if m:
            raus[m.group(1)] = maske[von + m.end():von + len(stueck)]
        von += len(stueck) + 1
    return raus


def _klassen(maske, text):
    """Je Klasse oberster Ebene ihr Kopf und die Grenzen ihres Rumpfs: (Kopf, von, bis)."""
    for anfang, ende in dartteile._anweisungen(maske):
        if dartteile._art(maske, text, anfang, ende)[0] == "klasse" and maske[ende - 1] == "}":
            auf = anfang + _flach(maske, anfang, ende).rindex("{")
            yield maske[anfang:auf], auf + 1, ende - 1


def _funktion(maske, auf):
    """Ob die { an auf der Rumpf einer Funktion ist: async, sync* oder ein leerer Text; None bei einem Block von if,
    for, try … und bei einer Map."""
    m = _davor(maske, auf, r"(?P<zu>\))\s*(?P<art>async\s*\*?|sync\s*\*)?\s*$")
    if m:
        klammer = _auf(maske, max(0, auf - 300) + m.start("zu"))
        return None if _davor(maske, klammer, r"(?<![\w$])(?:if|for|while|switch|catch)\s*$") else m["art"] or ""
    m = _davor(maske, auf, rf"\bget\s+{_N}\s*(?P<art>async\s*\*?|sync\s*\*)?\s*$")
    return m and (m["art"] or "")


# --- Eigene Regeln ----------------------------------------------------------------------------------------------------

_DRUCK = re.compile(r"(?<![\w$.])(?:print|debugPrint|debugPrintStack)\s*\(")
_IGNORE = re.compile(r"\.\s*ignore\s*\(\s*\)")
_KNOPF = re.compile(r"(?<![\w$.])(?P<art>IconButton|FloatingActionButton)(?:\s*\.\s*(?P<form>\w+))?\s*(?=\()")
_FREMDE_ZEICHEN = re.compile(r"[\w$]*[^\W\d_a-zA-Z][\w$]*")
_UMLAUT = {"ä": "ae", "ö": "oe", "ü": "ue", "Ä": "Ae", "Ö": "Oe", "Ü": "Ue", "ß": "ss"}
_AENDERT = (r"\s*(?:\.{1,2}\s*(?:add|addAll|addEntries|insert|insertAll|remove|removeAt|removeLast|removeWhere"
            r"|removeRange|retainWhere|clear|sort|shuffle|putIfAbsent|update|updateAll|setAll|fillRange)\s*\("
            r"|\[[^\]]*\]\s*(?:=(?!=)|\+=|-=|\?\?=|\+\+|--))")
_SAMMLUNG = re.compile(rf"{_G}\s*[\[{{]|\s*(?:List|Map|Set|Queue)\b")
# Was eine Klasse selbst anlegt und wieder freigeben muss, und womit
_FREIGABE = {"Timer": "cancel", "StreamSubscription": "cancel", "TextEditingController": "dispose",
             "ScrollController": "dispose", "PageController": "dispose", "TabController": "dispose",
             "AnimationController": "dispose", "SearchController": "dispose", "TransformationController": "dispose",
             "FocusNode": "dispose", "FocusScopeNode": "dispose"}
_T = "|".join(_FREIGABE)
_FELD = re.compile(rf"(?:^|(?<=[;}}]))\s*(?:@[\w$.]+(?:\(\s*\))?\s*)*(?P<davor>(?:(?:late|final|covariant|static)\s+)*)"
                   rf"(?:(?P<typ>{_T}){_G}\s*\??\s+(?P<name>{_N})\s*(?=[=;])"
                   rf"|(?:var\s+)?(?P<name2>{_N})\s*=\s*(?P<typ2>{_T})\b{_G}\s*(?:\.\s*\w+\s*)?(?=\())")
_PERIODISCH = re.compile(r"(?<=[;{}])\s*(?P<stelle>Timer)\s*\.\s*periodic\s*(?=\()")
# Solange ein Dialog oder eine neue Seite darüber liegt, bleibt die Seite darunter da: await showDialog(…)
_DARUEBER = re.compile(r"\s*(?:show[A-Z]\w*|Navigator\b[^;{}]*?\.\s*push\w*)" + _G + r"\s*\(")
_SPAETER = rf"(?:\.\s*(?:then|whenComplete)|\bFuture{_G}\s*\.\s*delayed){_G}\s*$"


def _knoepfe(maske, _):
    """Ein Knopf, der nur ein Bild zeigt und keinen Namen hat."""
    for m in _KNOPF.finditer(maske):
        werte = _argumente(maske, m.end())
        bild = werte.get("icon", "") + werte.get("child", "")
        if m["form"] in ("extended", "styleFrom") or "tooltip" in werte \
                or re.search(r"\bsemanticLabel\s*:|\bText\s*\(", bild):
            continue
        auf = m.start()
        while (auf := _auf(maske, auf)) >= 0 and maske[auf] != "{":
            if _davor(maske, auf, r"(?<![\w$])(?:Tooltip|Semantics)\s*$"):
                break
        else:
            yield m.start(), "DART04", (f"{m['art']} ohne tooltip: Der Knopf zeigt nur ein Bild; tooltip: '…' sagt dem "
                                        "Vorleser und dem Test, was er tut")


def _zustand(maske, text):
    """Was außerhalb eines Objekts veränderlich ist: eine Variable oberster Ebene oder static ohne final und const, auch
    eine Liste mit final, die der Code ändert, und ein ValueNotifier."""
    orte = [(dartteile._hinter_annotationen(maske, a), "") for a, e in dartteile._anweisungen(maske)
            if dartteile._art(maske, text, a, e)[0] in ("konstante", "anweisung")]
    for _, von, bis in _klassen(maske, text):
        orte += [(von + m.end(), "static ") for m in re.finditer(r"(?<![\w$])static\s+", _flach(maske, von, bis))]
    for i, davor in orte:
        fest = re.compile(r"(?:(?:late|external|abstract)\s+)*(final|const)\b").match(maske, i)
        art, name = dartteile._kopf(maske, i, _ende(maske, i, len(maske), ";") + 1)
        if art == "funktion" or fest and fest.group(1) == "const":
            continue
        wert = re.compile(r"[^=;]*=(?!=)").match(maske, i)
        if fest and not (wert and re.compile(r"\s*ValueNotifier\b").match(maske, wert.end())):
            if not (name and wert and _SAMMLUNG.match(maske, wert.end())
                    and re.search(rf"(?<![\w$]){re.escape(name)}{_AENDERT}", maske)):
                continue
        yield i, "DART05", (f"{davor}{name or 'die Variable'} ist außerhalb des State veränderlich, gilt für die ganze "
                            "App und überlebt im Test auch den Neustart: const, wenn der Wert fest ist, sonst in den "
                            "State oder als Parameter")


def _halter(maske, text):
    """Ein Timer, ein Controller oder ein FocusNode, den eine Klasse als Feld anlegt und nie freigibt; dazu ein
    Timer.periodic in einem State, den niemand mehr anhalten kann."""
    for kopf, von, bis in _klassen(maske, text):
        rumpf, schluss = maske[von:bis], ""
        m = re.search(r"\bvoid\s+dispose\s*\(\s*\)\s*(?P<art>\{|=>)", rumpf)
        if m:
            schluss = (rumpf[m.end():dartteile._zu(rumpf, m.end() - 1)] if m["art"] == "{"
                       else rumpf[m.end():].split(";", 1)[0])
        for f in _FELD.finditer(_flach(maske, von, bis)):
            typ, name = f["typ"] or f["typ2"], f["name"] or f["name2"]
            n, frei = rf"(?<![\w$]){re.escape(name)}(?![\w$])", _FREIGABE[typ]
            angelegt = re.search(rf"{n}\s*(?:\?\?)?=(?!=)[^;]*?(?:\b{typ}\b{_G}\s*(?:\.\s*\w+\s*)?|\.\s*listen{_G}\s*)"
                                 r"\(", rumpf)
            if "static" in f["davor"] or not angelegt or re.search(n, schluss) \
                    or re.search(rf"{n}[^;]*?\.\s*{frei}\s*\(", rumpf):
                continue
            wo = ("; ein Widget hat kein dispose(), das Feld gehört in seinen State"
                  if re.search(r"\bextends\s+State(?:less|ful)Widget\b", kopf) else "")
            yield von + f.start("name" if f["name"] else "name2"), "DART08", (
                f"{name} ({typ}) wird nie freigegeben, auch wenn die Seite weg ist: in dispose() "
                f"{name}{'?' if frei == 'cancel' else ''}.{frei}();{wo}")
        for m in _PERIODISCH.finditer(rumpf) if re.search(r"\bextends\s+State\s*<", kopf) else ():
            if not re.search(r"\.\s*cancel\s*\(", rumpf[m.end():dartteile._zu(rumpf, m.end())]):
                yield von + m.start("stelle"), "DART08", (
                    "Timer.periodic ohne Feld läuft weiter, wenn die Seite weg ist: ein Feld Timer? _uhr;, dann _uhr = "
                    "Timer.periodic(…); und in dispose() _uhr?.cancel();")


class _Ablauf:
    """Geht jede Funktion einer Datei in der Folge durch, in der sie läuft, und findet jedes setState, vor dem sie
    gewartet hat, ohne danach nach mounted zu fragen. Der Zustand eines Wegs ist True, wenn er seit der letzten Frage
    gewartet hat, sonst False; None, wenn er mit return oder throw endet."""

    def __init__(self, maske):
        self.maske, self.funde, self.awaits = maske, set(), 0
        i = 0
        while (m := re.compile(r"\{|=>").search(maske, i)):
            i = m.end()
            if m.group() == "=>":
                i = self.pfeil(i, len(maske), False)
            elif _funktion(maske, m.start()) is not None:
                i = dartteile._zu(maske, m.start()) + 1
                self.block(m.end(), i - 1, False)

    @staticmethod
    def oder(*wege):
        offen = [w for w in wege if w is not None]
        return any(offen) if offen else None

    def weiter(self, i, bis):
        while i < bis and self.maske[i].isspace():
            i += 1
        return i

    def pfeil(self, i, bis, wartet):
        """Eine Funktion mit =>: ihr Ausdruck ab i; liefert die Stelle dahinter."""
        ende = _ende(self.maske, i, bis, ",;)]}")
        self.ausdruck(i, ende, wartet)
        return ende

    def ausdruck(self, i, bis, wartet):
        """Der Zustand nach dem Ausdruck von i bis bis. Eine Funktion darin läuft für sich und später: hinter .then und
        Future.delayed, nachdem gewartet wurde."""
        while (m := re.compile(r"(?<![\w$])(?:await|mounted|setState)(?![\w$])|\(").search(self.maske, i, bis)):
            i, wort = m.end(), m.group()
            if wort == "await" and not _DARUEBER.match(self.maske, i):
                wartet, self.awaits = True, self.awaits + 1
            elif wort == "mounted":
                wartet = False
            elif wort == "setState":
                if wartet and self.maske[self.weiter(i, bis):][:1] == "(" and self.maske[m.start() - 1] != ".":
                    self.funde.add(m.start())
            else:
                zu = dartteile._zu(self.maske, m.start())
                f = re.compile(r"\s*(?:async\s*\*?|sync\s*\*)?\s*(\{|=>)").match(self.maske, zu + 1, bis)
                if not f or _davor(self.maske, m.start(), r"(?<![\w$])(?:if|for|switch)\s*$"):
                    continue
                spaeter = bool(_davor(self.maske, _auf(self.maske, m.start()), _SPAETER))
                awaits = self.awaits
                if f.group(1) == "{":
                    i = dartteile._zu(self.maske, f.end() - 1) + 1
                    self.block(f.end(), i - 1, spaeter)
                else:
                    i = self.pfeil(f.end(), bis, spaeter)
                self.awaits = awaits
        return wartet

    def block(self, i, bis, wartet):
        """Der Zustand nach den Anweisungen von i bis bis."""
        while wartet is not None and (i := self.weiter(i, bis)) < bis:
            i, wartet = self.satz(i, bis, wartet)
        return wartet

    def satz(self, i, bis, wartet):
        """Eine Anweisung ab i; liefert die Stelle dahinter und den Zustand."""
        maske = self.maske
        if i >= bis:
            return bis, wartet
        if maske[i] == "{":
            zu = dartteile._zu(maske, i)
            return zu + 1, self.block(i + 1, zu, wartet)
        m = re.compile(r"(?P<wort>await\s+for|if|for|while|switch)\s*(?=\()|(?P<rest>try|do)\s*(?=\{)").match(maske, i)
        if m and m["wort"]:
            zu = dartteile._zu(maske, m.end())
            wartet = self.ausdruck(m.end() + 1, zu, wartet) or m["wort"].startswith("await")
            k = self.weiter(zu + 1, bis)
            if m["wort"] == "switch":
                zu = dartteile._zu(maske, k)
                return zu + 1, self.faelle(k + 1, zu, wartet)
            k, weg = self.satz(k, bis, wartet)
            if m["wort"] == "if":
                sonst = re.compile(r"\s*else\b\s*").match(maske, k, bis)
                k, anders = self.satz(sonst.end(), bis, wartet) if sonst else (k, wartet)
                return k, self.oder(weg, anders)
            if weg:  # die zweite Runde beginnt, wie die erste endet, wieder mit dem Kopf: while (mounted)
                self.satz(self.weiter(zu + 1, bis), bis, self.ausdruck(m.end() + 1, zu, weg))
            return k, self.oder(weg, wartet)
        if m:
            zu, awaits = dartteile._zu(maske, m.end()), self.awaits
            wege = [self.block(m.end() + 1, zu, wartet)]
            if m["rest"] == "do":
                ende = _ende(maske, zu + 1, bis, ";")
                return ende + 1, None if wege[0] is None else self.ausdruck(zu + 1, ende, wege[0])
            geworfen = wartet or self.awaits > awaits  # ein Fehler kommt mitten aus dem await
            while (f := dartteile._FANG.match(maske, zu + 1)) and (f["on"] or f["catch"]):
                zu = dartteile._zu(maske, f.end())
                wege.append(self.block(f.end() + 1, zu, geworfen))
            schluss = re.compile(r"\s*finally\s*(?=\{)").match(maske, zu + 1)
            if schluss:
                zu = dartteile._zu(maske, schluss.end())
                self.block(schluss.end() + 1, zu, geworfen)
            return zu + 1, self.oder(*wege)
        ende, wort = _ende(maske, i, bis, ";"), re.compile(r"\w*").match(maske, i).group()
        k = _ende(maske, i, ende, "{=")
        if k < ende and maske[k] == "{" and wort not in ("return", "throw", "yield", "await"):
            ende = dartteile._zu(maske, k)  # eine Funktion in der Funktion endet mit ihrer Klammer
        wartet = self.ausdruck(i, min(ende + 1, bis), wartet)
        return ende + 1, None if wort in ("return", "throw", "rethrow", "continue", "break") else wartet

    def faelle(self, i, bis, wartet):
        """Die Fälle eines switch: Jeder beginnt mit dem Zustand davor."""
        wege, jetzt = [wartet], None
        while (i := self.weiter(i, bis)) < bis:
            if re.compile(r"(?:case|default)\b").match(self.maske, i):
                wege.append(jetzt)
                i, jetzt = _ende(self.maske, i, bis, ":") + 1, wartet
            elif jetzt is None:
                i = _ende(self.maske, i, bis, ";") + 1
            else:
                i, jetzt = self.satz(i, bis, jetzt)
        return self.oder(*wege, jetzt)


def _nach_await(maske, _):
    for i in _Ablauf(maske).funde:
        yield i, "DART10", ("setState nach einem await: Ist die Seite inzwischen weg, bricht die App ab; davor steht "
                            "if (!mounted) return;")


def _importe(text, paket, datei):
    """Ein import, der woanders hingehört: das alte Material, Cupertino und das eigene Paket."""
    for m in dartteile._adressen(text):
        uri = m["uri"]
        if m["art"] == "part":
            continue
        if uri == dartteile.MATERIAL_ALT:
            yield m.start(), "DART01", (f"Material kommt aus {dartteile.MATERIAL}: Der alte import bringt dieselben "
                                        "Namen noch einmal, und beide passen nicht zusammen")
        elif re.match(r"package:(?:flutter/cupertino\.dart$|cupertino_ui/)", uri):
            yield m.start(), "DART09", (f"Cupertino ist das Aussehen von Apple: nimm die Widgets aus "
                                        f"{dartteile.MATERIAL}")
        elif paket and uri.startswith(f"package:{paket}/"):
            ziel = uri.split("/", 1)[1]
            ziel = posixpath.relpath("src/" + ziel, posixpath.dirname(datei)) if datei else ziel
            yield m.start(), "DART07", f"die eigenen Dateien lädt der relative Pfad: {m['art']} '{ziel}';"


def befunde(text, paket="", datei=""):
    """Die eigenen Befunde einer Datei als (Zeile, Spalte, Regel, Meldung), nach Zeile und Spalte; keine, wenn sie sich
    nicht zerlegen lässt. paket ist der Name aus pubspec.yaml, datei der Pfad im Projekt (src/…): Damit nennt DART07 den
    richtigen Pfad."""
    try:
        maske = dartteile.maske(text)
        raus = [f for regel in (_knoepfe, _zustand, _halter, _nach_await) for f in regel(maske, text)]
        still = dartteile.stille_faenge(text)
    except dartteile.TeilFalsch:
        return []
    raus += _importe(text, paket, datei)
    raus += [(m.start(), "DART02", "print und debugPrint bleiben nicht im Code: Der Mensch sieht die Konsole nicht")
             for m in _DRUCK.finditer(maske)]
    raus += [(m.start(), "DART03", "ignore() verschluckt den Fehler: warte mit await und sag dem Menschen, was nicht "
                                   "geht") for m in _IGNORE.finditer(maske)]
    fremd = {}
    for m in _FREMDE_ZEICHEN.finditer(maske):
        fremd.setdefault(m.group(), m.start())
    raus += [(i, "DART06", f"{name}: Namen in Dart nur aus a bis z, A bis Z, 0 bis 9 und _, hier "
                           + "".join(_UMLAUT.get(c, c) for c in name)) for name, i in fremd.items()]
    fertig, zeilen = [(*_stelle(text, i), regel, meldung) for i, regel, meldung in raus], text.split("\n")
    for zeile, arten in still:
        m = re.search(r"\b(?:on|catch|catchError|onError)\b", zeilen[zeile - 1])
        fertig.append((zeile, m.start() + 1 if m else 1, "DART03",
                       f"catch ({' | '.join(arten)}) macht still weiter: lass den Fehler durch oder sag dem Menschen, "
                       "was nicht geht"))
    return sorted(set(fertig))


# --- Der Prüfer von Dart ----------------------------------------------------------------------------------------------

# Was neben jedem Fehler zählt. Die Warnungen gibt dart analyze von selbst aus, die Hinweise (LINTS) schaltet die
# Einstellung in der Werkstatt an.
LINTS = ("use_build_context_synchronously", "unawaited_futures", "collection_methods_unrelated_type",
         "unrelated_type_equality_checks", "no_logic_in_create_state", "hash_and_equals", "control_flow_in_finally",
         "throw_in_finally", "valid_regexps", "recursive_getters")
MELDEN = frozenset((
    *LINTS, "unused_import", "duplicate_import", "unused_local_variable", "dead_code",
    "dead_code_catch_following_catch", "dead_code_on_catch_subtype", "unreachable_switch_case", "must_be_immutable",
    "must_call_super", "override_on_non_overriding_member", "invalid_use_of_protected_member",
    "invalid_use_of_visible_for_testing_member", "equal_elements_in_set", "equal_keys_in_map",
    "unawaited_return_in_try_block", "argument_type_not_assignable_to_error_handler",
    "invalid_return_type_for_catch_error", "invalid_return_type_for_then", "body_might_complete_normally_catch_error",
    "null_check_always_fails", "null_argument_to_non_null_type", "constant_pattern_never_matches_value_type",
    "pattern_never_matches_value_type", "unnecessary_nan_comparison"))
OPTIONEN = "linter:\n  rules:\n" + "".join(f"    - {r}\n" for r in LINTS)
# Der Weg im Kit statt des Rats von Dart, wo er feststeht
_WEG = {
    "use_build_context_synchronously": "Davor steht if (!mounted) return; (in einer Methode des State) oder "
                                       "if (!context.mounted) return; (mit dem context eines builder)",
    "unawaited_futures": "Davor gehört await; soll es nebenher laufen, unawaited(…) aus dart:async",
    "must_be_immutable": "Im Widget ist jedes Feld final; was sich ändert, steht in seinem State",
    "no_logic_in_create_state": "Der State liest widget.<Feld>, createState gibt nichts mit",
}


class OhneDart(Exception):
    """dart analyze ist nicht gelaufen; der Text nennt den Grund."""


def _bruecke(wurzel):
    """Die Brücke des Projekts als Modul: Nur sie weiß, wo ihre Werkstatt liegt und wie sie entsteht."""
    pfad = Path(wurzel) / kitpfade.testordner() / dartteile.BRUECKE[0]
    if not pfad.is_file():
        raise OhneDart(f"{kitpfade.testordner()}/{pfad.name} fehlt")
    spec = importlib.util.spec_from_file_location("dartguete_bruecke", pfad)
    modul = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = modul
    schreiben, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(modul)
    finally:
        sys.dont_write_bytecode = schreiben
    return modul


def _tausche(ziel, inhalt):
    """Schreibt inhalt nach ziel und liefert, was dort stand, für _zurueck; None, wenn sich nichts ändert."""
    vorher = (ziel.read_bytes(), ziel.stat().st_mtime_ns) if ziel.is_file() else (None, 0)
    if vorher[0] == inhalt:
        return None
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_bytes(inhalt)
    return vorher


def _zurueck(ziel, vorher):
    """Die Datei wie vorher, auch ihr Datum: Sonst übersetzte Flutter sie beim nächsten Test neu."""
    if vorher[0] is None:
        ziel.unlink(missing_ok=True)
        return
    ziel.write_bytes(vorher[0])
    os.utime(ziel, ns=(vorher[1], vorher[1]))


def _anderer_context(maske, i):
    """Ob der context an i einem builder gehört: Dort sagt mounted des State nichts. Im build des State ist er derselbe
    wie der des State, und if (!mounted) return; genügt."""
    while (auf := _auf(maske, i)) >= 0:
        stueck = maske[auf + 1:i]
        for m in re.finditer(r"\(([^()]*)\)\s*(?:async\s*)?=>", stueck):  # eine Funktion mit =>, die noch läuft
            if re.search(r"\bcontext\b", m.group(1)) and not re.search(r"[,;]", _flach(maske, auf + 1 + m.end(), i)):
                return not _davor(maske, auf + 1 + m.start(), r"\bbuild\s*$")
        if maske[auf] == "{" and _funktion(maske, auf) is not None:
            zu = _davor(maske, auf, r"\)\s*(?:async\s*\*?|sync\s*\*)?\s*$")
            klammer = _auf(maske, max(0, auf - 300) + zu.start()) if zu else auf
            if re.search(r"\bcontext\b", maske[klammer:auf]):
                return not _davor(maske, klammer, r"\bbuild\s*$")
        i = auf
    return False


def _vorsicht(regel, maske, von, bis):
    """Ob der Fund an von bis bis nur Vorsicht ist, die nie gebraucht wird, und damit kein neuer Versuch wert: ein ??
    hinter einem Wert, der nie null ist, ein _ hinter allen Fällen eines switch, ein return oder throw hinter einem
    Block, der schon überall endet, eine Variable, die nur ein for oder ein Muster verlangt, und ein Ton oder ein
    Zittern, auf das niemand wartet."""
    davor = maske[:von].rstrip()
    if regel == "dead_code":
        return maske.startswith("??", von) or davor.endswith("}") and bool(re.match(r"(?:return|throw)\b", maske[von:]))
    if regel == "unreachable_switch_case":  # Dart nennt im switch mit => das =>, sonst das case
        return bool(re.search(r"(?<![\w$.])_$", davor) or re.match(r"case\s+_\s*:", maske[von:]))
    if regel == "unused_local_variable":
        return not re.match(r"\s*[=;]", maske[bis:])
    return regel == "unawaited_futures" and bool(re.search(r"\b(?:HapticFeedback|System(?:Sound|Chrome))\s*\.$", davor))


def _melden(d, text):
    """Ob ein Fund von dart analyze zählt."""
    regel, fremd = d["code"], "unrelated 'mounted'" in d["problemMessage"]
    if d["severity"] == "ERROR" or regel not in MELDEN:
        return d["severity"] == "ERROR"
    if regel == "use_build_context_synchronously" and not fremd:
        return True
    try:
        maske = dartteile.maske(text)
    except dartteile.TeilFalsch:
        return True
    zeilen = maske.split("\n")  # offset zählt ein 🙂 doppelt, Zeile und Spalte stören weniger
    von, bis = (sum(len(z) + 1 for z in zeilen[:s["line"] - 1]) + s["column"] - 1
                for s in (d["location"]["range"][n] for n in ("start", "end")))
    if fremd:
        # State.context mit context.mounted bleibt ein Fehler: context wirft, wenn die Seite weg ist
        return _anderer_context(maske, von) or not re.search(r"(?<![\w$.])mounted\b", maske[:von])
    return not _vorsicht(regel, maske, von, bis)


def _werkstatt(modul):
    """Die Werkstatt der Brücke modul auf dem Stand des Projekts, mit den Regeln für dart analyze: (sie, ihr Ordner
    lib). Wer sie hält, hält ihre Sperre: Bis dahin nimmt kein anderer Lauf denselben Ordner. OhneDart, wenn es sie
    nicht gibt."""
    try:
        werkstatt = modul._Werkstatt()
        lib = Path(werkstatt.bereit()) / "lib"
        werkstatt.abgleichen()
    except (AttributeError, OSError, RuntimeError, subprocess.SubprocessError) as e:
        raise OhneDart(str(e) or type(e).__name__) from None
    _tausche(lib.parent / "analysis_options.yaml", OPTIONEN.encode())
    return werkstatt, lib


def _diagnosen(lib, ziele):
    """Was dart analyze zu den Dateien oder Ordnern ziele in der Werkstatt sagt, wie es im JSON steht."""
    try:
        lauf = subprocess.run([dartteile.dart(), "--suppress-analytics", "analyze", "--format=json", *map(str, ziele)],
                              cwd=lib.parent, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=FRIST_S, check=False)
        zeile = next((z for z in lauf.stdout.splitlines() if z.startswith("{")), "")
        return json.loads(zeile)["diagnostics"]
    except subprocess.TimeoutExpired:
        raise OhneDart(f"dart analyze endete nicht in {FRIST_S} s") from None
    except (OSError, ValueError, KeyError):
        raise OhneDart("dart analyze gab nichts Lesbares aus") from None


def fehler(wurzel):
    """Welle S92a (Kit-BL-654): jeder Fehler im ganzen Code der App, wie er unter wurzel liegt, als (Datei, Regel,
    Meldung, (Zeile, Spalte) von, bis), beide ab 1. Was hier steht, lässt sich nicht übersetzen. OhneDart, wenn dart
    nicht gelaufen ist."""
    if dartteile.dart() is None:
        raise OhneDart("flutter fehlt")
    modul, raus = _bruecke(wurzel), []
    anfang = getattr(modul, "QUELLE", "src") + "/"
    werkstatt, lib = _werkstatt(modul)
    for d in _diagnosen(lib, [lib]):
        if d["severity"] != "ERROR":
            continue
        ort, stelle = Path(d["location"]["file"]).resolve(), d["location"]["range"]
        raus.append((anfang + ort.relative_to(lib.resolve()).as_posix(), d["code"], " ".join(
            d["problemMessage"].split()), *((stelle[n]["line"], stelle[n]["column"]) for n in ("start", "end"))))
    del werkstatt  # bis hierher gehörte ihr Ordner diesem Lauf
    return sorted(raus)


def von_dart(wurzel, dateien):
    """Die Funde von dart analyze je Datei: {Name: [(Rang, Zeile, Spalte, Regel, Meldung)]}, Rang 0 ein Fehler. dateien:
    {Name: (Pfad im Projekt, Inhalt)}. Die Werkstatt der Brücke steht danach auf dem Stand des Projekts. OhneDart, wenn
    dart nicht gelaufen ist."""
    if dartteile.dart() is None:
        raise OhneDart("flutter fehlt")
    modul = _bruecke(wurzel)
    anfang = getattr(modul, "QUELLE", "src") + "/"
    dateien = {n: (p[len(anfang):], b) for n, (p, b) in dateien.items() if p.startswith(anfang)}
    if not dateien:
        return {}
    werkstatt, lib = _werkstatt(modul)
    getauscht = {}
    try:
        for pfad, inhalt in dateien.values():
            vorher = _tausche(lib / pfad, inhalt)
            if vorher:
                getauscht[lib / pfad] = vorher
        funde = _diagnosen(lib, [lib / p for p, _ in dateien.values()])
    except OSError:
        raise OhneDart("dart analyze gab nichts Lesbares aus") from None
    finally:
        for ziel, vorher in getauscht.items():
            _zurueck(ziel, vorher)
        del werkstatt  # bis hierher gehörte ihr Ordner diesem Lauf
    raus = {n: [] for n in dateien}
    for d in funde:
        ort = Path(d["location"]["file"]).resolve()
        for name, (pfad, inhalt) in dateien.items():
            if ort != (lib / pfad).resolve() or not _melden(d, inhalt.decode("utf-8", "replace")):
                continue
            stelle, regel = d["location"]["range"]["start"], d["code"]
            meldung = " ".join(f"{d['problemMessage']} {_WEG.get(regel) or d.get('correctionMessage') or ''}".split())
            raus[name].append((0 if d["severity"] == "ERROR" else 1, stelle["line"], stelle["column"], regel, meldung))
    return raus


# --- Aufruf -----------------------------------------------------------------------------------------------------------

def _paket(wurzel):
    """Der Name der App aus pubspec.yaml; leer ohne."""
    try:
        m = re.search(r"^name:\s*['\"]?(\w+)", (Path(wurzel) / "pubspec.yaml").read_text(encoding="utf-8"), re.M)
    except (OSError, ValueError):
        return ""
    return m.group(1) if m else ""


def main(argv=None):
    """Prüft jede Datei aus argv; Exit 1 mit Befund, 0 ohne, 2 ohne lesbare Datei."""
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print("Aufruf: dartguete.py <datei.dart> …", file=sys.stderr)
        return 2
    hier = Path.cwd().resolve()
    wurzel = Path(os.environ.get("DARTGUETE_WURZEL") or hier).resolve()
    dateien, paket = {}, _paket(wurzel)
    for name in argv:
        try:
            inhalt = Path(name).read_bytes()
        except OSError as e:
            print(f"dartguete: {name}: {e.strerror}", file=sys.stderr)
            return 2
        ganz = Path(name).resolve()
        dateien[name] = (ganz.relative_to(hier).as_posix() if hier in ganz.parents else name, inhalt)
    funde = {}
    try:
        funde = von_dart(wurzel, dateien)
    except OhneDart as e:
        # kein „:<Zahl>:<Zahl>: “ darin: guete.befunde läse die Zeile sonst als Befund
        print("dartguete: ohne den Prüfer von Dart, " + re.sub(r":(?=\d)", " ", " ".join(str(e).split())),
              file=sys.stderr)
    for name, (pfad, inhalt) in dateien.items():
        text = inhalt.decode("utf-8-sig", "replace").replace("\r\n", "\n")  # Kit-BL-736: wie in befunde gezählt
        eigene = [(1, *b) for b in befunde(text, paket, pfad)]
        # Mit dem alten Material neben dem neuen ist jeder Name doppelt: ein Befund statt hundert
        doppelt = any(b[3] == "DART01" for b in eigene)
        fremde = [f for f in funde.get(name, []) if not (doppelt and f[3] == "ambiguous_import")]
        funde[name] = sorted({*eigene, *fremde})
        for _, zeile, spalte, regel, meldung in funde[name]:
            print(f"{name}:{zeile}:{spalte}: {regel} {meldung}")
    return 1 if any(funde.values()) else 0


if __name__ == "__main__":
    kitpfade.ausgabe_utf8()
    sys.exit(main())
