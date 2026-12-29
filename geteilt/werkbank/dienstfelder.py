"""Die Felder eines Dienstes im Netz gegen die echte Antwort halten (Skizze H, Welle S69, Kit-BL-564, Kit-BL-566).

Seit Welle S67 (Kit-BL-560) trägt ein Auftrag, der einen Dienst im Netz abfragt, dessen echte Antwort in einem Zaun
json. Im Feld folgte Kaskade 5 ihr, und die Handabnahme mit dem echten Schlüssel war grün; aber Harry nahm für seinen
Fund eine Form an, die der Dienst nie schickt („standingGroups“, „mode“), sein Test war damit rot, und Frank baute für
die erfundene Form eine Weiche in den Code. Der Owner hatte gefragt: „Kann das local teamkit dann selbständig Dokus zu
Schnittstellen finden und somit die Umsetzung korrekt anwenden?“ und die Kontrolle der Namen mit „A“ notieren lassen.

echte_felder: die Namen aus den Antworten in allen Aufträgen des Plan-Ordners, in jeder Tiefe.
erfundene_felder: in einem Test die Namen einer Attrappe, die die echte Antwort nicht hat: Ein Dict im Test (oder in
einem JSON-Text darin), das einen Namen aus der echten Antwort trägt oder in einem solchen Dict liegt, darf nur Namen
der echten Antwort tragen oder Namen, die der Produktivcode selbst als Text nennt (etwa die eigenen Schlüssel "teams"
und "stand"). Ohne echte Antwort im Projekt prüft es nichts.
"""
import ast
import json
import re
from pathlib import Path

import bashteile
import jsteile
import kitpfade
import netz
import phpteile
import pwshteile
import dartteile

ZAEUNE = ("json",)
_ZAUN = re.compile(r"^[ \t]*(`{3,}|~{3,})[ \t]*([^\s`]*)[^\n]*\n(.*?)^[ \t]*\1[ \t]*$", re.MULTILINE | re.DOTALL)
NETZ = re.compile(r"urlopen|urllib\.request|requests\.|http\.client|https?://")


def _namen(wert, ziel):
    """Alle Namen der Dicts in wert, in jeder Tiefe, in die Menge ziel."""
    if isinstance(wert, dict):
        for k, v in wert.items():
            ziel.add(str(k))
            _namen(v, ziel)
    elif isinstance(wert, list):
        for v in wert:
            _namen(v, ziel)


def antworten(wurzel):
    """Die echten Antworten aus den Aufträgen des Plan-Ordners: je Zaun json der gelesene Wert, in der Folge der
    Aufträge, jeder Wert einmal."""
    werte, gesehen = [], set()
    ordner = Path(wurzel) / kitpfade.planordner()
    for auftrag in sorted(ordner.glob("team-kaskade-*/auftrag.md")):
        try:
            text = auftrag.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
        except OSError:
            continue
        rumpf = text.split("\n---\n", 1)[-1]
        for m in _ZAUN.finditer(rumpf):
            if m.group(2).lower() not in ZAEUNE:
                continue
            wert = netz.als_json(m.group(3))
            schluessel = json.dumps(wert, sort_keys=True, ensure_ascii=False)
            if isinstance(wert, (dict, list)) and schluessel not in gesehen:
                gesehen.add(schluessel)
                werte.append(wert)
    return werte


def echte_felder(wurzel):
    """Die Namen aus allen echten Antworten (antworten), in jeder Tiefe; leer ohne Antwort."""
    namen = set()
    for wert in antworten(wurzel):
        _namen(wert, namen)
    return namen


def code_texte(wurzel):
    """Jeder Text im Produktivcode (Python: jede Zeichenkette; Bash: bashteile.zeichenketten; seit Welle S75d
    JavaScript: jsteile.zeichenketten; seit Welle S84a PHP: phpteile.zeichenketten; seit Welle S92 Dart, seit Welle
    S110 PowerShell)."""
    texte = set()
    src = Path(wurzel) / kitpfade.produktivcode()
    if not src.is_dir():
        return texte
    for p in sorted(src.rglob("*")):
        if p.suffix not in (".py", ".sh", ".js", ".php", ".dart", ".ps1") or not p.is_file():
            continue
        try:
            code = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if p.suffix == ".sh":
            texte.update(bashteile.zeichenketten(code))
            continue
        if p.suffix == ".js":
            texte.update(jsteile.zeichenketten(code))
            continue
        if p.suffix == ".php":  # Welle S84a (Kit-BL-582)
            texte.update(phpteile.zeichenketten(code))
            continue
        if p.suffix == ".dart":  # Welle S92 (Kit-BL-396)
            texte.update(dartteile.zeichenketten(code))
            continue
        if p.suffix == ".ps1":  # Welle S110 (Kit-BL-387)
            texte.update(pwshteile.zeichenketten(code))
            continue
        try:
            baum = ast.parse(code)
        except SyntaxError:
            continue
        texte.update(k.value for k in ast.walk(baum) if isinstance(k, ast.Constant) and isinstance(k.value, str))
    return texte


def _pruefe_wert(wert, echt, eigen, im_dienst, falsch):
    """Ein Wert aus JSON: ein Dict gehört zur Antwort des Dienstes, wenn es einen echten Namen trägt oder in einem
    Dict liegt, das dazugehört; dann darf es nur echte oder eigene Namen tragen."""
    if isinstance(wert, dict):
        namen = [str(k) for k in wert]
        dabei = im_dienst or bool(set(namen) & echt)
        if dabei:
            falsch.update(n for n in namen if n not in echt and n not in eigen)
        for v in wert.values():
            _pruefe_wert(v, echt, eigen, dabei, falsch)
    elif isinstance(wert, list):
        for v in wert:
            _pruefe_wert(v, echt, eigen, im_dienst, falsch)


def _pruefe_knoten(knoten, echt, eigen, im_dienst, falsch):
    """Wie _pruefe_wert für den Baum des Tests: Dicts, Listen und Aufrufe wie json.dumps({...}) reichen die
    Zugehörigkeit weiter, jeder andere Knoten beginnt neu; ein Text, der JSON ist, wird gelesen."""
    if isinstance(knoten, ast.Dict):
        namen = [k.value for k in knoten.keys if isinstance(k, ast.Constant) and isinstance(k.value, str)]
        dabei = im_dienst or bool(set(namen) & echt)
        if dabei:
            falsch.update(n for n in namen if n not in echt and n not in eigen)
        for v in knoten.values:
            _pruefe_knoten(v, echt, eigen, dabei, falsch)
        return
    if isinstance(knoten, (ast.List, ast.Tuple, ast.Set)):
        for e in knoten.elts:
            _pruefe_knoten(e, echt, eigen, im_dienst, falsch)
        return
    if isinstance(knoten, ast.Constant) and isinstance(knoten.value, (str, bytes)):
        text = knoten.value.decode("utf-8", "replace") if isinstance(knoten.value, bytes) else knoten.value
        if text.lstrip()[:1] in ("{", "["):
            _pruefe_wert(netz.als_json(text), echt, eigen, im_dienst, falsch)
        return
    weiter = im_dienst and isinstance(knoten, (ast.Call, ast.Attribute))
    for kind in ast.iter_child_nodes(knoten):
        _pruefe_knoten(kind, echt, eigen, weiter, falsch)


def erfundene_felder(test, wurzel, dazu=""):
    """Die Namen einer Attrappe im Test, die die echte Antwort nicht hat (siehe oben), sortiert; leer ohne echte
    Antwort im Projekt, ohne solche Namen oder wenn der Test kein Python ist. Ein Name, der in dazu steht (die Anfrage
    mit Aufgabe und Dateien), ist nicht erfunden (Welle S98, Kit-BL-698): Ein neues eigenes Feld steht noch nicht im
    Code, und der Test war nach drei Versuchen verworfen."""
    echt = echte_felder(wurzel)
    if not echt:
        return []
    try:
        baum = ast.parse(test)
    except SyntaxError:
        return []
    falsch = set()
    _pruefe_knoten(baum, echt, code_texte(wurzel), False, falsch)
    return sorted(n for n in falsch if not re.search(rf"(?<!\w){re.escape(n)}(?!\w)", dazu))


def kurz(wurzel, zeichen=2500):
    """Die echten Antworten als Text für eine Anfrage: je Antwort ein Zaun json, Listen auf zwei Einträge gekürzt,
    zusammen höchstens zeichen Zeichen."""
    teile = [f"```json\n{json.dumps(netz.kuerzen(w), ensure_ascii=False, indent=1)}\n```" for w in antworten(wurzel)]
    text = "\n".join(teile)
    return text if len(text) <= zeichen else text[:zeichen] + "\n… (gekürzt)"


def fehler(test, wurzel, dazu=""):
    """Der Satz für den Testschreiber, wenn eine Attrappe Felder nutzt, die der Dienst nicht schickt; sonst leer."""
    falsch = erfundene_felder(test, wurzel, dazu)
    if not falsch:
        return []
    return [f"Die Attrappe antwortet mit Feldern, die die echte Antwort im Auftrag nicht hat: {', '.join(falsch)}. "
            "Eine Attrappe antwortet genau wie der Dienst, mit denselben Feldern in derselben Schachtelung; soll sie "
            "eine kaputte Antwort zeigen, lässt sie echte Felder weg oder gibt ihnen falsche Werte, erfindet aber "
            f"keine. So antwortet der Dienst wirklich (aus dem Auftrag, gekürzt):\n{kurz(wurzel)}\n(Kit-BL-566)"]


def abschnitt(wurzel, inhalte):
    """Für Harry und Marv: die echten Antworten als Abschnitt der Anfrage, wenn eine der Dateien (Pfad auf Inhalt)
    einen Dienst im Netz abfragt und das Projekt echte Antworten hat; sonst leer."""
    if not any(NETZ.search(inhalt or "") for inhalt in inhalte.values()):
        return ""
    text = kurz(wurzel)
    if not text:
        return ""
    return ("\n=== ECHTE ANTWORT DES DIENSTES ===\nSo antwortet der Dienst im Netz wirklich (aus dem Auftrag, gekürzt). "
            "Ein Fund nimmt keine andere Form an, und eine Attrappe antwortet genau so (Kit-BL-566).\n" + text + "\n")
