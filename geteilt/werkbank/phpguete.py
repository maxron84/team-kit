"""Die Mindestqualität für PHP (Skizze H, Welle S84a, Kit-BL-582): feste Regeln der Werkbank, ohne Composer.

Für Bash prüft der Bau mit shellcheck, für Python mit ruff (Welle S9c, guete.py), für JavaScript mit eigenen Regeln
(jsguete.py). Für PHP liegt ohne Composer kein Werkzeug wie PHPStan auf der Maschine; die Werkbank prüft darum selbst,
mit den Regeln, die die Karten unter wissen/php/ und die Vorgabe des Planers nennen. Gelesen wird die Maske von
phpteile: Zeichenketten, Kommentare und HTML zählen nicht. Aufruf wie ein Werkzeug: python3 phpguete.py <datei.php> …;
je Befund eine Zeile <datei>:<zeile>:<spalte>: <Regel> <Meldung>, Exit 1 mit Befund, sonst 0. Eine Datei, die sich
nicht zerlegen lässt, hat keinen Befund: Den Syntaxfehler meldet php -l vorher.
"""
import re
import sys
from pathlib import Path

import kitpfade
import phpteile

# (Regel, Muster in der Maske, Meldung); ein Muster mit der Gruppe stelle meldet deren Anfang
REGELN = (
    ("PHP01", re.compile(r"(?<![\w$>])(?:mysqli?_\w+\s*\(|new\s+mysqli\b)", re.IGNORECASE),
     "mysql_ und mysqli: nimm PDO mit pdo_mysql"),
    ("PHP02", re.compile(r"(?<![=!<>])(?P<stelle>==|!=|<>)(?![=>])"), "== und != wandeln um: nimm === und !=="),
    ("PHP03", re.compile(r"(?<![\w$>:])eval\s*\(", re.IGNORECASE), "eval führt Text als Code aus"),
    ("PHP04", re.compile(r"(?<![\w$>:])catch\s*\([^()]*\)\s*\{\s*\}"),
     "leeres catch: der Fehler verschwindet; wirf ihn weiter oder zeig ihn"),
    ("PHP05", re.compile(r"(?<![\w$>:])(?:var_dump|print_r|var_export|debug_zval_dump)\s*\(", re.IGNORECASE),
     "var_dump und print_r bleiben nicht im Code"),
    ("PHP06", re.compile(r"(?<![\w$>:])extract\s*\(", re.IGNORECASE), "extract legt Variablen aus Daten an"),
)
# Auf dem Text, nicht der Maske: was in Zeichenketten steht, zählt hier
_SQL = re.compile(r"->\s*(?:query|exec|prepare)\s*\(\s*(?:\"[^\"]*(?:\$|\{\$)|(?:'[^']*'|\"[^\"]*\")\s*\.\s*\$)",
                  re.IGNORECASE)
_AUSGABE = re.compile(r"<\?=\s*\$\w+(?:\[[^\]]*\]|->\w+)*\s*;?\s*\?>")
_LADEN = re.compile(r"(?<![\w$>:])(?:require|include)(?:_once)?\s*\(?\s*['\"]", re.IGNORECASE)
_STRIKT = re.compile(r"\A(?:\ufeff)?<\?php\s+(?:/\*.*?\*/\s*|//[^\n]*\n\s*|#[^\[\n][^\n]*\n\s*)*"
                     r"declare\s*\(\s*strict_types\s*=\s*1\s*\)\s*;", re.DOTALL | re.IGNORECASE)


# Welle S105 (Kit-BL-714): Eine ganze Zahl braucht kein htmlspecialchars, und unter strict_types scheitert es an ihr sogar.
# Der Plan schrieb <?= $id ?> mit $id = isset($_GET['id']) ? (int) $_GET['id'] : 0; der Bau wies ihn ab, und die nächste
# Fassung brach mit TypeError.
_FELD = r"\$\w+(?:\[[^\[\]]*\])*"
_GANZ = re.compile(rf"(?:isset\([^()]*\)\s*\?\s*)?\(int\)\s*"
                   rf"(?:{_FELD}|\(\s*{_FELD}\s*\?\?\s*(?:\d+|'\d*'|\"\d*\")\s*\))(?:\s*:\s*\d+)?"
                   r"|\d+|count\(\$\w+\)")


def _ist_ganzzahl(text, name):
    """True, wenn $name im ganzen Text nur ganze Zahlen bekommt, jede Zuweisung für sich gelesen."""
    n = rf"\${re.escape(name)}\b"
    if re.search(rf"(?:\bas\s+|=>\s*|&\s*){n}|{n}\s*(?:\.|\?\?)=|[\[,(]\s*{n}[^=;()]*\]\s*=[^=>]", text):
        return False
    werte = re.findall(rf"{n}\s*=(?![=>])\s*([^;]*);", text)
    return bool(werte) and all(_GANZ.fullmatch(w.strip()) for w in werte)


def _stelle(text, i):
    """(Zeile, Spalte) ab 1 zur Stelle i."""
    zeile = text.count("\n", 0, i) + 1
    return zeile, i - (text.rfind("\n", 0, i) + 1) + 1


def befunde(text):
    """Die Befunde einer Datei als (Zeile, Spalte, Regel, Meldung), nach Zeile und Spalte; keine, wenn sie sich nicht
    zerlegen lässt."""
    text = text.replace("\r\n", "\n")
    try:
        maske = phpteile.maske(text)
    except phpteile.TeilFalsch:
        return []
    if len(maske) != len(text):
        return []
    raus = []
    for regel, muster, meldung in REGELN:
        for m in muster.finditer(maske):
            raus.append((*_stelle(text, m.start("stelle") if "stelle" in m.groupdict() else m.start()), regel,
                         meldung))
    for m in _SQL.finditer(text):
        if maske[m.start()] != " ":
            raus.append((*_stelle(text, m.start()), "PHP07",
                         "SQL mit eingesetztem Wert: nimm ?-Platzhalter mit prepare und execute"))
    for m in _AUSGABE.finditer(text):
        nur = re.fullmatch(r"<\?=\s*\$(\w+)\s*;?\s*\?>", m.group())
        if not (nur and _ist_ganzzahl(text, nur.group(1))):
            raus.append((*_stelle(text, m.start()), "PHP08",
                         "Ausgabe ohne htmlspecialchars: <?= htmlspecialchars($…) ?>, eine Zahl <?= (int) $… ?>"))
    for m in _LADEN.finditer(text):
        if maske[m.start()] != " ":
            raus.append((*_stelle(text, m.start()), "PHP09",
                         "require mit relativem Pfad: nimm require_once __DIR__ . '/…'"))
    if text.lstrip("\ufeff").startswith("<?php") and not _STRIKT.match(text):
        raus.append((1, 1, "PHP10", "oben fehlt declare(strict_types=1);"))
    # Welle S89 (Kit-BL-621): was der Architekt nicht schreiben darf (planer.STILLES_CATCH), bringen auch Bau und Frank
    # nicht hinein; ein leeres catch meldet schon PHP04
    leer, zeilen = {zeile for zeile, _, regel, _ in raus if regel == "PHP04"}, text.split("\n")
    for zeile, arten in phpteile.stille_faenge(text):
        if zeile not in leer:
            satz = (f"catch ({' | '.join(arten)}) macht still weiter: wirf den Fehler weiter oder sag dem Menschen, "
                    "was nicht geht")
            raus.append((zeile, zeilen[zeile - 1].find("catch") + 1, "PHP11", satz))
    return sorted(set(raus))


def main(argv=None):
    """Prüft jede Datei aus argv; Exit 1 mit Befund, 0 ohne, 2 ohne Datei."""
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print("Aufruf: phpguete.py <datei.php> …", file=sys.stderr)
        return 2
    gefunden = False
    for name in argv:
        try:
            text = Path(name).read_text(encoding="utf-8-sig", errors="replace")
        except OSError as e:
            print(f"phpguete: {name}: {e.strerror}", file=sys.stderr)
            return 2
        for zeile, spalte, regel, meldung in befunde(text):
            print(f"{name}:{zeile}:{spalte}: {regel} {meldung}")
            gefunden = True
    return 1 if gefunden else 0


if __name__ == "__main__":
    kitpfade.ausgabe_utf8()
    sys.exit(main())
