"""Kit-BL-567 (Skizze H, Welle S70): Ein Frank-Fix passt auf Freigabe des Menschen einen Test an, der einen Fehler
festschreibt.

Der Owner am 2026-12-22 nach Kaskade 5 in `Feld L`: „Die ganze Kaskade hätte m.M.n. auch in einem Frankfix
erledigt werden können“. Zwei Funktionen in einer Datei waren falsch, aber die Abnahmetests von Kaskade 4
schrieben die erfundene Form der Antwort fest, und einen Test einer Kaskade änderte nur plan. Auf die Frage, ob
ein Frank-Fix solche Tests künftig anpassen darf: „A“. Nachweislich heißt: Axel nennt den Test in einer Akte zum
Fund als Ursache, und der Mensch gibt ihn frei (Zeile Geänderte Datei: im Frank-Fix, frankfix.freigeben). Frank
ändert ihn dann mit dem Fix, und bau prüft je Versuch, was sich am Test ändert (pruefen): Jeder Fall bleibt mit
seinem Namen, keine Prüfung (assert) fällt weg, kein skip, kein xfail kommt dazu; geändert sind nur Fälle, die der
Fix rot macht (der alte Test gegen den neuen Code), dazu Hilfsfunktionen und Attrappen; ein geänderter Fall prüft
noch etwas (jede_pruefung_falsch, Welle S92a, Kit-BL-655); und die Attrappe nennt keine Felder, die die echte Antwort
nicht hat und die der alte Test nicht schon nannte (Kit-BL-566). Ändert Frank den Test, prüft jeder Fall auch danach,
was er wörtlich aus dem Auftrag prüfte, höchstens mit einem anderen Wert am Platzhalter (wortlaut_weg, Welle S116,
Kit-BL-743). Für eine Zeile Test anpassen: gilt das nicht: Dort zählt, was das Programm heute tut.
"""
import ast
import re
import sys
from pathlib import Path

import bausteine
import dienstfelder
import kitpfade

_ROT = re.compile(r"^(?:FAILED|ERROR) ([^\s:]+\.py)(?:::([\w-]+))?", re.M)
_SKIP = re.compile(r"\b(?:skip|xfail)\b")


def ist_test(pfad):
    """Ob pfad (relativ zur Wurzel, mit /) eine Testdatei <Test-Ordner>/test_*.py ist."""
    p = Path(str(pfad).replace("\\", "/"))
    return p.suffix == ".py" and p.parent.as_posix() == kitpfade.testordner() and p.name.startswith("test_")


def _ist_fall(knoten):
    """Ein Fall, wie pytest ihn sammelt: eine Funktion test… oder eine Klasse Test… oberster Ebene."""
    if isinstance(knoten, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return knoten.name.startswith("test")
    return isinstance(knoten, ast.ClassDef) and knoten.name.startswith("Test")


def faelle(baum):
    """Die Fälle eines Tests, je Name sein Baum als Text."""
    return {k.name: ast.dump(k) for k in baum.body if _ist_fall(k)}


def _pruefungen(baum):
    return sum(isinstance(k, ast.Assert) for k in ast.walk(baum))


def _ist_raises(knoten):
    ruf = knoten.func if isinstance(knoten, ast.Call) else None
    return "raises" in (getattr(ruf, "attr", ""), getattr(ruf, "id", ""))


class _Falsch(ast.NodeTransformer):
    """Jedes assert ist falsch, und pytest.raises wartet auf eine Ausnahme, die niemand wirft."""

    def visit_Assert(self, knoten):
        return ast.copy_location(ast.Assert(test=ast.Constant(False), msg=None), knoten)

    def visit_Call(self, knoten):
        self.generic_visit(knoten)
        if _ist_raises(knoten):
            knoten.args[:1] = [ast.parse("type('Nie', (Exception,), {})", mode="eval").body]
            knoten.keywords = [k for k in knoten.keywords if k.arg not in ("expected_exception", "match", "check")]
        return knoten


def jede_pruefung_falsch(text):
    """Welle S92a (Kit-BL-655): derselbe Test, nur ist jede Prüfung darin falsch (assert, pytest.raises). Ein Fall, der
    so noch grün ist, prüft nichts mehr. In einer Generalprobe schrieb das Modell um neun alte Prüfungen
    try … except RuntimeError: pass, und alles war grün, vor der Änderung und nach ihr."""
    return ast.unparse(_Falsch().visit(ast.parse(text))) + "\n"


def pruefende(text):
    """Welle S92a (Kit-BL-655): die Fälle eines Tests, in denen etwas geprüft wird (assert, pytest.raises), auch in
    einer Hilfsfunktion derselben Datei. Nur über sie sagt jede_pruefung_falsch etwas: Ein Fall, der bloß läuft, ist
    immer grün, solange nichts abbricht."""
    teile = {k.name: list(ast.walk(k)) for k in ast.parse(text).body
             if isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
    ja, davor = {n for n, k in teile.items() if any(isinstance(x, ast.Assert) or _ist_raises(x) for x in k)}, None
    while ja != davor:
        davor = set(ja)
        ja |= {n for n, k in teile.items() if any(isinstance(x, ast.Name) and x.id in davor for x in k)}
    return ja


STUMM = ("auch dann grün, wenn jede Prüfung (assert, pytest.raises) darin falsch ist; so prüft der Fall nichts mehr. "
         "Kein try mit except, das den Fehler schluckt, und keine Prüfung, die sich selbst auslässt")


def rote_faelle(wurzel, pfad, alt):
    """Die Fälle des alten Tests (Text alt), die gegen den Code im Arbeitsbaum rot sind: pytest in einer Wegwerf-Kopie,
    der alte Test an seinem Ort. None, wenn der Test als Ganzes rot ist (er sammelt nicht) oder der Lauf nichts sagt:
    Dann zählt jeder Fall als rot."""
    with bausteine.kopie(wurzel) as ort:
        (ort / pfad).parent.mkdir(parents=True, exist_ok=True)
        (ort / pfad).write_text(alt, encoding="utf-8", newline="\n")
        code, ausgabe, _ = bausteine.pruefe(ort, [sys.executable, "-m", "pytest", "-q", "-rfE", "-p",
                                                  "no:cacheprovider", pfad], bausteine.FRIST_SMOKE_S, rein=False)
    if code in (0, 5):
        return set()
    rot = set()
    for m in _ROT.finditer(ausgabe or ""):
        if m.group(1) != pfad:
            continue
        if not m.group(2):
            return None
        rot.add(m.group(2))
    return rot or None


def wortlaut_weg(wurzel, pfad, alt, neu):
    """None, wenn die Fassung neu des Tests pfad noch prüft, was alt wörtlich aus dem Auftrag prüfte (zusagen.verloren),
    sonst der Grund in einem Satz."""
    import zusagen  # spät: zieht frank und damit bau nach sich
    weg = zusagen.verloren(wurzel, pfad, alt, neu)
    return (f"der Test prüft nicht mehr, was der Auftrag wörtlich verlangt: {zusagen.in_anfuehrung(weg)}. Ändere nur den "
            "Wert, um den es geht; der Text darum herum bleibt (Kit-BL-743)" if weg else None)


def pruefen(wurzel, pfad, alt, neu):
    """None, wenn die Änderung am Test pfad (Text alt, dann neu) in Ordnung ist, sonst der Grund in einem Satz."""
    if alt == neu:
        return None
    try:
        alt_baum, neu_baum = ast.parse(alt), ast.parse(neu)
    except SyntaxError as fehler:
        return f"kein gültiges Python: {fehler}"
    alt_f, neu_f = faelle(alt_baum), faelle(neu_baum)
    if set(alt_f) != set(neu_f):
        weg, dazu = sorted(set(alt_f) - set(neu_f)), sorted(set(neu_f) - set(alt_f))
        return (f"jeder Fall bleibt mit seinem Namen (weg: {', '.join(weg) or 'nichts'}; neu: "
                f"{', '.join(dazu) or 'nichts'})")
    if _pruefungen(neu_baum) < _pruefungen(alt_baum):
        return "jede Prüfung bleibt: weniger assert als vorher"
    if len(_SKIP.findall(neu)) > len(_SKIP.findall(alt)):
        return "kein skip, kein xfail"
    geaendert = [name for name in alt_f if alt_f[name] != neu_f[name]]
    if geaendert:
        rot = rote_faelle(wurzel, pfad, alt)
        fremd = [] if rot is None else [name for name in geaendert if name not in rot]
        if fremd:
            return (f"ändere nur die Fälle, die der Fix rot macht ({', '.join(sorted(rot)) or 'keiner'}); geändert "
                    f"sind auch {', '.join(fremd)}")
        geprueft = [name for name in geaendert if name in pruefende(alt)]
        rot = rote_faelle(wurzel, pfad, jede_pruefung_falsch(neu)) if geprueft else None
        stumm = [] if rot is None else [name for name in geprueft if name not in rot]
        if stumm:
            return f"{', '.join(stumm)}: {STUMM} (Kit-BL-655)"
    erfunden = sorted(set(dienstfelder.erfundene_felder(neu, wurzel))
                      - set(dienstfelder.erfundene_felder(alt, wurzel)))
    if erfunden:
        return (f"die Attrappe antwortet mit Feldern, die die echte Antwort nicht hat: {', '.join(erfunden)}. So "
                "antwortet der Dienst wirklich (aus dem Auftrag, gekürzt):\n"
                f"{dienstfelder.kurz(wurzel)}\n(Kit-BL-566)")
    return None
