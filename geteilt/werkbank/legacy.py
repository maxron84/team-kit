"""Das alte Projekt unter legacy/: Das Kit holt daraus das Produkt und das Wissen, und der Berater liest es in
Stücken, die in sein Fenster passen (Skizze H, Welle S120, Kit-BL-763).

DER ANLASS
    Das erste Projekt des local kit mit altem Code (Kit-BL-624), eine Website, die klein und neu werden soll, war selbst
    mit einem frühen Stand des Teams gebaut. Der Owner am 2026-12-30: „Wir brauchen das alte Projekt in einem
    Legacyunterordner des Neuen Projekts.“ Ganz hinüberkopiert waren das 172 Dateien, das Produkt davon 22. Der Owner:
    „Das ist natürlich ein strukturelles Problem. … ODER wir bauen einen Mechanismus der automatisch legacy output
    extrahiert.“ Und dann: „Pläne bspw. des alten Teams wären auch nützlich für den legacy output. Vor allem Backlogs.“
    Auch das Kit merkte von dem Ordner nichts: stand nannte ihn nicht, und der Berater, der nur Zeilen sucht und sechzig
    davon liest, hatte keinen Weg, sich einen Überblick zu verschaffen.

WAS ES TUT, ohne Modell und ohne Netz („Wenn das alles komplett lokal läuft dann ja.“)
    werkbank.py legacy                     der Überblick: jede Seite mit Titel und Überschriften, der Code je Sprache,
                                           was er mit Datenbank und Netz verbindet, Backlog, Auslieferung und Doku
    werkbank.py legacy <Datei> [<Zeile>]   eine Seite als Text, wie der Mensch sie liest, andere Dateien wie sie sind;
                                           höchstens STUECK Zeichen je Aufruf, darunter steht, wie es weitergeht
    werkbank.py legacy backlog [<Zeile>]   die Einträge der alten Backlogs, je eine Zeile, zuerst die nicht erledigten
    werkbank.py legacy BL-31               ein Eintrag ganz
    werkbank.py legacy <Wort>              die Stellen, an denen es steht, jede auf BREIT Zeichen gekürzt
    werkbank.py legacy holen <Ordner>      zeigt, was vom alten Projekt mitkäme; mit --ja kopiert es das hierher und
                                           committet es. Am alten Ort ändert sich nichts

DER SCHNITT (schnitt): Was ist Produkt, was Wissen, was Team?
    Ein Projekt des Kits sagt es selbst: Der Ordner des Produkts steht in team.config, und was vom Kit ist, in
    team/.kit-stand. Ein früheres erkennt es an den Einstiegen des Teams (ralph.sh, harry.sh …); sein Produkt ist der
    Ordner, in dem es startet (index.html, main.py …), und der Mensch kann ihn selbst nennen. Zum Wissen gehören
    Backlog, Pläne, Doku und Changelog, zum Team Skripte, Rollen, Tests und Protokolle; das bleibt draußen. Ein Projekt
    ohne Team kommt ganz mit, ohne Pakete, Caches und Sicherungen. Dateien mit Schlüsseln und Passwörtern nie.

GRENZEN
    Es liest nur und führt nichts aus. Code und Tests des neuen Projekts holen nichts aus legacy/: Der Mensch darf den
    Ordner jederzeit löschen. Suchen von Git zeigen aus legacy/ nur den Namen der Datei (ATTRIBUTE), damit eine Suche
    ohne Ordner das Fenster nicht füllt.
"""
import html.parser
import os
import re
import shutil
import subprocess
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import bausteine
import kitpfade

ORDNER = kitpfade.LEGACY
ATTRIBUTE = ("# Das alte Projekt, nur zum Nachlesen: Git ändert keine Zeilenenden, und git grep und git diff nennen hier\n"
             f"# nur die Datei ({kitpfade.LEGACY_MARKE})\n* binary\n")
EXIT_OK, EXIT_AUFRUF, EXIT_FALSCH = 0, 2, 3
STUECK, BREIT, TREFFER, SEITEN = 6000, 160, 25, 30
GROSS = 20_000_000  # eine größere Datei holt es nicht
LESBAR = 3_000_000  # eine größere durchsucht es nicht
PAKETE = frozenset({".git", ".svn", ".hg", "node_modules", "bower_components", "__pycache__"})
# dazu, was ohne git beim Holen draußen bleibt: Caches, Gebautes und Sicherungen
RESTE = PAKETE | {".pytest_cache", ".venv", "venv", ".cache", ".dart_tool", ".idea", ".vs", "dist", "build", "backup",
                  "backups"}
SPRACHEN = {".py": "Python", ".js": "JavaScript", ".mjs": "JavaScript", ".ts": "TypeScript", ".php": "PHP",
            ".css": "CSS", ".scss": "CSS", ".html": "HTML", ".htm": "HTML", ".sh": "Bash", ".ps1": "PowerShell",
            ".psm1": "PowerShell", ".dart": "Dart", ".sql": "SQL", ".java": "Java", ".cs": "C#", ".rb": "Ruby",
            ".go": "Go", ".c": "C", ".cpp": "C++", ".rs": "Rust", ".vb": "Visual Basic", ".pl": "Perl"}
# Woran ein Projekt des Teams zu erkennen ist, auch eines von vor dem Kit: seine Einstiege in der Wurzel
EINSTIEGE = frozenset({"ralph", "harry", "marv", "frank", "axel", "architekt", "fixphase", "redteam", "halbautomatik",
                       "vollautomatik", "team-lib", "team-status", "team-test", "kit-melden", "team.config"})
SCHALEN = frozenset({".sh", ".ps1", ".psm1", ".cmd"})
WISSEN = frozenset({".md", ".txt", ".rst", ".adoc"})
TEAM_TEXTE = frozenset(f"{name}.md" for name in ("CLAUDE", "AGENTS", "TEAM"))
MASCHINERIE = frozenset({"team", "prompts", "tests", "test", "spec", "notizen", "consultant", "raw"})
# Hier liegt nie das Produkt, auch wenn darin etwas startet
KEIN_PRODUKT = MASCHINERIE | {"plans", "scripts", "wiki", "doku", "docs", "doc", "bin", "tools"}
START = re.compile(r"(?i)^(index\.(html?|php|js|ts)|main\.(py|js|ts|dart|go|rs|java|c|cpp|sh|ps1)|__main__\.py|"
                   r"app\.(py|js|php)|manage\.py|program\.cs)$")
EINTRAG = re.compile(r"^\|\s*[*`]*([A-Z]{1,5}-\d+)[*`]*\s*\|(.*)\|\s*$")
STRICHE = re.compile(r"^\|[\s:|-]+\|\s*$")  # die Zeile unter dem Kopf einer Tabelle
EINGEPLANT = re.compile(r"(?i)ausgehärtet|eingeplant|befördert")  # so steht es dort, solange die Kaskade läuft
ERLEDIGT = re.compile(r"(?i)erledigt|umgesetzt|behoben|geschlossen|verworfen|überholt|\bfertig\b|\bdone\b|✅")
ARTEN = ("offen", "eingeplant", "erledigt")
BILDER = frozenset({".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif", ".svg", ".ico"})
# Namen von Dateien, die Schlüssel oder Passwörter tragen; eine Vorlage (example, beispiel, sample) ist keine
GEHEIM = re.compile(r"(?i)^(\.env(\..+)?|.*\.(pem|key|p12|pfx|jks|keystore|kdbx)|id_(rsa|dsa|ecdsa|ed25519)|\.netrc|"
                    r"\.htpasswd|\.pgpass|wp-config\.php|credentials(\..+)?|.*secrets?\.(json|ya?ml|toml|php|py)|"
                    r"(db|datenbank)[._-]?config\.php)$")
VORLAGE = re.compile(r"(?i)example|beispiel|sample|template|vorlage|\.dist$")
# Ein fester Wert hinter einem Namen wie password; das nennt holen, die Datei kommt trotzdem mit
WERT = re.compile(r"""(?i)\b(pass(word|wort|wd)?|pwd|secret|api[_-]?key|token)['"]?\s*(=>|=|:)\s*"""
                  r"""['"][^'"\s$<{]{6,}['"]""")
VERBINDET = (
    ("Datenbank", re.compile(r"new PDO|mysqli|pg_connect|sqlite3|sqlalchemy|psycopg|CREATE TABLE", re.IGNORECASE)),
    ("Abrufe im Netz", re.compile(r"\bfetch\(|XMLHttpRequest|\$\.(ajax|get|post)\(|curl_init|urllib\.request|"
                                  r"requests\.")),
    ("Post", re.compile(r"\bmail\(|PHPMailer|smtplib|nodemailer")),
    ("Speicher im Browser", re.compile(r"localStorage|sessionStorage|document\.cookie|indexedDB")),
)
AUSLIEFERUNG = re.compile(r"(?i)(deploy|dockerfile|docker-compose|\.htaccess|makefile|(^|/)\.github/workflows/)")
_STILL = frozenset({"script", "style", "noscript", "svg", "template"})
_BLOCK = frozenset({"p", "div", "section", "article", "main", "header", "aside", "ul", "ol", "dl", "table", "form",
                    "figure", "figcaption", "address", "blockquote", "fieldset", "tr", "pre", "hr", "caption", "body"})
_ZONEN = {"nav": "Menü", "footer": "Fuß"}
AUFTRAG = ("Was du jetzt tust: Du liest die Seiten oder Dateien, um die es geht, und siehst im Backlog nach, was offen "
           "blieb. Dann sagst du dem Menschen in höchstens zehn Zeilen, was das alte Projekt zeigt und kann, und "
           "stellst eine Frage: was bleibt, was wegfällt, was neu dazukommt; A ist dein Vorschlag. Texte, die bleiben, "
           "kommen wörtlich in den Auftrag. Namen, Kunden, Referenzen, Zitate und Zahlen stehen hier oder kommen von "
           f"ihm; du erfindest keine. Code und Tests des neuen Programms nehmen nichts aus {ORDNER}/.")


class LegacyFalsch(Exception):
    """Es gibt kein altes Projekt, schon eins, oder den Ordner nicht (Exit 3)."""


@dataclass
class Schnitt:
    """Was vom alten Projekt mitkommt und was nicht, je als Pfade relativ zu seinem Ordner."""
    team: bool = False
    ordner: list = field(default_factory=list)  # die Ordner des Produkts; leer: das ganze Projekt
    produkt: list = field(default_factory=list)
    wissen: list = field(default_factory=list)
    weg: list = field(default_factory=list)  # vom Team
    geheim: list = field(default_factory=list)
    gross: list = field(default_factory=list)


# --- Was da ist -------------------------------------------------------------------------------------------------------

def dateien(wurzel):
    """Die Dateien unter legacy/, relativ zur Wurzel mit /, ohne die eigene .gitattributes; leer ohne den Ordner."""
    basis = Path(wurzel) / ORDNER
    if not basis.is_dir():
        return []
    gefunden = []
    for ort, ordner, namen in os.walk(basis):
        ordner[:] = sorted(o for o in ordner if o not in PAKETE)
        gefunden += [(Path(ort) / n).relative_to(wurzel).as_posix() for n in sorted(namen)]
    return [p for p in gefunden if p != f"{ORDNER}/.gitattributes"]


def _lesen(pfad):
    """Der Text der Datei; None, wenn sie keiner ist."""
    try:
        roh = Path(pfad).read_bytes()
    except OSError:
        return None
    if b"\0" in roh[:8000]:
        return None
    try:
        return roh.decode("utf-8-sig").replace("\r\n", "\n")
    except UnicodeDecodeError:  # alte Seiten sind oft noch in Latin-1 geschrieben
        return roh.decode("cp1252", errors="replace").replace("\r\n", "\n")


def _groesse(bytes_):
    for einheit, wert in (("MB", 1_000_000), ("kB", 1000)):
        if bytes_ >= wert:
            return f"{bytes_ / wert:.1f} {einheit}".replace(".", ",").replace(",0 ", " ")
    return f"{bytes_} Bytes"


# --- Eine Seite als Text ----------------------------------------------------------------------------------------------

class _Seite(html.parser.HTMLParser):
    """Eine Seite, wie der Mensch sie liest: Zeilen mit Überschriften (#), Listen (-) und Tabellen (|), ein Link mit
    seinem Ziel dahinter. Menü und Fuß stehen je in einer Zeile am Ende."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.titel, self.beschreibung, self.zeilen = "", "", []
        self.skripte, self.zonen, self.formulare = [], {}, 0
        self._puffer, self._davor, self._still, self._zone, self._ziel, self._im_titel = [], "", 0, [], None, False

    def _fertig(self, davor=""):
        text = re.sub(r"\s+([.,;:!?])", r"\1", " ".join("".join(self._puffer).split())).removesuffix(" ·")
        if text and self._zone:
            self.zonen.setdefault(self._zone[-1], []).append(text)
        elif text:
            self.zeilen.append(self._davor + text)
        self._puffer, self._davor = [], davor

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if tag == "script" and a.get("src"):
            self.skripte.append(a["src"])
        if tag == "meta" and a.get("name", "").lower() == "description":
            self.beschreibung = " ".join(a.get("content", "").split())
        self._im_titel = tag == "title" and not self._still
        if tag in _STILL:
            self._still += 1
        if self._still:
            return
        if tag in _ZONEN:
            self._fertig()
            self._zone.append(_ZONEN[tag])
        elif re.fullmatch(r"h[1-6]", tag):
            self._fertig("#" * int(tag[1]) + " ")
        elif tag == "li":
            self._fertig("" if self._zone else "- ")
        elif tag in ("dt", "br") or tag in _BLOCK:
            self._fertig()
        elif tag in ("td", "th") and "".join(self._puffer).strip():
            self._puffer.append(" | ")
        elif tag == "a":
            self._ziel = (a.get("href", ""), len(self._puffer))
        elif tag == "img":
            self._puffer.append(f" [Bild: {a.get('alt') or 'ohne Beschreibung'}, {a.get('src', '')[:80]}] ")
        elif tag == "button":
            self._puffer.append(" [Knopf: ")
        elif tag in ("input", "select", "textarea") and a.get("type") != "hidden":
            self._puffer.append(f" [Feld: {a.get('name') or a.get('id') or tag}] ")
        if tag == "form":
            self.formulare += 1

    def handle_endtag(self, tag):
        self._im_titel = False
        if tag in _STILL:
            self._still = max(0, self._still - 1)
        if self._still:
            return
        if tag in _ZONEN:
            self._fertig()
            if self._zone:
                self._zone.pop()
        elif tag == "dt" and "".join(self._puffer).strip():
            self._puffer.append(": ")
        elif tag == "button":
            self._puffer.append("] ")
        elif tag == "a" and self._ziel:
            ziel, ab = self._ziel
            text = "".join(self._puffer[ab:]).strip()
            kurz = re.sub(r"^(mailto:|tel:|https?://)", "", ziel)
            if ziel and not ziel.startswith("#") and text and text not in kurz:
                self._puffer.append(f" ({ziel})")
            if self._zone:  # im Menü stehen Links oft ohne Zwischenraum hintereinander
                self._puffer.append(" · ")
            self._ziel = None
        elif tag in ("li", "dd") or tag in _BLOCK or re.fullmatch(r"h[1-6]", tag):
            self._fertig()

    def handle_data(self, data):
        if self._im_titel:
            self.titel = " ".join((self.titel + data).split())
        elif not self._still:
            self._puffer.append(data)


def seite(text):
    """Die Seite text als _Seite; Stücke in PHP darin fallen weg."""
    leser = _Seite()
    leser.feed(re.sub(r"<\?(?:php\b|=).*?(?:\?>|\Z)", "", text, flags=re.DOTALL))
    leser.close()
    leser._fertig()
    return leser


def ist_seite(name, text):
    return name.lower().endswith((".html", ".htm")) or (name.lower().endswith(".php") and bool(
        re.search(r"<(!doctype html|html|body|main|h1)\b", text, re.IGNORECASE)))


# --- Was der Berater sieht --------------------------------------------------------------------------------------------

def ueberblick(wurzel):
    """Der Überblick über legacy/ als Text."""
    alle = dateien(wurzel)
    if not alle:
        raise LegacyFalsch(f"unter {ORDNER}/ liegt kein altes Projekt. Nennt der Mensch seinen Ordner, zeigt "
                           f"werkbank.py {ORDNER} holen <Ordner>, was mitkäme")
    groessen = {p: (Path(wurzel) / p).stat().st_size for p in alle}
    texte = {p: _lesen(Path(wurzel) / p) for p in alle if groessen[p] <= LESBAR}
    zeilen = [f"Das alte Projekt unter {ORDNER}/, nur zum Nachlesen: {len(alle)} Dateien, "
              f"{_groesse(sum(groessen.values()))}."]
    seiten = [p for p in alle if texte.get(p) and ist_seite(p, texte[p])]
    seiten.sort(key=lambda p: (p.count("/"), not Path(p).stem == "index", p))
    if seiten:
        zeilen += ["", f"Seiten ({len(seiten)}):"]
        for p in seiten[:SEITEN]:
            s = seite(texte[p])
            koepfe = [z.lstrip("# ") for z in s.zeilen if z.startswith("#")]
            teile = [f"„{s.titel or 'ohne Titel'}“, {len(' '.join(s.zeilen))} Zeichen Text"]
            if koepfe:
                teile.append(", ".join(k[:40] for k in koepfe[:7]) + (" …" if len(koepfe) > 7 else ""))
            if s.formulare:
                teile.append("1 Formular" if s.formulare == 1 else f"{s.formulare} Formulare")
            zeilen.append(f"- {p}: {'; '.join(teile)}")
        if len(seiten) > SEITEN:
            zeilen.append(f"- … und {len(seiten) - SEITEN} weitere")
    zahl, masse = Counter(), Counter()
    for p in alle:
        art = SPRACHEN.get(Path(p).suffix.lower(), "Bilder" if Path(p).suffix.lower() in BILDER else "")
        if art and p not in seiten:
            zahl[art] += 1
            masse[art] += groessen[p]
    if zahl:
        zeilen += ["", "Außerdem: " + ", ".join(f"{a} ({n} {'Datei' if n == 1 else 'Dateien'}, {_groesse(masse[a])})"
                                               for a, n in zahl.most_common())]
    code = {p: t for p, t in texte.items() if t and Path(p).suffix.lower() in SPRACHEN and not _ist_test(p)}
    alt = eintraege(wurzel)
    if alt:
        zeilen.append(f"Backlog, {_je_art(alt)}. Lesen: werkbank.py {ORDNER} backlog")
    for was, muster in VERBINDET:
        treffer = [p for p, t in code.items() if muster.search(t)]
        if treffer:
            zeilen.append(f"{was}: {_liste(treffer)}")
    for was, treffer in (("Auslieferung", [p for p in alle if AUSLIEFERUNG.search(p) and not _ist_test(p)]),
                         ("Pläne und Doku", sorted((p for p in alle if Path(p).suffix.lower() in WISSEN
                                                    and Path(p).name.lower() != "robots.txt"),
                                                   key=lambda p: (p.count("/"), p)))):
        if treffer:
            zeilen.append(f"{was}: {_liste(treffer)}")
    return "\n".join([*zeilen, "", f"Weiterlesen: werkbank.py {ORDNER} <Datei> zeigt ihren Text, werkbank.py {ORDNER} "
                      "<Wort> die Stellen, an denen es steht.", AUFTRAG])


def _ist_test(pfad):
    return bool(re.search(r"(^|/)(tests?|spec)/|(^|/)test_|[._-](test|spec)\.", pfad))


def _liste(pfade, hoechstens=5):
    rest = len(pfade) - hoechstens
    return ", ".join(pfade[:hoechstens]) + (f" und {rest} weitere" if rest > 0 else "")


def _finde(wurzel, name):
    """Die Datei name unter legacy/, mit oder ohne den Ordner davor; None, wenn es sie nicht gibt oder sie draußen
    läge."""
    basis = (Path(wurzel) / ORDNER).resolve()
    roh = name.replace("\\", "/").removeprefix("./").removeprefix(f"{ORDNER}/")
    pfad = (basis / roh).resolve()
    if roh and pfad.is_file() and pfad.is_relative_to(basis):
        return pfad
    gleich = [p for p in dateien(wurzel) if p.endswith("/" + roh)] if roh else []
    return Path(wurzel) / gleich[0] if len(gleich) == 1 else None


def zeige(wurzel, pfad, ab=1):
    """Der Text der Datei ab der Zeile ab, höchstens STUECK Zeichen."""
    name = Path(pfad).resolve().relative_to(Path(wurzel).resolve()).as_posix()
    text = _lesen(pfad)
    if text is None:
        return f"{name}: keine Textdatei, {_groesse(Path(pfad).stat().st_size)}"
    kopf = name
    if ist_seite(name, text):
        s = seite(text)
        kopf = f"{name} — „{s.titel or 'ohne Titel'}“, so liest sie der Mensch"
        if ab <= 1:
            kopf += "".join(f"\n{was}: {wert}" for was, wert in (("Beschreibung", s.beschreibung),
                                                                 ("Skripte", ", ".join(s.skripte))) if wert)
        zeilen = s.zeilen + [f"{zone}: {' · '.join(teile)}" for zone, teile in s.zonen.items()]
    else:
        # In Plänen und Doku steht oft ein ganzer Absatz in einer Zeile; in Code und Daten sagt so eine Zeile nichts
        breit = STUECK if Path(name).suffix.lower() in WISSEN else BREIT
        zeilen = [z if len(z) <= breit else f"{z[:breit]} … ({len(z)} Zeichen)" for z in text.rstrip("\n").split("\n")]
    return _stueck(kopf, zeilen, ab, name)


def _stueck(kopf, zeilen, ab, angabe):
    """Die zeilen ab der Zeile ab unter dem kopf, höchstens STUECK Zeichen; am Ende der Befehl für die nächsten."""
    ab = max(1, ab)
    if ab > len(zeilen):
        return f"{kopf}\n(hat nur {len(zeilen)} Zeilen)"
    aus, laenge, n = [], 0, ab - 1
    while n < len(zeilen) and (not aus or laenge + len(zeilen[n]) <= STUECK):
        aus.append(zeilen[n])
        laenge += len(zeilen[n]) + 1
        n += 1
    ende = (f"\n\n(Zeile {ab} bis {n} von {len(zeilen)}; weiter: werkbank.py {ORDNER} {angabe} {n + 1})"
            if n < len(zeilen) else "")
    return f"{kopf}\n\n" + "\n".join(aus) + ende


# --- Die alten Backlogs -----------------------------------------------------------------------------------------------

def _glatt(text):
    """Eine Zelle ohne Markdown: ohne Sterne und Backticks, ein Link nur mit seinem Text."""
    return " ".join(re.sub(r"[*`]", "", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)).replace("\\|", "|").split())


def eintraege(wurzel):
    """Die Einträge der Backlogs unter legacy/, eine Tabelle mit Nummer vorn und Stand hinten oder eine Liste zum
    Abhaken: je {datei, nummer, text, art, zellen}. Zuerst das Offene, dann, was in eine Kaskade kam, dann das
    Erledigte, darin zuerst, was eine Datei des Produkts nennt."""
    alle = dateien(wurzel)
    produkt = {p.split("/")[1] for p in alle if p.count("/") > 1 and Path(p).suffix.lower() not in WISSEN}
    gefunden = []
    for p in alle:
        if not (Path(p).name.lower().startswith("backlog") and p.lower().endswith(".md")):
            continue
        spalten = 0
        for nr, zeile in enumerate((_lesen(Path(wurzel) / p) or "").split("\n"), 1):
            if STRICHE.match(zeile):
                spalten = zeile.count("|") - 2  # ohne die Nummer
            m = EINTRAG.match(zeile)
            haken = re.match(r"\s*[-*] \[([ xX])\]\s+(.+)", zeile)
            if m:
                zellen = [_glatt(z) for z in re.split(r"(?<!\\)\|", m.group(2))]
                hinten = [zellen[-1]] if len(zellen) > 1 else []
                if 1 < spalten < len(zellen):  # ein | im Text teilt eine Zelle; dann zählt auch alles ab der letzten
                    zellen[spalten - 1:] = [" | ".join(zellen[spalten - 1:])]
                    hinten.append(zellen[-1])
                art = next((a for stand in hinten for a, muster in (("erledigt", ERLEDIGT), ("eingeplant", EINGEPLANT))
                            if muster.search(stand[:160])), "offen")
                gefunden.append({"datei": p, "nummer": m.group(1), "text": zellen[0], "art": art, "zellen": zellen})
            elif haken:
                gefunden.append({"datei": p, "nummer": f"Zeile {nr}", "text": _glatt(haken.group(2)),
                                 "art": "offen" if haken.group(1) == " " else "erledigt",
                                 "zellen": [_glatt(haken.group(2))]})
    return sorted(gefunden, key=lambda e: (ARTEN.index(e["art"]), not any(f"{o}/" in e["text"][:400] for o in produkt)))


def _je_art(alle):
    """Etwa „4 Einträge: 2 offen, 2 erledigt“."""
    zahl = Counter(e["art"] for e in alle)
    return (f"{len(alle)} {'Eintrag' if len(alle) == 1 else 'Einträge'}: "
            + ", ".join(f"{zahl[a]} {a}" for a in ARTEN if zahl[a]))


def backlog(wurzel, ab=1):
    """Die Einträge der alten Backlogs, je eine Zeile."""
    alle = eintraege(wurzel)
    if not alle:
        return f"Unter {ORDNER}/ liegt kein Backlog mit Einträgen."
    zeilen = [f"{e['nummer']} [{e['art']}] {e['text'][:110]}" + ("…" if len(e["text"]) > 110 else "") for e in alle]
    return _stueck(f"Der alte Backlog, {_je_art(alle)}. Einen Eintrag ganz, mit seinem Stand: werkbank.py {ORDNER} "
                   f"{alle[0]['nummer']}", zeilen, ab, "backlog")


def eintrag(wurzel, nummer):
    """Ein Eintrag der alten Backlogs ganz, höchstens STUECK Zeichen; leer, wenn es ihn nicht gibt."""
    teile = [f"{e['nummer']} aus {e['datei']}\n\n" + "\n\n".join(z for z in e["zellen"] if z) for e in eintraege(wurzel)
             if e["nummer"].lower() == nummer.lower()]
    text = "\n\n".join(teile)
    return text if len(text) <= STUECK else text[:STUECK] + " … (gekürzt)"


def suche(wurzel, wort):
    """Die Stellen in legacy/, an denen wort steht, groß oder klein; jede in einer Zeile."""
    stellen, je_datei = [], Counter()
    for p in dateien(wurzel):
        pfad = Path(wurzel) / p
        text = _lesen(pfad) if pfad.stat().st_size <= LESBAR else None
        for nr, zeile in enumerate((text or "").split("\n"), 1):
            wo = zeile.lower().find(wort.lower())
            if wo < 0:
                continue
            je_datei[p] += 1
            if len(stellen) < TREFFER and je_datei[p] <= 5:
                stueck = " ".join(zeile[max(0, wo - 60):wo + BREIT - 60].split())
                stellen.append(f"{p}:{nr}: {stueck}")
    so_heissen = [p for p in dateien(wurzel) if wort.lower() in p[len(ORDNER):].lower()]
    kopf = f"So heißen: {_liste(so_heissen)}\n" if so_heissen else ""
    if not stellen:
        return f"{kopf}„{wort}“ steht nirgends unter {ORDNER}/" + ("." if kopf else ", und so heißt dort keine Datei.")
    rest = sum(je_datei.values()) - len(stellen)
    if rest:
        stellen.append(f"… und {rest} weitere Stellen, zusammen in {len(je_datei)} Dateien")
    return kopf + "\n".join(stellen)


def satz(wurzel):
    """Der Hinweis für stand, solange noch keine Kaskade begonnen hat; leer ohne altes Projekt."""
    zahl = len(dateien(wurzel))
    return (f"Unter {ORDNER}/ liegt das alte Projekt ({zahl} {'Datei' if zahl == 1 else 'Dateien'}), nur zum "
            f"Nachlesen. Vor dem Auftrag fährst du werkbank.py {ORDNER}: Es zeigt dir, was darin ist und was du damit "
            "tust (Kit-BL-763)." if zahl else "")


# --- Hineinholen ------------------------------------------------------------------------------------------------------

def _quelle(ordner):
    """Die Dateien des alten Projekts, relativ zu ordner: was git dort kennt oder kennen würde, sonst alle außer
    RESTE."""
    lauf = subprocess.run(["git", "-C", str(ordner), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                          capture_output=True)
    if lauf.returncode == 0 and lauf.stdout:
        namen = lauf.stdout.decode("utf-8", errors="surrogateescape").split("\0")
        return sorted({n for n in namen if n and not PAKETE.intersection(Path(n).parts[:-1])
                       and Path(n).name != ".gitattributes"})  # sie gälten sonst auch hier, etwa für git lfs
    gefunden = []
    for ort, unter, namen in os.walk(ordner):
        unter[:] = [u for u in unter if u not in RESTE]
        gefunden += [(Path(ort) / n).relative_to(ordner).as_posix() for n in namen if n != ".gitattributes"]
    return sorted(gefunden)


def _aus_der_konfiguration(quelle):
    """Die Ordner des Produkts, wie sie in team.config stehen (Produktivcode und weiterer Code); leer ohne."""
    for datei, form in (("team.config.sh", r"%s:-([^}\"]*)\}"), ("team.config.ps1", r"Team-Wert\s+'%s'\s+'([^']*)'")):
        text = _lesen(quelle / datei)
        if text:
            werte = [re.search(form % name, text) for name in ("TEAM_PRODUKTIVCODE", "TEAM_WEITERER_CODE")]
            return [w.strip("/") for m in werte if m for w in m.group(1).split() if w.strip("/")]
    return []


def _wo_es_startet(namen):
    """Die Ordner, in denen das Produkt eines früheren Projekts des Teams liegt: wo es startet. Startet es in der
    Wurzel, gehört jeder Ordner mit Code dazu, und „.“ steht für die Dateien der Wurzel."""
    oben = {n.split("/")[0] for n in namen if "/" in n} - KEIN_PRODUKT
    if any(START.match(n) for n in namen):
        return [".", *sorted(o for o in oben if any(n.startswith(o + "/") and Path(n).suffix.lower() in SPRACHEN
                                                    for n in namen))]
    return sorted(o for o in oben if any(n.startswith(o + "/") and START.match(Path(n).name) for n in namen))


def schnitt(quelle, ordner=()):
    """Der Schnitt durch das alte Projekt unter quelle: Produkt, Wissen, Team. ordner nennt die Ordner des Produkts
    selbst; ohne findet er sie. LegacyFalsch, wenn er sie nicht findet."""
    quelle = Path(quelle)
    s, namen = Schnitt(), []
    for name in _quelle(quelle):
        pfad = quelle / name
        if pfad.is_symlink() or not pfad.is_file():
            continue
        if GEHEIM.match(pfad.name) and not VORLAGE.search(pfad.name):
            s.geheim.append(name)
        elif pfad.stat().st_size > GROSS:
            s.gross.append(name)
        else:
            namen.append(name)
    stand = _lesen(quelle / "team/.kit-stand") or ""
    vom_kit = {z.split("  ", 1)[1].strip() for z in stand.split("\n") if not z.startswith("#") and "  " in z}
    s.team = bool(vom_kit) or sum("/" not in n and _einstieg(n) for n in namen) >= 3
    s.ordner = [o.replace("\\", "/").removeprefix("./").strip("/") or "." for o in ordner]
    if not s.ordner and s.team:
        s.ordner = _aus_der_konfiguration(quelle) or _wo_es_startet(namen)
        if not s.ordner:
            raise LegacyFalsch(f"in {quelle} ist nicht zu erkennen, welcher Ordner das Produkt ist. Frag den Menschen "
                               f"und nenn ihn dahinter: werkbank.py {ORDNER} holen \"{quelle}\" <Ordner des Produkts>")
    for name in namen:
        oben = name.split("/")[0]
        if not s.ordner or (name not in vom_kit and any(_gehoert(name, o) for o in s.ordner)):
            s.produkt.append(name)
        elif (Path(name).suffix.lower() in WISSEN and name not in vom_kit and oben not in MASCHINERIE
              and not oben.startswith(".") and name not in TEAM_TEXTE):
            s.wissen.append(name)
        else:
            s.weg.append(name)
    fehlt = [o for o in s.ordner if not any(_gehoert(n, o) for n in s.produkt)]
    if not s.produkt or (ordner and fehlt):
        raise LegacyFalsch(f"in {quelle} liegt keine Datei unter {' und '.join(fehlt) or 'dem genannten Ordner'}")
    return s


def _einstieg(name):
    return Path(name).suffix in SCHALEN and Path(name).stem in EINSTIEGE


def _gehoert(name, ordner):
    """Ob die Datei zum Produkt in ordner gehört. „.“ sind die Dateien der Wurzel ohne Einstiege, Texte und solche mit
    Punkt davor."""
    if ordner != ".":
        return name == ordner or name.startswith(ordner + "/")
    return not ("/" in name or name.startswith(".") or name == "werkbank.toml" or _einstieg(name)
                or Path(name).suffix.lower() in WISSEN)


def _summe(quelle, namen):
    return (f"{len(namen)} {'Datei' if len(namen) == 1 else 'Dateien'}, "
            f"{_groesse(sum((Path(quelle) / n).stat().st_size for n in namen))}")


def vorschau(quelle, s, genannt=()):
    """Was mitkäme und was nicht, und wie es weitergeht; geholt ist noch nichts."""
    wo = " und ".join("die Dateien der Wurzel" if o == "." else o + "/" for o in s.ordner)
    zeilen = [f"Das alte Projekt: {quelle}" + (", gebaut mit dem Team" if s.team else ""),
              f"- Das Produkt kommt mit: {wo + ', ' if wo else ''}{_summe(quelle, s.produkt)}"]
    if s.wissen:
        zeilen.append(f"- Backlog, Pläne und Doku kommen mit: {_summe(quelle, s.wissen)}")
    if s.weg:
        zeilen.append(f"- Draußen bleibt, was das Team zum Arbeiten brauchte (Skripte, Rollen, Tests, Protokolle): "
                      f"{_summe(quelle, s.weg)}")
    if s.geheim:
        zeilen.append(f"- Draußen bleibt, was Schlüssel oder Passwörter trägt: {_liste(s.geheim)}")
    if s.gross:
        zeilen.append(f"- Draußen bleibt, was größer ist als {_groesse(GROSS)}: {_liste(s.gross)}")
    # Welle S121 (Kit-BL-768): Hier stand „A — so holen“ und darunter der Befehl, ohne ein Wort, wer ihn fährt. Der Berater
    # gab ihn weiter, und der Mensch las: Er holt es selbst, aber ich soll etwas im Terminal ausführen
    befehl = " ".join([f"{kitpfade.PYTHON} team/werkbank/werkbank.py {ORDNER} holen", f'"{quelle}"', *genannt])
    return "\n".join([*zeilen, "", "Geholt ist noch nichts, und am alten Ort ändert sich nie etwas. Sag dem Menschen, was "
                      "mitkommt und was nicht, und frag ihn, wörtlich:",
                      "**A** — so holen (empfohlen). Ich mache das, du tippst nichts.",
                      "**B** — andere Ordner. Schreib mir, welche.", "",
                      "Den Befehl zeigst du ihm nicht. Auf B nennst du seine Ordner hinter dem alten Projekt, ohne --ja.",
                      f"Auf A fährst du selbst: {befehl} --ja"])


def holen(wurzel, ordner, genannt=(), ja=False):
    """Zeigt den Schnitt durch das alte Projekt unter ordner; mit ja kopiert es ihn nach legacy/ und committet."""
    wurzel, quelle = Path(wurzel).resolve(), Path(ordner).expanduser().resolve()
    ziel = wurzel / ORDNER
    if not quelle.is_dir():
        raise LegacyFalsch(f"den Ordner {ordner} gibt es nicht")
    if wurzel.is_relative_to(quelle) or quelle.is_relative_to(wurzel):
        raise LegacyFalsch(f"{ordner} und dieses Projekt liegen ineinander; nenn den Ordner des alten Projekts")
    if ziel.exists() and not (ziel.is_dir() and not any(ziel.iterdir())):
        raise LegacyFalsch(f"unter {ORDNER}/ liegt schon etwas; daran ändert sich nichts")
    s = schnitt(quelle, genannt)
    if not ja:
        return vorschau(quelle, s, genannt)
    if not bausteine.ist_wurzel(wurzel):
        raise LegacyFalsch(f"{wurzel} ist nicht die Wurzel eines Projekts mit Git")
    if bausteine.git(wurzel, "status", "--porcelain", "--untracked-files=no").strip():
        raise LegacyFalsch("hier ist noch etwas nicht committet; committe das zuerst")
    werte = []
    try:
        for name in s.produkt + s.wissen:
            neu = ziel / name
            neu.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(quelle / name, neu)
            if neu.stat().st_size <= 200_000 and WERT.search(_lesen(neu) or ""):
                werte.append(name)
        (ziel / ".gitattributes").write_text(ATTRIBUTE, encoding="utf-8", newline="\n")
        # -f: Was die Regeln des neuen Projekts ignorieren (etwa *.log), gehört hier zum alten
        bausteine.git(wurzel, "add", "-f", "--", ORDNER)
        bausteine.git(wurzel, "commit", "-q", "-m", f"chore: Das alte Projekt liegt unter {ORDNER}/, nur zum Nachlesen",
                      "--", ORDNER)
    except (OSError, bausteine.BausteinFehler) as fehler:
        shutil.rmtree(ziel, ignore_errors=True)  # der Ordner war leer oder fehlte, alles darin ist von eben
        subprocess.run(["git", "-C", str(wurzel), "rm", "-r", "-q", "--cached", "--ignore-unmatch", "--", ORDNER],
                       capture_output=True)
        raise LegacyFalsch(f"das Holen scheiterte, unter {ORDNER}/ liegt nichts: {fehler}") from fehler
    zeilen = [f"Das alte Projekt liegt jetzt unter {ORDNER}/ und ist committet: das Produkt "
              f"({_summe(quelle, s.produkt)})"
              + (f", dazu Backlog, Pläne und Doku ({_summe(quelle, s.wissen)})" if s.wissen else "")
              + ". Am alten Ort hat sich nichts geändert."]
    if werte:
        zeilen.append(f"Sieh hier nach, bevor du etwas davon veröffentlichst, es könnte ein Passwort darin stehen: "
                      f"{_liste(werte)}")
    return "\n".join([*zeilen, f"Als Nächstes: werkbank.py {ORDNER} zeigt dem Berater, was darin ist."])


def main(werte, wurzel, ja=False):
    """Das Verb legacy."""
    wurzel, werte = Path(wurzel), list(werte)
    zeile = int(werte[-1]) if len(werte) == 2 and werte[1].isdigit() else 1
    try:
        if werte[:1] == ["holen"]:
            if len(werte) < 2:
                print(f"werkbank.py {ORDNER} holen <Ordner>: der Ordner des alten Projekts fehlt")
                return EXIT_AUFRUF
            print(holen(wurzel, werte[1], werte[2:], ja))
        elif not werte or not dateien(wurzel):
            print(ueberblick(wurzel))
        elif werte[0] == "backlog":
            print(backlog(wurzel, zeile))
        else:
            pfad = _finde(wurzel, werte[0])
            print(zeige(wurzel, pfad, zeile) if pfad else eintrag(wurzel, werte[0]) or suche(wurzel, " ".join(werte)))
    except LegacyFalsch as fehler:
        print(f"{ORDNER}: {fehler}.")
        return EXIT_FALSCH
    return EXIT_OK
