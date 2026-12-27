"""Welle S90 (Kit-BL-626): Eine geänderte Tabelle kommt auch in einer Datenbank an, die es schon gibt.

DER ANLASS (2026-12-27, Probe zu Welle S89)
    CREATE TABLE IF NOT EXISTS legt eine Tabelle an, die fehlt; eine, die es gibt, ändert es nicht. Jeder Test beginnt
    mit einer leeren Datenbank, die des Menschen steht seit der Kaskade, die sie anlegte. Bekommt die Tabelle in einer
    späteren Kaskade eine Spalte, sind darum alle Tests grün, und beim Menschen endet jede Seite, die sie liest, mit
    „Unknown column“.

WAS DER OWNER SAGTE (2026-12-27)
    „Ohne weitere Nachfrage einschließlich update alles abarbeiten, so dass ich dann sofort im Projekt weitermachen
    kann.“ Davor stand auf der Liste: Eine spätere Spalte erreicht auch die vorhandene Datenbank, ohne Daten zu
    verlieren, und das Kit prüft es selbst.

WAS DAS MODUL TUT, ohne Modell, nie an der Datenbank des Menschen
    Es holt die früheren Fassungen der Datei mit den Tabellen aus git und legt mit jeder eine Datenbank auf dem Server
    zum Wegwerfen an (php/phpbruecke.py), mit einer Zeile je Tabelle. Darüber läuft der Code von heute, wie beim
    nächsten Aufruf der Seite des Menschen. Danach muss sie zu allem passen, was der Code in einer leeren Datenbank
    anlegt: die Spalten mit Typ und NULL, die eindeutigen und die fremden Schlüssel, und die alten Werte stehen noch
    da. pruefe liefert je Unterschied einen Satz mit dem SQL, das ihn behebt. plan prüft so jede Vorlage, bau jeden
    Versuch, also auch jeden Fix von Frank.

GRENZEN
    Nur Projekte in PHP mit den Tabellen im Code (Karte datenbank). Ohne php oder MariaDB prüft es nichts und sagt es im
    Log. Geht die Prüfung selbst schief, hält sie niemanden auf.
"""
import importlib.util
import re
import shutil
import sys
from pathlib import Path

import bausteine
import kitpfade
import phpteile
import selbstpruefung

HOECHSTENS = 6  # so viele frühere Fassungen, die neuesten zuerst
ANLEGEN = "schema_anlegen"  # die Funktion nach der Karte datenbank
VERBINDUNG = ("daten/verbindung.php", "verbindung")  # nach der Karte geruest: verbindung() ruft schema_anlegen
_SQL = re.compile(r"\b(?:create|alter|rename)\s+table\b", re.IGNORECASE)
_NUR_PDO = r"function\s+&?\s*{name}\s*\(\s*\\?PDO\s+\$\w+\s*,?\s*\)"
_GANZ = {"tinyint": 1, "smallint": 2, "mediumint": 3, "int": 4, "bigint": 8}
_LANG = {"tinytext": 255, "text": 65535, "mediumtext": 16777215, "longtext": 4294967295}
_BRUECKE = []


def _log(text):
    print(f"werkbank: tabellen: {text}", file=sys.stderr, flush=True)


# --- Die Brücke zu PHP, wie sie die Tests des Projekts nehmen --------------------------------------------------------

def bruecke(ort):
    """Die Brücke zu PHP aus php/, mit ort als Wurzel des Projekts: eine eigene Fassung des Moduls, damit sie nie die
    der Tests ist. Ihr Server von MariaDB läuft bis zum Ende des Laufs."""
    if not _BRUECKE:
        pfad = Path(__file__).resolve().parent / "php" / "phpbruecke.py"
        spec = importlib.util.spec_from_file_location("werkbank_phpbruecke", pfad)
        modul = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = modul
        spec.loader.exec_module(modul)
        _BRUECKE.append(modul)
    _BRUECKE[0].WURZEL = Path(ort).resolve()
    return _BRUECKE[0]


def fehlt():
    """Was für einen Lauf mit PHP und MariaDB fehlt, sonst leer."""
    b = bruecke(Path.cwd())
    if not shutil.which("php"):
        return "php fehlt"
    if not b._programm("mariadb-install-db", "mysql_install_db") or not b._programm("mariadbd", "mysqld"):
        return "MariaDB fehlt"
    return ""


# --- Wer die Tabellen anlegt -----------------------------------------------------------------------------------------

def anleger(text):
    """Die Funktionen in text, die Tabellen anlegen: nur ein Parameter PDO, und im Rumpf CREATE, ALTER oder RENAME
    TABLE oder der Name ANLEGEN; leer, wenn die Datei sich nicht zerlegen lässt."""
    try:
        teile = [t for t in phpteile.teile(text) if t.art == "funktion"]
    except phpteile.TeilFalsch:
        return []
    namen = []
    for t in teile:
        rumpf = "\n".join(t.zeilen)
        if re.search(_NUR_PDO.format(name=re.escape(t.name)), rumpf) and (t.name == ANLEGEN or _SQL.search(rumpf)):
            namen.append(t.name)
    return [ANLEGEN] if ANLEGEN in namen else namen


def _wege(ort):
    """Die Wege zu den Tabellen im Projekt unter ort, je (Datei, Funktion, mit PDO): zuerst verbindung(), wie es die
    Seiten tun, dann die Funktionen aus anleger, die Datei schema.php zuerst."""
    src = Path(ort) / kitpfade.produktivcode()
    wege_ = []
    datei = src / VERBINDUNG[0]
    if datei.is_file() and re.search(rf"function\s+{VERBINDUNG[1]}\s*\(\s*\)", _lesen(datei)):
        wege_.append([(datei.relative_to(ort).as_posix(), VERBINDUNG[1], False)])
    direkt = []
    for p in sorted(src.rglob("*.php"), key=lambda p: (p.name != "schema.php", p.as_posix())):
        text = _lesen(p)
        if "PDO" in text and (_SQL.search(text) or ANLEGEN in text):
            direkt += [(p.relative_to(ort).as_posix(), name, True) for name in anleger(text)]
    schema = [w for w in direkt if w[1] == ANLEGEN]
    return wege_ + ([schema or direkt] if direkt else [])


def _lesen(pfad):
    try:
        return pfad.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def weg(b, ort, db):
    """Legt die Tabellen des Projekts unter ort in der leeren Datenbank db an und liefert den Weg, auf dem es gelang
    (_wege); None, wenn keiner welche anlegt. Scheitert der Code darin, geht sein Fehler weiter."""
    fehler = None
    for w in _wege(ort):
        try:
            gehen(b, w, db)
        except (b.PhpFehler, b.BrueckenFehler) as e:
            fehler = fehler or e
        if _tabellen(b, db):
            if fehler:
                raise fehler
            return w
    if fehler:
        raise fehler
    return None


def gehen(b, w, db):
    """Geht den Weg w (weg) in der Datenbank db."""
    for datei, name, mit_pdo in w:
        b.rufe(datei, name, *([b.DB] if mit_pdo else []), db=db)


def _tabellen(b, db):
    return [z["t"] for z in b.abfrage(db, "SELECT table_name AS t FROM information_schema.tables WHERE table_schema = "
                                          "DATABASE() AND table_type = 'BASE TABLE' ORDER BY table_name")]


# --- Wie eine Datenbank aussieht -------------------------------------------------------------------------------------

def gestalt(b, db):
    """Je Tabelle ihre Spalten (dict je Name), die eindeutigen Schlüssel und die fremden Schlüssel."""
    tabellen = {t: {"spalten": {}, "eindeutig": {}, "fremd": {}} for t in _tabellen(b, db)}
    for z in b.abfrage(db, "SELECT table_name AS t, column_name AS s, column_type AS typ, is_nullable AS leer, "
                           "column_default AS vorgabe, extra AS extra, generation_expression AS aus, column_key AS k "
                           "FROM information_schema.columns WHERE table_schema = DATABASE() ORDER BY table_name, "
                           "ordinal_position"):
        if z["t"] in tabellen:
            tabellen[z["t"]]["spalten"][z["s"]] = {
                "typ": z["typ"].lower() if not z["typ"].lower().startswith(("enum", "set")) else z["typ"],
                "leer": z["leer"] == "YES", "vorgabe": z["vorgabe"], "zaehlt": "auto_increment" in z["extra"].lower(),
                "aus": z["aus"] or "", "schluessel": z["k"]}
    for z in b.abfrage(db, "SELECT table_name AS t, index_name AS i, column_name AS s FROM "
                           "information_schema.statistics WHERE table_schema = DATABASE() AND non_unique = 0 ORDER BY "
                           "table_name, index_name, seq_in_index"):
        if z["t"] in tabellen:
            tabellen[z["t"]]["eindeutig"].setdefault(z["i"], []).append(z["s"])
    for z in b.abfrage(db, "SELECT table_name AS t, constraint_name AS c, column_name AS s, referenced_table_name AS "
                           "rt, referenced_column_name AS rs FROM information_schema.key_column_usage WHERE "
                           "table_schema = DATABASE() AND referenced_table_name IS NOT NULL ORDER BY table_name, "
                           "constraint_name, ordinal_position"):
        if z["t"] in tabellen:
            tabellen[z["t"]]["fremd"].setdefault(z["c"], []).append((z["s"], z["rt"], z["rs"]))
    return tabellen


def _probe(name, spalte, nr):
    """Ein Wert für die Spalte, so groß ihr Typ ihn fasst (so zeigt sich, wenn ein neuer Typ ihn nicht mehr fasst), und
    je Spalte ein anderer; None, wenn der Typ unbekannt ist."""
    typ = spalte["typ"]
    art = re.match(r"[a-zA-Z]+", typ).group(0).lower()
    laenge = re.search(r"\((\d+)(?:,(\d+))?\)", typ)
    if art in _GANZ:
        return 2 ** (8 * _GANZ[art] - (0 if "unsigned" in typ else 1)) - 1 - nr if art != "bigint" else 2 ** 62 - nr
    if art in ("varchar", "char") or art in _LANG:
        n = min(int(laenge.group(1)) if art in ("varchar", "char") and laenge else _LANG.get(art, 40), 2000)
        return (f"alt{nr}" + name + "x" * n)[:n]
    if art == "decimal":
        return ("9" * max(int(laenge.group(1)) - int(laenge.group(2) or 0), 1)) if laenge else "1"
    if art in ("enum", "set"):
        werte = re.findall(r"'((?:[^']|'')*)'", typ)
        return werte[-1].replace("''", "'") if werte else None
    return {"date": f"2026-01-{nr % 27 + 1:02d}", "datetime": f"2026-01-{nr % 27 + 1:02d} 03:04:05",
            "timestamp": f"2026-01-{nr % 27 + 1:02d} 03:04:05", "time": f"03:04:{nr % 60:02d}", "year": 2026,
            "float": nr + 0.5, "double": nr + 0.5, "bit": 1}.get(art)


def fuellen(b, db, form):
    """Je Tabelle aus form eine Zeile (_probe); ein fremder Schlüssel zeigt auf die Zeile seiner Tabelle. Liefert je
    Tabelle ihre Werte; eine Tabelle, in die nichts passt (etwa wegen CHECK), fehlt darin."""
    werte, offen = {}, list(form)
    while offen:
        rest = []
        for t in offen:
            fremd = {s: (rt, rs) for paare in form[t]["fremd"].values() for s, rt, rs in paare}
            if any(rt != t and rt in form and rt not in werte for rt, _ in fremd.values()):
                rest.append(t)
                continue
            zeile = {}
            for nr, (s, spalte) in enumerate(form[t]["spalten"].items()):
                if spalte["aus"]:
                    continue
                if s in fremd:
                    rt, rs = fremd[s]
                    zeile[s] = None if rt == t else werte.get(rt, {}).get(rs)
                else:
                    zeile[s] = 1 if spalte["zaehlt"] else _probe(s, spalte, nr)
            zeile = {s: w for s, w in zeile.items() if w is not None}
            namen = ", ".join(f"`{s}`" for s in zeile)
            try:
                b.abfrage(db, f"INSERT INTO `{t}` ({namen}) VALUES ({', '.join('?' * len(zeile))})", *zeile.values())
                werte[t] = zeile
            except b.PhpFehler:
                continue
        if len(rest) == len(offen):
            break
        offen = rest
    return werte


# --- Der Vergleich ---------------------------------------------------------------------------------------------------

def _reicht(alt, neu):
    """Ob der Typ alt fasst, was neu fasst: gleich, oder dieselbe Art und mindestens so breit."""
    def lies(typ):
        art = re.match(r"[a-zA-Z]+", typ).group(0).lower()
        zahlen = [int(x) for x in re.findall(r"\d+", typ.split(")")[0])] if art not in ("enum", "set") else []
        return art, zahlen, "unsigned" in typ.lower()
    (a, za, ua), (n, zn, un) = lies(alt), lies(neu)
    if a in _GANZ and n in _GANZ:
        return ua == un and _GANZ[a] >= _GANZ[n]
    texte = {**_LANG, "varchar": (za or [0])[0], "char": (za or [0])[0]}, {**_LANG, "varchar": (zn or [0])[0],
                                                                          "char": (zn or [0])[0]}
    if a in texte[0] and n in texte[1]:
        return texte[0][a] >= texte[1][n]
    if a == n == "decimal" and len(za) == len(zn) == 2:
        return za[1] >= zn[1] and za[0] - za[1] >= zn[0] - zn[1]
    if a == n and a in ("enum", "set"):
        return set(re.findall(r"'((?:[^']|'')*)'", neu)) <= set(re.findall(r"'((?:[^']|'')*)'", alt))
    return alt.lower() == neu.lower()


def _typ(typ):
    """Der Typ, wie man ihn schreibt: VARCHAR(50), INT statt int(11)."""
    m = re.match(r"([a-zA-Z]+)(.*)", typ, re.DOTALL)
    art, rest = m.group(1).lower(), m.group(2)
    if art in _GANZ or art == "year":
        rest = re.sub(r"^\(\d+\)", "", rest)
    return art.upper() + (rest if art in ("enum", "set") else rest.upper())


def _spalte_sql(spalte, dazu=False, fremd=False):
    """Typ, NULL und Vorgabe einer Spalte als SQL; mit dazu so, dass auch die vorhandenen Zeilen einen Wert haben."""
    if spalte["aus"]:
        return f"{_typ(spalte['typ'])} AS ({spalte['aus']}) …"
    art = re.match(r"[a-zA-Z]+", spalte["typ"]).group(0).lower()
    sql = _typ(spalte["typ"])
    if spalte["leer"]:
        return sql + " NULL" + ("" if spalte["vorgabe"] in (None, "NULL") else f" DEFAULT {spalte['vorgabe']}")
    if spalte["vorgabe"] is not None:
        return f"{sql} NOT NULL DEFAULT {spalte['vorgabe']}"
    if not dazu:
        return sql + " NOT NULL" + (" AUTO_INCREMENT" if spalte["zaehlt"] else "")
    if fremd or art in ("date", "datetime", "timestamp", "time", "year"):
        return sql + " NULL"
    if art in ("enum", "set"):
        return f"{sql} NOT NULL DEFAULT {re.search(r'''('(?:[^']|'')*')''', spalte['typ']).group(1)}"
    return f"{sql} NOT NULL DEFAULT " + ("0" if art in _GANZ or art in ("decimal", "float", "double", "bit") else "''")


def _dazu_sql(tabelle, name, spalte, fremde):
    return f"ALTER TABLE {tabelle} ADD COLUMN IF NOT EXISTS {name} {_spalte_sql(spalte, True, name in fremde)}"


def unterschiede(frisch, alt, werte, danach):
    """Was in einer Datenbank, die es schon gab (alt, ihre Gestalt nach dem Code von heute), anders ist als in einer
    leeren (frisch): Liste von Sätzen. werte sind die Zeilen, die vorher darin standen, danach die von jetzt."""
    saetze = []
    for t, soll in frisch.items():
        ist = alt.get(t)
        if ist is None:
            saetze.append(f"Dort fehlt die Tabelle {t}; leg sie mit CREATE TABLE IF NOT EXISTS an")
            continue
        fremde = {s for paare in soll["fremd"].values() for s, _, _ in paare}
        neue = [s for s in soll["spalten"] if s not in ist["spalten"]]
        uebrig = [s for s, sp in ist["spalten"].items() if s not in soll["spalten"]
                  and not (sp["leer"] or sp["vorgabe"] is not None or sp["zaehlt"] or sp["aus"])]
        for s in uebrig:
            kandidat = next((n for n in neue if _reicht(ist["spalten"][s]["typ"], soll["spalten"][n]["typ"])), None)
            satz = (f"Dort steht in {t} noch die Spalte {s} mit NOT NULL, die dein CREATE TABLE nicht mehr hat: Jedes "
                    "INSERT ohne sie scheitert.")
            leer = f"ALTER TABLE {t} MODIFY COLUMN IF EXISTS {s} {_spalte_sql({**ist['spalten'][s], 'leer': True})}"
            if kandidat:
                neu = soll["spalten"][kandidat]
                satz += (f" Heißt sie jetzt {kandidat}: ALTER TABLE {t} CHANGE COLUMN IF EXISTS {s} {kandidat} "
                         f"{_spalte_sql(neu)}, so bleiben ihre Werte. Ist {kandidat} etwas anderes: {leer}, und "
                         f"{_dazu_sql(t, kandidat, neu, fremde)}")
                neue.remove(kandidat)
            else:
                satz += f" Lass ihre Werte stehen: {leer}"
            saetze.append(satz)
        for s in neue:
            spalte = soll["spalten"][s]
            sql = _dazu_sql(t, s, spalte, fremde)
            satz = f"Dort fehlt in {t} die Spalte {s}: {sql}"
            if not spalte["leer"] and sql.endswith(" NULL") and not sql.endswith("NOT NULL"):
                satz += (" (für die Zeilen, die es schon gibt, hat niemand einen Wert; dann ist sie auch im CREATE "
                         "TABLE NULL, und der Code rechnet damit)")
            saetze.append(satz)
        for s, spalte in soll["spalten"].items():
            hat = ist["spalten"].get(s)
            if hat is None:
                continue
            ohne = not spalte["zaehlt"] and spalte["vorgabe"] not in (None, "NULL") and hat["vorgabe"] in (None, "NULL")
            if (not _reicht(hat["typ"], spalte["typ"]) or hat["leer"] != spalte["leer"] or ohne
                    or hat["zaehlt"] != spalte["zaehlt"]):
                saetze.append(f"Dort ist {t}.{s} noch {_spalte_sql(hat)}, nicht {_spalte_sql(spalte)}: ALTER TABLE {t} "
                              f"MODIFY COLUMN {s} {_spalte_sql(spalte)}")
        hat_eindeutig = {tuple(sorted(sp)) for sp in ist["eindeutig"].values()}
        for name, spalten in soll["eindeutig"].items():
            if name != "PRIMARY" and tuple(sorted(spalten)) not in hat_eindeutig:
                saetze.append(f"Dort fehlt in {t} der eindeutige Schlüssel über {', '.join(spalten)}: ALTER TABLE {t} "
                              f"ADD UNIQUE INDEX IF NOT EXISTS {name} ({', '.join(spalten)})")
        soll_eindeutig = {tuple(sorted(sp)) for sp in soll["eindeutig"].values()}
        saetze += [f"Dort gilt in {t} noch der eindeutige Schlüssel {name} über {', '.join(spalten)}, den dein CREATE "
                   f"TABLE nicht mehr hat: ALTER TABLE {t} DROP INDEX IF EXISTS {name}"
                   for name, spalten in ist["eindeutig"].items()
                   if name != "PRIMARY" and tuple(sorted(spalten)) not in soll_eindeutig
                   and all(s in soll["spalten"] for s in spalten)]
        soll_fremd = {tuple(sorted(p)) for p in soll["fremd"].values()}
        saetze += [f"Dort gilt in {t} noch der fremde Schlüssel {name}, den dein CREATE TABLE nicht mehr hat: ALTER "
                   f"TABLE {t} DROP FOREIGN KEY IF EXISTS {name}" for name, paare in ist["fremd"].items()
                   if tuple(sorted(paare)) not in soll_fremd]
        hat_fremd = {tuple(sorted(p)) for p in ist["fremd"].values()}
        for name, paare in soll["fremd"].items():
            if tuple(sorted(paare)) not in hat_fremd:
                eigene, (_, rt, _) = ", ".join(p[0] for p in paare), paare[0]
                name = f"fk_{paare[0][0]}" if name.startswith(f"{t}_ibfk") else name  # von MariaDB vergeben
                saetze.append(f"Dort fehlt in {t} der fremde Schlüssel über {eigene}: ALTER TABLE {t} ADD FOREIGN KEY "
                              f"IF NOT EXISTS {name} ({eigene}) REFERENCES {rt} ({', '.join(p[2] for p in paare)})")
    return saetze + _verluste(werte, danach, alt)


def _gleich(a, b):
    try:
        return float(a) == float(b)
    except (TypeError, ValueError):
        return str(a).removesuffix(" 00:00:00") == str(b).removesuffix(" 00:00:00")  # aus DATE wurde DATETIME


def _verluste(werte, danach, alt):
    """Welche Werte, die vorher in der Datenbank standen, der Code von heute verlor, und welche Zeilen ein Datum ohne
    Tag bekamen (0000-00-00)."""
    saetze = []
    for t, zeile in werte.items():
        jetzt = danach.get(t)
        if not jetzt:
            saetze.append(f"Die Zeilen, die in {t} standen, sind danach weg: Lass die Tabelle stehen; heißt sie "
                          f"anders, RENAME TABLE IF EXISTS {t} TO <neuer Name>, vor dem CREATE TABLE")
            continue
        for s, wert in zeile.items():
            if s in alt[t]["spalten"]:
                if not _gleich(jetzt.get(s), wert):
                    saetze.append(f"Der Wert, der in {t}.{s} stand, ist danach ein anderer: Lass die Zeilen, die es "
                                  "schon gibt, wie sie sind")
            elif not any(_gleich(w, wert) for w in jetzt.values()):
                saetze.append(f"Der Wert, der in {t}.{s} stand, ist danach weg: Lass die Spalte stehen, mit NULL "
                              f"erlaubt; heißt sie anders, ALTER TABLE {t} CHANGE COLUMN IF EXISTS {s} <neuer Name> "
                              "<Typ>")
        saetze += [f"In den Zeilen, die es schon gibt, steht {t}.{s} danach auf 0000-00-00: Erlaube NULL, auch im "
                   "CREATE TABLE, und der Code rechnet damit; oder gib mit DEFAULT einen Tag an"
                   for s, w in jetzt.items() if isinstance(w, str) and w.startswith("0000-00-00")]
    return saetze


# --- Die Prüfung -----------------------------------------------------------------------------------------------------

def fassungen(wurzel, datei, ohne=""):
    """Die früheren Fassungen der Datei aus git, die neueste zuerst, jede einmal, ohne die Fassung ohne; höchstens
    HOECHSTENS."""
    try:
        staende = bausteine.git(wurzel, "log", "--format=%H", "--", datei).split()
    except bausteine.BausteinFehler:
        return []
    texte = []
    for stand in staende:
        try:
            text = bausteine.git(wurzel, "show", f"{stand}:{datei}").replace("\r\n", "\n")
        except bausteine.BausteinFehler:  # in diesem Stand gelöscht
            continue
        if text.strip() != ohne.replace("\r\n", "\n").strip() and text not in texte:
            texte.append(text)
        if len(texte) >= HOECHSTENS:
            break
    return texte


def _zeilen(b, db, werte, tabellen):
    """Je Tabelle aus werte die Zeile, die der alten am nächsten kommt (der Code von heute kann eigene dazulegen); eine
    Tabelle, die weg oder leer ist, fehlt darin."""
    ergebnis = {}
    for t, zeile in werte.items():
        zeilen = b.abfrage(db, f"SELECT * FROM `{t}` LIMIT 200") if t in tabellen else []
        if zeilen:
            ergebnis[t] = max(zeilen, key=lambda z: sum(_gleich(z.get(s), w) for s, w in zeile.items()))
    return ergebnis


def _kurz(fehler, ort):
    return " ".join(str(fehler).replace(f"{Path(ort).resolve()}/", "").split())[:300]


EINLEITUNG = ("{datei}: Diese Tabellen gibt es beim Menschen schon, mit seinen Daten, und CREATE TABLE IF NOT EXISTS "
              "ändert eine Tabelle, die es gibt, nicht. Das Kit ließ deinen Code über eine Datenbank laufen, die eine "
              "frühere Fassung angelegt hat; so wäre das Programm beim Menschen kaputt, auch wenn alle Tests grün "
              "sind. ")
SCHLUSS = (" Schreib das SQL in {name}, gleich nach dem CREATE TABLE seiner Tabelle, je Anweisung ein "
           "$db->exec(\"…\"); mit doppelten Anführungszeichen; im CREATE TABLE stehen die Spalten ebenso, für eine "
           "leere Datenbank (Karte datenbank, Kit-BL-626).")
LEER = ("Schon eine leere Datenbank nimmt deinen Code nicht an: {grund}. Was im CREATE TABLE steht, gibt es danach; "
        "schreib IF NOT EXISTS oder IF EXISTS in jede Anweisung darunter")
SCHEITERT = ("Dort scheitert dein Code: {grund}. Was schon in den Zeilen steht, muss hineinpassen: Fasst ein neuer Typ "
             "weniger als der alte, lass den alten stehen; eine neue Spalte darf dort NULL sein; ein RENAME TABLE steht "
             "vor dem CREATE TABLE")
NUR_EINMAL = ("Dort läuft dein Code nur einmal: {grund}. Er läuft bei jedem Aufruf einer Seite; schreib IF NOT "
              "EXISTS oder IF EXISTS in jede Anweisung")
JEDES_MAL = ("Dort ändert jeder Aufruf einer Seite die Zeilen noch einmal; ein UPDATE in deinem Code braucht ein "
             "WHERE, das nach dem ersten Mal nichts mehr trifft")


def _vergleiche(b, ort, datei, neu, alte):
    """Die Sätze für eine Datei: ihre Fassung neu gegen jede aus alte. Die Dateien liegen in der Kopie ort."""
    ziel = Path(ort) / datei
    with b.datenbank() as db:
        try:
            heute = weg(b, ort, db)
        except b.PhpFehler as e:
            if not str(e).startswith("PDOException"):
                raise
            return [LEER.format(grund=_kurz(e, ort))]
        if heute is None:
            return []
        frisch = gestalt(b, db)
    saetze = []
    for text in alte:
        if not anleger(text):
            continue
        with b.datenbank() as db:
            ziel.write_text(text, encoding="utf-8", newline="\n")
            try:
                if weg(b, ort, db) is None:
                    continue
                werte = fuellen(b, db, gestalt(b, db))
            except (b.PhpFehler, b.BrueckenFehler, RuntimeError) as e:
                _log(f"{datei}: eine frühere Fassung legt für sich allein keine Tabellen an: {_kurz(e, ort)}")
                continue
            finally:
                ziel.write_text(neu, encoding="utf-8", newline="\n")
            neue = _heute(b, ort, db, heute, frisch, werte)
        saetze += [s for s in neue if s not in saetze]
    return saetze


def _heute(b, ort, db, heute, frisch, werte):
    """Der Code von heute über eine Datenbank mit den Zeilen werte, zweimal, denn er läuft bei jedem Aufruf einer
    Seite: die Sätze zu dem, was danach nicht passt."""
    try:
        gehen(b, heute, db)
    except b.PhpFehler as e:
        return [SCHEITERT.format(grund=_kurz(e, ort))]
    alt = gestalt(b, db)
    danach = _zeilen(b, db, werte, alt)
    saetze = unterschiede(frisch, alt, werte, danach)
    if saetze:
        return saetze
    try:
        gehen(b, heute, db)
    except b.PhpFehler as e:
        return [NUR_EINMAL.format(grund=_kurz(e, ort))]
    if _zeilen(b, db, werte, alt) != danach:
        return [JEDES_MAL]
    return []


def _liste(saetze):
    """Ein Satz mit Punkt, mehrere je mit Nummer."""
    return f"{saetze[0]}." if len(saetze) == 1 else " ".join(f"({i}) {s}." for i, s in enumerate(saetze, 1))


def pruefe(wurzel, dateien, stufen=()):
    """Was von den Tabellen in dateien (Pfade relativ zur Wurzel) in einer Datenbank, die es schon gibt, nicht ankäme:
    ein Text für das Modell, leer, wenn alles passt oder es nichts zu prüfen gibt. Die neue Fassung ist die im
    Arbeitsbaum, mit stufen (je (Datei, Code, neu)) die mit ihren Vorlagen, in einer Kopie."""
    wurzel = Path(wurzel)
    dateien = [d for d in dict.fromkeys(dateien) if d.endswith(".php") and (
        _SQL.search(_lesen(wurzel / d)) or any(s[0] == d and _SQL.search(s[1]) for s in stufen))]
    if not dateien:  # keine Tabelle in Sicht: Die Kopie des Projekts spart er sich
        return ""
    texte = []
    try:
        with bausteine.kopie(wurzel) as ort:
            if stufen and selbstpruefung._vorlagen_einsetzen(ort, stufen):
                return ""  # lässt sich nicht einsetzen: Das sagt die Selbstprüfung
            for datei in dateien:
                neu = _lesen(ort / datei)
                if not neu or not _SQL.search(neu):
                    continue
                alte = [t for t in fassungen(wurzel, datei, neu) if _SQL.search(t)]
                if not alte:
                    continue
                grund = fehlt()
                if grund:
                    _log(f"{datei}: nicht geprüft, {grund}")
                    return ""
                saetze = _vergleiche(bruecke(ort), ort, datei, neu, alte)
                if saetze:
                    name = (anleger(neu) or [ANLEGEN])[0]
                    texte.append(EINLEITUNG.format(datei=datei) + _liste(saetze) + SCHLUSS.format(name=name))
    except Exception as e:  # auch PhpFehler der eigenen Brücke: Die Prüfung hält niemanden auf
        _log(f"nicht geprüft: {type(e).__name__}: {str(e)[:200]}")
        return ""
    return " ".join(texte)
