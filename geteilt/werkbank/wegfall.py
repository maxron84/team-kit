"""Was wegfällt, löscht das Kit selbst (Skizze H, Welle S134, Kit-BL-813).

DER ANLASS (2027-01-02, ein neues Aussehen in `Feld Q`)
    Der Auftrag sagte: „Die Dateien … und … fallen weg.“ Im Schnitt gab es dafür keine Form, nur neu: und aendern:.
    Das Modell schrieb zweimal aendern: mit „Die Datei wird entfernt“ und als Vorlage einen Kommentar. Gelöscht hätte
    das nichts: Die Dateien wären geblieben, mit jedem alten Test dazu.

WAS GILT
    - Im Schnitt steht weg: <Datei>. planer.schnitt_lesen nimmt diese Stufen heraus (trennen); was der Auftrag selbst
      so nennt, kommt dazu (aus_auftrag).
    - Stehen alle anderen Stufen, legt planen eine letzte an. Sie löscht die Dateien, nimmt einen Ladebefehl mit,
      dessen Namen niemand mehr braucht (ohne_laden), und lässt die alten Testfälle weg, die nur diese Dateien prüften
      (nur_davon). Was sonst noch rot ist, passt der Testschreiber an.
    - Braucht noch jemand eine Datei, bleibt sie liegen, und der Plan sagt es. Daran hält nie ein Plan an.
    - bau baut diese Stufe ohne Modell (bau._faellt_weg). Ihr Abnahmetest (abnahmetest) kommt vom Kit: Die alten
      Dateien sind weg. Eine neue mit demselben Namen stört ihn später nicht.
    - Ein alter Testfall, der nur von etwas handelt, das es danach nirgends mehr gibt (verschwunden), darf entfallen:
      Zu einem Knopf, den niemand mehr sieht, braucht es keine zwölf Tests, dass er fehlt (Kit-BL-820).
"""
import ast
import hashlib
import posixpath
import re
import sys
from pathlib import Path

import bashteile
import bausteine
import dartteile
import jsteile
import kitpfade
import phpteile
import pwshteile
import selbstpruefung
import testanpassung

TITEL = "Was wegfällt"
# In die Vorgabe zum Schnitt kommt das nur, wenn der Auftrag etwas wegfallen lässt (gefragt)
REGEL = ("- Fällt nach dem Auftrag etwas weg (ein Knopf, eine Funktion, eine Datei), kommt zuerst die Stufe der Datei, "
         "die es ruft, lädt oder sucht, und danach die der Datei, in der es steht: Nach jeder Stufe läuft alles "
         "(Kit-BL-814).\n"
         "- Fällt eine ganze Datei weg, bekommt sie am Ende eine eigene Stufe mit der Zeile weg: <Pfad der Datei> statt "
         "neu: oder aendern:, ohne Zeile funktion. Das Kit löscht sie dann selbst, samt den Tests, die nur sie prüfen, und "
         "nimmt auch die Zeile heraus, die sie in einer anderen Datei nur lädt (import, require, source). Jede Datei, die "
         "etwas daraus nutzt, hört in ihrer eigenen Stufe davor damit auf (Kit-BL-813).\n")
# Beim Messen an erfundenen Aufträgen traf das Modell die Form in 12 von 12 Läufen, wenn dort „fällt weg“ stand, und in 4
# von 12 mit „kann auch weg“ oder „brauchen wir nicht mehr“: Da kam die Vorgabe noch nicht mit. weg zählt nur klein, der
# Weg nicht
_GEFRAGT = re.compile(
    r"\bweg\b|(?i:\bwegf(?:a|ä|ae)ll|\bentf(?:a|ä|ae)ll(?:t|en)\b|\b(?:entfernt|entfernen|gelöscht|abgeschafft|raus)\b|"
    r"\b(?:he)?raus(?:nehmen|genommen|zunehmen)\b|\b(?:kein(?:e[nmrs]?)?|niemand)\b[^.;\n]{0,60}?\bmehr\b|"
    r"\b(?:brauch|benötig|nutz|benutz|verwend)\w*[^.;\n]{0,60}?\bnicht\s+mehr\b)")
# „Die Dateien `a` und `b` fallen weg“ meint sie; „Der Knopf in der Datei `a` fällt weg“ meint den Knopf
_DATEI_WEG = re.compile(
    r"(?:\b(?:die|das)\s+(?:(?:alten?|beiden|zwei|drei)\s+)*(?:Datei(?:en)?|Module?|Seiten?|Skripte?)\s+|"
    r"(?:^|[.;:]\s+)(?:[-*]\s+)?)(`[^`\s]+`(?:(?:\s*,\s*|\s+und\s+|\s+sowie\s+)`[^`\s]+`)*)\s+"
    r"((?:fällt|fallen)\b[^.;:`]*?\bweg\b|(?:entfällt|entfallen)\b|(?:wird|werden)\s+"
    r"(?:(?:damit|dann|danach|ganz|komplett|vollständig|ersatzlos|nicht)\s+)*(?:gelöscht|entfernt)\b)", re.I | re.M)
# So schrieb es das Modell in `Feld Q` zweimal in die Zeile inhalt einer Stufe aendern:
_ENTFERNT = re.compile(
    r"(?:(?:Die|Diese)\s+)?(?:ganze\s+)?Datei(?:\s+[\w./-]+)?\s+(?:(?:wird|ist|kann|fällt)\s+)?"
    r"(?:(?:damit|dann|danach|nun|jetzt|ganz|komplett|vollständig|ersatzlos)\s+)*"
    r"(?:entfernt|entfernen|gelöscht|löschen|entfällt|weg)\b|"
    r"(?:Entfernt|Entfernen|Löscht|Löschen)\s+(?:die\s+)?(?:ganze\s+)?Datei\b", re.I)
_CODE = (".py", ".sh", ".js", ".mjs", ".html", ".css", ".php", ".dart", ".ps1")  # was eine andere Datei laden kann
_TEILE = {".sh": bashteile, ".js": jsteile, ".mjs": jsteile, ".php": phpteile, ".dart": dartteile, ".ps1": pwshteile}
_TRAEGT = (".php", ".sh", ".ps1")  # hier trägt ein Ladebefehl weiter, was die geladene Datei selbst lädt


class NochGebraucht(Exception):
    """Eine andere Datei braucht noch, was wegfallen soll."""


class Schnitt(list):
    """Die Stufen des Schnitts, die das Modell baut; weg: die Dateien, die danach wegfallen."""
    weg = ()


def gefragt(text):
    """Ob der Auftrag etwas wegfallen lässt."""
    return bool(_GEFRAGT.search(text or ""))


def aus_auftrag(text, wurzel):
    """Die Dateien des Produktivcodes, von denen der Auftrag selbst sagt, dass sie wegfallen, in ihrer Folge."""
    raus = []
    for m in _DATEI_WEG.finditer(text or ""):
        if not re.search(r"\bnicht\b", m.group(2)):
            raus += [d for d in re.findall(r"`([^`]+)`", m.group(1)) if fehler(d, wurzel) is None]
    return list(dict.fromkeys(raus))


def fehler(datei, wurzel):
    """Warum die Datei nicht wegfallen kann, in einem Satz; None, wenn es geht."""
    prod = kitpfade.produktivcode()
    if ".." in Path(datei).parts or not kitpfade.unter(datei, prod):
        return f"weg: {datei} liegt nicht unter {prod}/"
    if (Path(wurzel) / datei).is_dir():
        return f"weg: {datei} ist ein Ordner, nenn jede Datei darin"
    return None if (Path(wurzel) / datei).is_file() else f"weg: {datei}, die Datei gibt es nicht"


def _ist_test(datei):
    return kitpfade.unter(datei, kitpfade.testordner())


def trennen(stufen, wurzel, weg=()):
    """(die Stufen für das Modell, die Dateien, die wegfallen, Fehler) aus den gelesenen Stufen (planer.schnitt_lesen):
    Eine Stufe mit weg: und ohne andere Datei geht heraus, ebenso eine, die eine Datei nur ändert, um sie zu entfernen,
    und eine, die eine Datei ändert, die wegfällt. Ein Test unter weg: zählt nicht: Die räumt das Kit auf. weg: die
    Dateien, die der Auftrag selbst nennt (aus_auftrag)."""
    weg, falsch, bleibt = list(weg), [], []
    for s in stufen:
        genannt = list(s.pop("weg", ()))
        if not genannt and len(s["datei"]) == 1 and not s["neu"] and _ENTFERNT.match(s["inhalt"].replace("`", "")):
            genannt, s["datei"] = s["datei"], []
        s["_nur_weg"] = bool(genannt) and not s["datei"]
        for datei in [d for d in genannt if not _ist_test(d) and d not in weg]:
            satz_ = fehler(datei, wurzel)
            if satz_:
                falsch.append(f"Stufe {s['nr']}: {satz_}")
            else:
                weg.append(datei)
    for s in stufen:
        allein = s["datei"][0] if len(s["datei"]) == 1 else None
        if s["neu"] and allein in weg:
            falsch.append(f"Stufe {s['nr']}: {allein} steht unter neu: und unter weg:")
        if not s.pop("_nur_weg") and allein not in weg:
            bleibt.append(s)
    return bleibt, weg, falsch


def schnitt_satz(weg):
    """Was im Schnitt am Ende steht, wenn etwas wegfällt: So nutzt es keine Vorlage mehr. Den Ladebefehl nimmt das Kit mit
    (ohne_laden): Eine Stufe schreibt nur ganze Funktionen, und in der Probe schrieb das Modell in Bash darum das ganze
    Skript, was nicht in Form ist."""
    return (f"\nDanach löscht das Kit selbst: {', '.join(weg)}. Die Zeile, die sie in einer alten Datei nur lädt (etwa "
            "import, require oder source), nimmt es dabei auch heraus. Kein neuer Code lädt, nutzt oder nennt sie noch.\n"
            ) if weg else ""


# --- Wer eine Datei noch lädt ------------------------------------------------------------------------------------

def _importe(baum, ziel):
    """Die import-Anweisungen in Python, die die Datei ziel laden, je (Anweisung, alias oder None, gebundene Namen)."""
    stamm, ordner = Path(ziel).stem, {Path(ziel).parent.name, kitpfade.produktivcode(), ""}
    for k in ast.walk(baum):
        if isinstance(k, ast.Import):
            yield from ((k, a, {a.asname or a.name.split(".")[0]}) for a in k.names if a.name.split(".")[-1] == stamm)
        elif isinstance(k, ast.ImportFrom) and (k.module or "").split(".")[-1] == stamm:
            yield k, None, {a.asname or a.name for a in k.names}
        elif isinstance(k, ast.ImportFrom) and (k.module or "").split(".")[-1] in ordner:
            yield from ((k, a, {a.asname or a.name}) for a in k.names if a.name == stamm)


def nennt(datei, code, ziel, alle=()):
    """Ob der Code der Datei die Datei ziel lädt oder nennt, in Python mit import, sonst mit ihrem Namen. Löst sich der
    Pfad davor zu einer anderen Datei aus alle auf, ist die gemeint."""
    if datei.endswith(".py") and ziel.endswith(".py"):
        try:
            return any(True for _ in _importe(ast.parse(code), ziel))
        except SyntaxError:
            return bool(re.search(rf"(?m)^\s*(?:from|import)\s[^\n#]*\b{re.escape(Path(ziel).stem)}\b", code))
    name = Path(ziel).name
    for m in re.finditer(rf"(?<![\w$./-])((?:[\w$.~-]*[/\\])*){re.escape(name)}(?![\w-])", code):
        vor = re.sub(r"^\$\w+/", "", m.group(1).replace("\\", "/")).lstrip("/")
        orte = {posixpath.normpath(posixpath.join(ab, vor, name))
                for ab in (posixpath.dirname(datei), kitpfade.produktivcode(), "")}
        if ziel in orte or not orte & set(alle):
            return True
    return False


_ENDE = r"[ \t]*(?:(?://|#)[^\n]*)?(?:\n|\Z)"
_LADEN = {
    ".js": re.compile(r"""^[ \t]*import\b(?!\s*[(.])([^;'"`]*?)(["'])[^"'\n]+\2[ \t]*;?""" + _ENDE, re.M),
    ".html": re.compile(r"""^[ \t]*<(?:script|link)\b([^>]*)>(?:\s*</script>)?[ \t]*(?:\n|\Z)""", re.M | re.I),
    ".css": re.compile(r"""^[ \t]*@import\b([^;\n]*);[ \t]*(?:\n|\Z)""", re.M),
    ".php": re.compile(r"""^[ \t]*(?:require|include)(?:_once)?\b([^;\n]*);""" + _ENDE, re.M),
    ".dart": re.compile(r"""^[ \t]*import\s+(["'][^"'\n]+["'][^;]*);""" + _ENDE, re.M),
    ".sh": re.compile(r"(?:^[ \t]*#[ \t]*shellcheck[ \t]+source=[^\n]*\n)?"  # geht mit: Sie gilt der Zeile darunter
                      r"^[ \t]*(?:source|\.)[ \t]+([^\n]+)(?:\n|\Z)", re.M),
    ".ps1": re.compile(r"""^[ \t]*\.[ \t]+([^\n]+)(?:\n|\Z)""", re.M)}
_LADEN[".mjs"] = _LADEN[".js"]


def _kern(text, datei):
    import planer  # spät: planer lädt dieses Modul
    return "\n".join(planer._kern(text, datei))


def _gebraucht(namen, code):
    return any(re.search(rf"(?<![\w$-]){re.escape(n)}(?![\w$-])", code) for n in namen)


def _namen(datei, text):
    """Was die Datei anderen mitbringt: ihre Funktionen, Klassen und Werte oberster Ebene; in Python sagt es der import."""
    modul = _TEILE.get(Path(datei).suffix)
    try:
        return set(modul.namen(text)) if modul else set()
    except modul.TeilFalsch:
        return set()


def _ohne_import(code, ziel):
    """(der Code in Python ohne den import von ziel, die Namen, die er band)."""
    zeilen, fort, gebunden = code.split("\n"), {}, set()
    for k, alias, bringt in _importe(ast.parse(code), ziel):
        gebunden |= bringt
        fort.setdefault(k, []).append(alias)
    for k, aliase in sorted(fort.items(), key=lambda p: -p[0].lineno):
        rest = [] if None in aliase else [a for a in k.names if a not in aliase]
        einzug, k.names = zeilen[k.lineno - 1][:k.col_offset], rest or k.names
        zeilen[k.lineno - 1:k.end_lineno] = [einzug + ast.unparse(k)] if rest else []
    return "\n".join(zeilen), gebunden


def ohne_laden(datei, code, ziel, namen=(), alle=()):
    """Der Code der Datei ohne den Befehl, mit dem sie ziel lädt; None, wenn sie etwas daraus noch braucht oder ziel auch
    sonst nennt. namen: was ziel mitbringt; in JavaScript und Python zählt, was der import selbst nennt."""
    js, muster = datei.endswith((".js", ".mjs")), _LADEN.get(Path(datei).suffix)
    gebunden = set() if js else set(namen)

    def raus(m):
        if not nennt(datei, m.group(0), ziel, alle):
            return m.group(0)
        if js:
            woerter = re.sub(r"[\w$]+\s+as\s+|\*\s*as\s+|\bfrom\b", " ", m.group(1))
            gebunden.update(re.findall(r"[A-Za-z_$][\w$]*", woerter))
        return ""
    try:
        if datei.endswith(".py"):
            neu, gebunden = _ohne_import(code, ziel)
        else:
            neu = muster.sub(raus, code) if muster else code
        kern = _kern(neu, datei)
    except SyntaxError:
        return None
    return None if nennt(datei, kern, ziel, alle) or _gebraucht(gebunden, kern) else neu


def lader(stand, alte):
    """({Datei: ihr Text ohne den Ladebefehl}, {Datei, die wegfallen soll: wer sie noch braucht}). stand: der Code, der
    bleibt ({Pfad: Text}); alte: der, der wegfällt. In PHP, Bash und PowerShell zählt dazu jeder Aufruf von etwas, das
    danach nirgends mehr steht: Es kann über eine dritte Datei kommen."""
    alle, neu, noch = {*stand, *alte}, {}, {}
    bleiben = {n for d, t in stand.items() for n in _namen(d, t)}
    for ziel, text in alte.items():
        namen = _namen(ziel, text) - bleiben
        for datei in stand:
            code = neu.get(datei, stand[datei])
            kern = _kern(code, datei)
            if nennt(datei, kern, ziel, alle):
                ohne = ohne_laden(datei, code, ziel, namen, alle)
                if ohne is None:
                    noch.setdefault(ziel, []).append(datei)
                else:
                    neu[datei] = ohne
            elif datei.endswith(_TRAEGT) and Path(datei).suffix == Path(ziel).suffix and _gebraucht(namen, kern):
                noch.setdefault(ziel, []).append(datei)
    return neu, noch


def produkt(wurzel):
    """Der Code des Produkts unter wurzel ({Pfad: Text})."""
    wurzel = Path(wurzel)
    return {p.relative_to(wurzel).as_posix(): p.read_text(encoding="utf-8", errors="replace")
            for p in sorted((wurzel / kitpfade.produktivcode()).rglob("*"))
            if p.suffix in _CODE and "node_modules" not in p.parts and p.is_file()}


def nach(wurzel, stufen):
    """Der Code des Produkts nach diesen Stufen, aus einer Wegwerf-Kopie."""
    with bausteine.kopie(wurzel) as ort:
        selbstpruefung._vorlagen_einsetzen(ort, stufen)
        return produkt(ort)


def loeschen(wurzel, weg):
    """Der Bau der letzten Stufe: nimmt den Befehl, der eine der Dateien noch lädt, aus dem Code und löscht sie.
    Liefert die Dateien, aus denen er kam. NochGebraucht, bevor sich etwas ändert, wenn jemand eine noch braucht."""
    wurzel, stand = Path(wurzel), produkt(wurzel)
    alte = {d: stand.pop(d, "") for d in weg if not _ist_test(d)}
    neu, noch = lader(stand, alte)
    if noch:
        raise NochGebraucht("; ".join(f"{', '.join(wer)} braucht noch {d}" for d, wer in noch.items()))
    for datei, text in neu.items():
        pfad = wurzel / datei
        pfad.write_bytes((text.replace("\n", "\r\n") if b"\r\n" in pfad.read_bytes() else text).encode("utf-8"))
    for datei in weg:
        (wurzel / datei).unlink(missing_ok=True)
    return sorted(neu)


def leere_ordner(wurzel, weg):
    """Räumt die Ordner auf, in denen nach dem Löschen nichts mehr liegt; der Produktivcode selbst bleibt."""
    oben = Path(wurzel) / kitpfade.produktivcode()
    for datei in weg:
        ordner = (Path(wurzel) / datei).parent
        while oben in ordner.parents and ordner.is_dir() and not any(ordner.iterdir()):
            ordner.rmdir()
            ordner = ordner.parent


# --- Die alten Tests ---------------------------------------------------------------------------------------------

def _texte_im_fall(knoten, ohne=()):
    """Die Zeichenketten eines Falls ohne Docstrings und ohne die Knoten, deren id in ohne steht."""
    doku = {id(x.value) for x in knoten if isinstance(x, ast.Expr)}.union(ohne)
    return [x.value for x in knoten if isinstance(x, ast.Constant) and isinstance(x.value, str) and id(x) not in doku]


def _umgebung(baum, knoten, geht):
    """Was ein Fall nur als Umgebung eines Aufrufs nennt, den es danach nicht mehr gibt (die id der Knoten): In
    im_dom("src/x.js", "f", seite="src/index.html") fällt x.js weg, und die Seite prüft er nicht. Auch über eine
    Konstante wie SEITE, wenn er sie sonst nicht nutzt. geht: ob ein Text nur nennt, was wegfällt."""
    fest = {t.id: k.value for k in baum.body if isinstance(k, ast.Assign) for t in k.targets if isinstance(t, ast.Name)}

    def text(k):
        k = fest.get(k.id, k) if isinstance(k, ast.Name) else k
        return k.value if isinstance(k, ast.Constant) and isinstance(k.value, str) else ""
    drin = {id(x) for ruf in knoten if isinstance(ruf, ast.Call) and ruf.args and geht(text(ruf.args[0]))
            for k in ruf.keywords for x in ast.walk(k.value)}
    sonst = {x.id for x in knoten if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load) and id(x) not in drin}
    return drin | {id(k) for name, k in fest.items() if name not in sonst}


def nur_davon(text, weg, andere):
    """Die Fälle eines Tests, die nur Dateien aus weg prüfen, samt den Helfern derselben Testdatei, die sie dafür rufen:
    Sie nennen eine davon und keine aus andere, als Text oder mit import; die Umgebung dazu (_umgebung) zählt nicht."""
    baum = ast.parse(text)
    reicht = testanpassung.reicht(baum)
    fort, da = ({Path(d).name for d in dateien} for dateien in (weg, andere))

    def aus_import(k):
        """[(gebundener Name, ob das Modul wegfällt)] für die Module des Produkts."""
        raus = []
        for a in k.names:
            kette = [*(getattr(k, "module", None) or "").split("."), *a.name.split(".")]
            treffer = [f"{x}.py" for x in kette if f"{x}.py" in fort | da]
            if treffer:
                raus.append((a.asname or a.name.split(".")[0], treffer[-1] in fort))
        return raus

    def aus_text(wort):
        """Je Datei des Produkts, die der Text nennt, ob sie wegfällt."""
        raus = []
        for name in re.findall(r"[\w-]+(?:\.[\w-]+)+", wort):
            if name in fort and name in da:  # zwei Dateien eines Namens: nur der ganze Pfad sagt, welche
                raus.append(any(d in wort for d in weg) and not any(d in wort for d in andere))
            elif name in fort or name in da:
                raus.append(name in fort)
        return raus

    oben, ja = {}, set()
    for k in baum.body:
        for name, urteil in aus_import(k) if isinstance(k, (ast.Import, ast.ImportFrom)) else ():
            oben[name] = oben.get(name, True) and urteil
    for fall in [k for k in baum.body if testanpassung._ist_fall(k)]:
        knoten = reicht(fall)
        urteile = [oben[x.id] for x in knoten if isinstance(x, ast.Name) and x.id in oben]
        urteile += [u for x in knoten if isinstance(x, (ast.Import, ast.ImportFrom)) for _, u in aus_import(x)]
        ohne = _umgebung(baum, knoten, lambda wort: bool(u := aus_text(wort)) and all(u))
        urteile += [u for wort in _texte_im_fall(knoten, ohne) for u in aus_text(wort)]
        if urteile and all(urteile):
            ja.add(fall.name)
    return ja


def hat_faelle(text):
    return any(testanpassung._ist_fall(k) for k in ast.parse(text).body)


def ohne_diese(text, faelle, weg):
    """Der Test ohne diese Fälle und ohne den import einer Datei aus weg, den danach niemand mehr braucht."""
    neu = testanpassung.ohne_faelle(text, faelle)
    for datei in weg if hat_faelle(neu) else ():
        if datei.endswith(".py"):
            neu = ohne_laden("test.py", neu, datei) or neu
    return neu


_ATTRIBUT = re.compile(r"""\b(id|class|name|for|data-[\w-]+)\s*=\s*["']([^"']*)["']""")
_ERKLAERT = re.compile(r"\b(?:const|let|var|function\*?|class|def|enum)\s+\$?([A-Za-z_$][\w$]*)")
_WORT = re.compile(r"""(["'`])([#.]?[A-Za-z_][\w.#-]{2,})\1""")


def _namen_im_code(stand):
    """Wie etwas im Code heißt: Dateien, Kennungen und Klassen einer Seite, Funktionen, Konstanten und einzelne Wörter in
    Anführungszeichen (ein Befehl, ein Schlüssel im Speicher)."""
    raus = set()
    for datei, text in stand.items():
        raus.add(Path(datei).name)
        for art, wert in _ATTRIBUT.findall(text):
            raus.update(wert.split(), [art] * art.startswith("data-"))
        if datei.endswith(".css"):
            raus.update(re.findall(r"[.#]([A-Za-z][\w-]*)", text))
        raus.update(_ERKLAERT.findall(text), (w.lstrip("#.") for _, w in _WORT.findall(text)))
    return {n for n in raus if len(n) >= 3}


def _worte(text):
    """Die Wörter eines Textes, auch design-knopf und design.js."""
    return {*re.findall(r"[\w-]+", text), *re.findall(r"[\w$-]+", text), *re.findall(r"[\w$-]+(?:\.[\w$-]+)+", text)}


def verschwunden(vorher, nachher):
    """Was im Code vorher einen Namen hat und danach nirgends mehr vorkommt, auch nicht als Wort in einem Text
    ({Pfad: Text} vor dem Plan und an seinem Ende)."""
    danach = {w for d, t in nachher.items() for w in (*_worte(d), *_worte(t))}
    return {n for n in _namen_im_code(vorher) if n not in danach}


def handelt_davon(text, fall, namen):
    """Was ein Fall eines Tests von dem nennt, das es danach nirgends mehr gibt (namen), in fester Folge."""
    baum = ast.parse(text)
    k = next((k for k in baum.body if getattr(k, "name", None) == fall), None)
    knoten = testanpassung.reicht(baum)(k) if k else []
    worte = {w for t in _texte_im_fall(knoten) for w in _worte(t)}
    worte |= {getattr(x, "id", getattr(x, "attr", None)) for x in knoten}
    return sorted(worte & set(namen))


def abnahmetest(kaskade, nr, alte):
    """Der Abnahmetest der letzten Stufe: Von jeder alten Datei ({Pfad: Bytes}) ist der Inhalt weg. Eine neue Datei mit
    demselben Namen stört ihn später nicht."""
    summen = "".join(f'    "{pfad}":\n        "{_summe(inhalt)}",\n' for pfad, inhalt in alte.items())
    return (f'"""Kaskade {kaskade}, Stufe {nr}: Was wegfällt, ist weg. Geschrieben von der Werkbank (Kit-BL-813)."""\n'
            "import hashlib\nfrom pathlib import Path\n\nimport pytest\n\n"
            f"WURZEL = Path(__file__).resolve().parents[{len(Path(kitpfade.testordner()).parts)}]\n"
            f"ALT = {{  # je Datei die Prüfsumme ihres letzten Inhalts\n{summen}}}\n\n\n"
            'def _summe(pfad):\n    return hashlib.sha256(pfad.read_bytes().replace(b"\\r\\n", b"\\n")).hexdigest()\n\n\n'
            '@pytest.mark.parametrize("datei", ALT)\ndef test_die_alte_datei_ist_weg(datei):\n'
            "    pfad = WURZEL / datei\n    assert not pfad.is_file() or _summe(pfad) != ALT[datei]\n")


def _summe(inhalt):
    return hashlib.sha256(inhalt.replace(b"\r\n", b"\n")).hexdigest()


# --- Die letzte Stufe im Plan ------------------------------------------------------------------------------------

def _fuenf(namen):
    """Höchstens fünf Namen, dann die Zahl der übrigen."""
    namen = list(namen)
    return ", ".join(namen[:5]) + (f" und {len(namen) - 5} weitere" if len(namen) > 5 else "")


def im_plan(w, abnahme):
    """Die letzte Stufe als Text im Plan; abnahme: das Ziel ihres Abnahmetests."""
    import planer
    zaun = "".join(f"weg: {d}\n" for d in [*w["weg"], *w["tests"]]) + f"abnahme: {abnahme}\n"
    zaun += "".join(f"bestand: {d}\n" for d in w["bestand"])
    return (f"## Stufe {w['nr']} {planer.STRICH} {TITEL}\n\n{text_der_stufe(w)}\n\n**Verifikation:** die Abnahmetests."
            f"\n\n{planer.ZAUN}bauauftrag\n{zaun}{planer.ZAUN}\n\n")


def text_der_stufe(w):
    teile = [f"**Umsetzung:** {', '.join(f'`{d}`' for d in w['weg'])} {'fällt' if len(w['weg']) == 1 else 'fallen'} "
             "weg. Das löscht das Kit selbst; ein Modell läuft dafür nicht."]
    if w["lader"]:
        teile.append("Den Befehl, der es noch lädt, nimmt es aus " + ", ".join(f"`{d}`" for d in w["lader"]) + ".")
    if w["tests"]:
        teile.append("Diese Testdateien prüften nur das und gehen mit: " + ", ".join(f"`{d}`" for d in w["tests"]) + ".")
    return " ".join([*teile, "Alles andere bleibt, wie es ist."])


def satz(w, kurz=False):
    """Was die letzte Stufe löscht und was liegen bleibt, in einem Satz; kurz ohne die Gründe."""
    teile = []
    if w["weg"]:
        zahl, wo = sum(w["faelle"].values()), "; ".join(f"{d} ({n})" for d, n in w["faelle"].items())
        teile.append(f"Stufe {w['nr']} löscht, was wegfällt: {_fuenf(w['weg'])}" + (
            "" if not zahl else ", und 1 alten Testfall, der nur das prüfte" if zahl == 1 else
            f", und {zahl} alte Testfälle, die nur das prüften") + (f": {wo}" if wo and not kurz else ""))
    if w["bleibt"] and kurz:
        teile.append(f"{_fuenf(w['bleibt'])} {'bleibt' if len(w['bleibt']) == 1 else 'bleiben'} liegen, siehe Annahmen "
                     "im Plan")
    elif w["bleibt"]:
        teile += [f"{datei} bleibt liegen, obwohl es wegfallen sollte: {warum}" for datei, warum in w["bleibt"].items()]
    return "; ".join(teile)


def ausgelassen_satz(fort, kurz=False):
    """Die alten Testfälle, die der Testschreiber wegließ (fort: je Testdatei ihre Namen; Kit-BL-820)."""
    zahl = sum(map(len, fort.values()))
    return (("1 alter Testfall entfällt" if zahl == 1 else f"{zahl} alte Testfälle entfallen")
            + f", weil es nirgends mehr gibt, was {'er prüfte' if zahl == 1 else 'sie prüften'}: "
            + "; ".join(f"{d} ({len(f) if kurz else ', '.join(f)})" for d, f in fort.items()))


def annahmen(a):
    """Die Zeilen unter Annahmen im Plan: was das Kit löscht und welche alten Fälle entfallen."""
    w, fort = a.get("weg"), a.get("ausgelassen")
    return (f"- {satz(w)} (Kit-BL-813).\n" if w else "") + (
        f"- {ausgelassen_satz(fort)} (Kit-BL-820).\n" if fort else "")


def bewusst(a):
    """Die Zeilen bewusst: für den Fokus, damit ein Angreifer es nicht für einen Fehler hält."""
    w, fort = a.get("weg"), a.get("ausgelassen")
    return ([f"bewusst: {satz(w, kurz=True)}"] if w and w["weg"] else []) + (
        [f"bewusst: {ausgelassen_satz(fort, kurz=True)}"] if fort else [])


def planen(wurzel, a, url, notizen, schnitt, texte):
    """Legt für die Dateien aus schnitt.weg die letzte Stufe an: a["weg"] trägt sie für planer.plan_text, ihre Tests
    liegen unter <planstamm>/stufe-<n>/. Was noch jemand braucht, bleibt liegen. Liefert den Satz für die Ausgabe, leer,
    wenn nichts wegfällt."""
    import planer
    wurzel, nr, bleibt = Path(wurzel), len(schnitt) + 1, {}
    weg = [d for d in getattr(schnitt, "weg", ()) if (wurzel / d).is_file()]
    if not weg:
        return ""
    stufen = planer._stufen(schnitt, texte)
    ganz, neu, tests = nach(wurzel, stufen), {}, None
    while weg and tests is None:
        stand = {d: t for d, t in ganz.items() if d not in weg}
        neu, noch = lader(stand, {d: ganz.get(d, "") for d in weg})
        bleibt.update((d, f"{', '.join(wer)} braucht es noch") for d, wer in noch.items())
        if not noch:
            try:
                tests = _alte_tests(wurzel, a, url, notizen, schnitt, texte, weg, neu, stand)
            except NochGebraucht as grund:
                noch = [d for d in weg if Path(d).name in str(grund) or Path(d).stem in str(grund)] or weg
                bleibt.update(dict.fromkeys(noch, str(grund)))
        weg = [d for d in weg if d not in noch]
    fassungen, faelle = tests or ({}, {})
    a["weg"] = {"nr": nr, "weg": weg, "lader": sorted(neu) if weg else [], "bleibt": bleibt, "faelle": faelle,
                "tests": [d for d, t in fassungen.items() if t is None],
                "bestand": [d for d, t in fassungen.items() if t is not None]}
    if weg:
        alte = {d: (wurzel / d).read_bytes() for d in weg}
        liegt = {planer.abnahme_pfad(a["n"], nr): abnahmetest(a["n"], nr, alte),
                 **{d: t for d, t in fassungen.items() if t is not None}}
        for datei, text in liegt.items():
            ziel = wurzel / a["plan"][:-3] / f"stufe-{nr}" / datei
            ziel.parent.mkdir(parents=True, exist_ok=True)
            ziel.write_text(text, encoding="utf-8", newline="\n")
    kurz = f"{satz(a['weg'], kurz=True)} (Kit-BL-813)"
    print(f"werkbank: plan: {kurz}", file=sys.stderr, flush=True)
    return kurz


def _alte_tests(wurzel, a, url, notizen, schnitt, texte, weg, neu, stand):
    """({Testdatei: neuer Text, None heißt, sie geht mit}, {Testdatei: Zahl der Fälle, die entfallen}), damit alle Tests
    ohne die Dateien weg grün sind. NochGebraucht, wenn das nicht gelingt. neu: der Code ohne die Ladebefehle; stand: der
    Code, der bleibt."""
    import planer
    nr, ordner = len(schnitt) + 1, wurzel / a["plan"][:-3]
    alte = [p.relative_to(wurzel).as_posix() for p in sorted((wurzel / kitpfade.testordner()).rglob("test_*.py"))]
    abnahme = {}  # die neuen Tests dieses Plans, und in dateien die alten, wie seine Stufen sie hinterlassen
    dateien = dict(neu)
    for s in schnitt:
        for liste, ziele in ((abnahme, [planer.abnahme_pfad(a["n"], s["nr"]), *s.get("abnahme_dazu", ())]),
                             (dateien, s.get("bestand", ()))):
            liste.update((d, p.read_text(encoding="utf-8")) for d in ziele
                         if (p := ordner / f"stufe-{s['nr']}" / d).is_file())
    dateien.update(abnahme)
    stufen = [*planer._stufen(schnitt, texte), *(planer.Stufe((d, None, False)) for d in weg)]
    fassungen, faelle = {}, {}

    def fahren():
        """({rote Testdatei: ihre roten Fälle}, die Ausgabe)."""
        tests = sorted({*alte, *abnahme} - {d for d, t in fassungen.items() if t is None})
        gruen, ausgabe = selbstpruefung.tests_gruen(wurzel, stufen, tests, dateien, ganz=True)
        rot = {} if gruen else planer._rote_faelle(ausgabe) or {"": []}
        fremd = [d or "ein Test" for d in rot if d not in alte]
        if fremd:
            raise NochGebraucht(f"ohne es wird {', '.join(fremd)} rot: {planer._rot_kern(ausgabe)[:300]}")
        return rot, ausgabe

    def fassung(datei):
        return dateien.get(datei) or (wurzel / datei).read_text(encoding="utf-8")

    # Lässt sich eine Testdatei nicht laden, zeigt pytest die roten Fälle der anderen erst im nächsten Lauf
    while True:
        rot, ausgabe = fahren()
        fort = {d: n & set(rote) if rote else n for d, rote in rot.items() if (n := nur_davon(fassung(d), weg, stand))}
        fort = {d: n for d, n in fort.items() if n}
        for datei, nur_ in fort.items():
            text = ohne_diese(fassung(datei), nur_, weg)
            faelle[datei], fassungen[datei] = faelle.get(datei, 0) + len(nur_), text if hat_faelle(text) else None
            dateien.update({datei: text} if hat_faelle(text) else {})
        if not fort:
            break
    if not rot:
        return fassungen, faelle
    # Was jetzt noch rot ist, prüft auch etwas, das bleibt: Das passt der Testschreiber an
    text_s = text_der_stufe({"weg": weg, "lader": sorted(neu), "tests": []})
    s = {"nr": nr, "titel": TITEL, "datei": weg[0], "neu": False, "funktionen": [], "inhalt": text_s}
    fort, angepasst = planer.was_fort_ist(wurzel, a, schnitt, texte), {}

    def anpassen(datei, rote):
        alt = fassung(datei)
        rote = planer.rote_oder_alle(rote, alt)
        anfrage = planer.anfrage_bestand(a, [*schnitt, s], [*texte, text_s], s, datei, alt, rote,
                                         planer._zur_datei(ausgabe, datei, rote), fort=fort)
        with planer.openrouter.sitzung(url, wurzel) as sitzung:
            sitzung.modell(planer.MODELL)
            text, falsch = planer.fragen(
                url, anfrage, lambda t: planer.bestand_lesen(t, wurzel, stufen, datei, alt, rote, dateien, fort=fort),
                notizen, f"{a['plan']}#bestand-{nr}")
        if text is None:
            raise NochGebraucht(f"der alte Test {datei} ließ sich nicht anpassen: {'; '.join(falsch)[:300]}")
        angepasst[datei] = (alt, text)
        fassungen[datei] = dateien[datei] = text

    while rot:
        offen = {d: rote for d, rote in rot.items() if d not in angepasst}
        if not offen:
            raise NochGebraucht("ohne es bleiben alte Tests rot, auch angepasst")
        for datei, rote in offen.items():
            anpassen(datei, rote)
        rot, ausgabe = fahren()
    for datei, (alt, text) in angepasst.items():
        planer.ausgelassen(a, datei, alt, text)
    return fassungen, faelle


def nur(wurzel, a, url, notizen, schnitt):
    """Ein Auftrag, der nur etwas wegfallen lässt: der Plan mit dieser einen Stufe. Liefert (Exit-Code, Meldung) wie
    planer._schritte."""
    import planer
    kurz = planen(wurzel, a, url, notizen, schnitt, [])
    weg = a["weg"]["weg"]
    if not weg:
        return 7, f"Kein Plan geschrieben, denn es bleibt nichts zu tun: {satz(a['weg'])} (Kit-BL-813)"
    fokus = [f"naht: {Path(weg[0]).stem}.weg: {', '.join(weg)} gibt es nicht mehr, alles andere läuft wie vorher."]
    with open(Path(wurzel) / a["plan"], "x", encoding="utf-8", newline="\n") as f:
        f.write(planer.plan_text(a, [], [], fokus))
    return 0, (f"Plan geschrieben: {a['plan']}, 1 Stufe. {kurz}.\n"
               f"Nächster Schritt: architekt aushaertung {a['plan']}")
