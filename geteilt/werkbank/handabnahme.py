"""Die Handabnahme nach einer Kaskade (Welle S43, Kit-BL-487): Der Mensch probiert aus, was gebaut ist, bevor die
nächste Kaskade beginnt. Der Owner am 2026-12-16, nach Kaskade 7 in `Feld K`: „… zwischen der Implementierung echter
Features findet keine Aufforderung an den User statt, UATs durchzuführen, es wird einfach weiter drauflos entwickelt.“
Im großen Kit plant der Architekt die Handabnahme (Vorlage in doku/laufzeit-belege.md); im local kit folgte auf die
Buchung der Kosten gleich der nächste Auftrag.

Ohne Modell, in einer Sekunde, nur Git und Dateien. Eine Kaskade braucht die Handabnahme, wenn ihr Doc liegt und sich
seit ihrem Plan der Produktivcode geändert hat. Die Datei <Plan-Ordner>/kaskade-<N>-handabnahme.md legt
`werkbank.py handabnahme` an; die Schritte und die Antwort des Menschen schreibt der Berater: A (passt), B (etwas
stimmt nicht, sein Satz) oder C (später). Eine Antwort A oder B deckt die Kaskaden bis zu ihr; nach C umfasst die
nächste Handabnahme auch diese. stand nennt sie als Schritt 5, nach der Buchung und vor dem nächsten Auftrag; hat die
nächste Kaskade schon begonnen, aber noch keine Stufe gebaut, wartet sie auf die Handabnahme (im Feld war der Auftrag
der nächsten schon committet und plan für sie gelaufen, als der Owner den Wunsch schrieb).

Das Programm des Projekts startet der Berater dafür nicht selbst: Es kann am Rechner etwas ändern, und sehen soll es
der Mensch. `werkbank.py handabnahme` dagegen fährt er selbst, wie stand (Welle S45, Kit-BL-491): Im Feld gab er es
dem Menschen zum Abtippen, weil „das Programm fährst du nicht selbst“ auch auf den Befehl des Kits passte.

Welle S77d (Kit-BL-580): Statt A, B oder C darf der Mensch einfügen, was er sieht: die Ausgabe aus dem Terminal oder
ein Bildschirmfoto. Der Berater vergleicht es je Schritt mit dem, was er sehen soll, und schreibt A oder B mit dem,
was er darin sieht. Der Owner nach Kaskade 2 in `Feld M`, wo er die Ausgabe einfügte und der Berater sie als A
buchte: „In diesem Projekt soll ja noch Präsentation im Browser stattfinden, es wäre daher auch nützlich einfach
meine Sicht der Dinge zu pasten ob Bild oder Text.“ Das Hausmodell sieht Bilder (LM Studio lädt es mit seinem
Bildteil), und Cline nimmt ein Bild aus der Zwischenablage mit Strg+V.

Welle S118 (Kit-BL-754): Passen die Schritte, macht das Kit daraus den Leitfaden (leitfaden.py), öffnet ihn im Editor
des Menschen und gibt dem Berater die Nachricht an ihn, erst dann. Vorher standen alle Schritte im Chat, in einer
Nachricht, von der nur das Ende zu sehen war; ihre Datei nannte ihm niemand.

Welle S121 (Kit-BL-774): Schritte und Antwort trägt der Berater mit dem Befehl selbst ein, --schritte und --antwort, mit
dem Text dahinter; das Kit prüft die Schritte gleich und committet die Antwort mit dem Diagramm. Vorher schrieb er beides
mit dem Editor in die Datei. Im Feld stand danach einmal das ganze Blatt zweimal darin, die Antwort zählte nicht, und er
brauchte für ein „A“ vierzehn Aufrufe.
"""
import ast
import colorsys
import os
import re
import subprocess
from datetime import datetime
from pathlib import Path

import datenbank
import handprobe
import kitpfade
import lmzeiten
import pwshteile
import verschreiber
import wege

EXIT_OK = 0
EXIT_AUFRUF = 2
ANTWORT = "Antwort:"
# Welle S48 (Kit-BL-504): Im Feld schrieb der Berater fünf Befehle von je mehreren hundert Zeichen, mit bash -c, einem
# Ordner aus mktemp und einer Attrappe für das Netz, und eine Umgebungsvariable der Tests darin hieß falsch; der Mensch
# fragte zurück: „Wie starte ich das Programm?“ Die Schritte der Handabnahme sind Aufrufe des Programms, wie der
# Mensch es benutzt, je einer in einer Zeile. Was nur eine Attrappe zeigt, prüfen die Tests.
SCHRITTE_HOECHSTENS = 5
# Welle S92 (Kit-BL-651): Mit 20 Zeilen fehlte in der Generalprobe, was die Seite einer App zeigt; es stand am Ende.
SCHNITTSTELLE_ZEILEN = 60
BEFEHL_ZEICHEN = 120
TESTWERK = (("mktemp", "ein Ordner aus mktemp"), ("bash -c", "bash -c"), ("tests/", "der Testordner"),
            ("/tmp/", "ein Ordner unter /tmp"), ("PATH=", "ein eigenes PATH"), ("export ", "export"),
            ("$env:", "eine Umgebungsvariable"),  # Welle S114 (Kit-BL-387): dasselbe in PowerShell
            ("attrappe", "eine Attrappe"))
GEPRUEFT = ("A", "B", "?")  # deckt die Kaskaden bis zu ihr; C (später) nicht
ANTWORTEN = ("**A** — passt, alles wie beschrieben.",
             "**B** — etwas stimmt nicht: schreib mir in einem Satz, was.",
             "**C** — jetzt nicht, später; dann fragt dich die nächste Handabnahme wieder.")
# Welle S77d (Kit-BL-580): einfügen statt eines Buchstabens, Text oder Bild
EINFUEGEN = ("Oder füg einfach ein, was du siehst: die Ausgabe aus dem Terminal (markieren, kopieren, hier einfügen) "
             "oder ein Bildschirmfoto (Druck-Taste, dann hier mit Strg+V). Ich vergleiche es mit dem, was du sehen "
             "sollst.")
VERGLEICH = ("Fügt er statt eines Buchstabens ein, was er sieht (die Ausgabe aus dem Terminal oder ein Bild), "
             "vergleichst du es je Schritt mit dem, was er sehen soll: Passt alles, ist es A, sonst B mit dem Satz, was "
             "abweicht. Hinter den Buchstaben schreibst du „aus seiner Ausgabe“ oder „aus seinem Bild“ "
             "und je Schritt in wenigen Worten, was du darin siehst; ein Bild steht nicht in der Datei, nur was du "
             "darauf siehst. Ist auf einem Bild etwas nicht sicher zu erkennen, fragst du ihn mit A und B, statt zu "
             "raten (Kit-BL-580).")
# Welle S50 (Kit-BL-510): Im Feld schrieb der Mensch „A, passt sehr gut“ und 50 Sekunden später, dass es ohne den
# Berater nicht geht; der Berater trug A ein und committete. Seine Antwort ist alles, was er seit der Vorlage schreibt.
ALLES = ("Seine Antwort ist alles, was er dir seit der Vorlage dazu schreibt: Sagt eine Nachricht nach seinem "
         "Buchstaben, dass etwas nicht geht, ist es B mit ihrem Satz (Kit-BL-510).")
# Welle S50 (Kit-BL-511): Schritt 1 rief ein Skript mit ./ auf, das nicht ausführbar ist; der Mensch sah „Permission
# denied“, und die Prüfung der Schritte hatte gesagt, sie passten.
SO_STARTEN = {".sh": "bash", ".py": kitpfade.PYTHON, ".ps1": "pwsh"}  # Welle S110 (Kit-BL-387): PowerShell
# Welle S75d (Kit-BL-395): Ein Programm in JavaScript ist eine Seite im Browser. Ihre Module lädt der Browser nur über
# einen Server; per Doppelklick (file://) bliebe die Seite leer.
SEITE = ("   Das Programm ist eine Seite im Browser (Stack js). Schritt 1 startet im Ordner des Projekts den kleinen "
         "Server: " + kitpfade.PYTHON + " -m http.server -d {ordner} 8000 (das Terminal bleibt dabei offen, Strg+C beendet ihn). "
         "Schritt 2 öffnet http://localhost:8000/ im Browser; per Doppelklick auf die Datei lädt die Seite ihre "
         "Module nicht. Jeder weitere Schritt ist, was er auf der Seite tut, etwa ein Klick, in einem Satz, und was "
         "er dann sehen soll; dafür braucht es keinen Codeblock. Was die Seite zeigt, darf er dir als Bildschirmfoto "
         "einfügen; du siehst es dir an (Kit-BL-580).")


# Welle S83 (Kit-BL-601): Nach Kaskade 6 in `Feld M` schrieb der Berater „Spiele ein paar Züge (Schwarz und Weiß
# abwechselnd), bis ein Spieler keinen legalen Zug hat.“ Mit dem Code des Feldes gemessen, in 3000 Zufallspartien: Ein
# Passen kam nur in 35 von 100 Partien vor, im Median erst nach dem 59. Zug. Der Mensch probierte 20 Minuten.
SELTEN = ("   Braucht eine Zusage einen Zustand, der im Gebrauch selten oder erst spät kommt (etwa ein Passen im "
          "Brettspiel: nur in einer von drei Partien, und meist erst kurz vor Schluss), versprichst du ihn nicht nach "
          "„ein paar Zügen“: Der Schritt sagt ehrlich, wie lange es etwa dauert und dass er nicht jedes Mal kommt; kommt "
          "er nicht, antwortet der Mensch C, nicht A. Einen kürzeren Weg dorthin, etwa eine feste Folge von Zügen, "
          "nennst du nur, wenn ein Test oder der Auftrag ihn belegt; geraten führt er in die Irre (Kit-BL-601).")


# Welle S78a (Kit-BL-583): Ohne Seite zeigt der Server nur eine Liste der Dateien. Im Feld baute Kaskade 3 nur Logik;
# der Berater legte Server und Adresse vor, und der Mensch sah statt der neuen Züge die Datei gitter.js in einer Liste.
# Nach Kaskade 2 trugen Aufrufe in Node: Der Mensch fügte ihre Ausgabe ein, der Berater verglich.
MODUL = ("   Das Programm wird eine Seite im Browser (Stack js), aber die Seite gibt es noch nicht ({seite} fehlt): Der "
         "Server zeigte nur eine Liste der Dateien. Was die Kaskade gebaut hat, probiert der Mensch darum in Node aus: "
         "je Schritt ein Befehl im Ordner des Projekts, der das Modul lädt und das Ergebnis zeigt, etwa "
         "node -e 'import(\"./{ordner}/logik/<modul>.js\").then(m => console.log(m.<funktion>(<eingabe>)))' mit dem "
         "Pfad, unter dem das Modul liegt (Kit-BL-587); eine Meldung "
         "zeigt er mit .then(m => m.<funktion>(<eingabe>)).catch(e => console.log(e.message)). Modul, Funktion und "
         "Eingabe nimmst du aus der Schnittstelle oben, nie geraten; was er sehen soll, ist die Ausgabe. Höchstens "
         "{zeichen} Zeichen je Befehl. Die Ausgabe darf er dir einfügen (Kit-BL-580).")


# Welle S84a (Kit-BL-582): Ein Programm in PHP sind Seiten, die PHP auf dem Server baut; der eingebaute Server von PHP
# zeigt sie, die Daten liegen in MariaDB. Die Tests nehmen eine eigene Datenbank; der Mensch sieht seine echte
# (einstellungen.ini im Ordner des Projekts). Seit S86 (Kit-BL-602) richtet sie werkbank.py datenbank ein; den einen
# Schritt als root tippt der Mensch selbst, nie das Kit und nie der Berater (S86b, Kit-BL-603).
SEITE_PHP = ("   Das Programm sind Seiten in PHP (Stack php). Schritt 1 startet im Ordner des Projekts den eingebauten Server "
             "von PHP: php -S localhost:8000 -t {ordner} (das Terminal bleibt dabei offen, Strg+C beendet ihn). Schritt 2 "
             "öffnet http://localhost:8000/ im Browser. Jeder weitere Schritt ist, was er auf der Seite tut, etwa ein "
             "Formular ausfüllen und abschicken, in einem Satz, und was er dann sehen soll; dafür braucht es keinen "
             "Codeblock. Die Daten liegen in seiner Datenbank in MariaDB (die Datei einstellungen.ini im Ordner des "
             "Projekts). Fehlt die Datei, steht vor Schritt 1 der Befehl " + datenbank.BEFEHL + ": "
             "Er fährt ihn einmal in seinem eigenen Terminal im Ordner des Projekts; der Befehl schreibt "
             "einstellungen.ini und zeigt ihm die eine Zeile, die er selbst als root tippt (Kit-BL-602, Kit-BL-603). "
             "Du fährst nichts davon selbst, nie sudo oder su, und legst die Datei nie selbst an. Was die Seite zeigt, darf er dir als Bildschirmfoto "
             "einfügen; du siehst es dir an (Kit-BL-580).")


# Welle S92 (Kit-BL-396): Eine App in Flutter startet werkbank.py app (flutterapp.py) auf dem virtuellen Handy, wenn
# eins läuft, sonst im Browser, dort immer unter derselben Adresse: Nur so findet sie nach einem Neustart, was sie
# gespeichert hat. flutter run fragte dagegen nach einem Gerät und nähme jedes Mal eine andere Adresse.
APP_START = f"{kitpfade.PYTHON} team/werkbank/werkbank.py app"
SEITE_FLUTTER = ("   Das Programm ist eine App in Flutter. Schritt 1 startet sie im Ordner des Projekts: {start}. Sie "
                 "öffnet sich im Browser, dort so breit wie auf einem Handy, oder auf dem virtuellen Handy, wenn eins "
                 "läuft; der Start dauert etwa eine halbe Minute, das Terminal bleibt dabei offen, Strg+C beendet sie. "
                 "Jeder weitere Schritt ist, was er "
                 "in der App tut, etwa etwas eintippen und auf einen Knopf klicken, in einem Satz, und was er dann "
                 "sehen soll; dafür braucht es keinen Codeblock. Speichert die App etwas, ist ein Schritt der "
                 "Neustart: mit Strg+C beenden, denselben Befehl noch einmal, und alles ist noch da. Was die App "
                 "zeigt, darf er dir als Bildschirmfoto einfügen; du siehst es dir an (Kit-BL-580). Du startest sie "
                 "nicht selbst.")


# Welle S111 (Kit-BL-387): Ein Programm in PowerShell startet mit pwsh und seiner Datei, aus jedem Terminal. Liegt noch
# keins da, ruft ein Befehl in einer Zeile die Funktion auf, die die Kaskade gebaut hat; mit " außen und ' innen kommt er
# in PowerShell, in der Eingabeaufforderung und in Bash gleich an.
PROGRAMM_PWSH = ("   Das Programm ist ein Skript in PowerShell. Schritt 1 startet es im Ordner des Projekts: {start}. Fragt "
                 "es dabei etwas, ist jeder weitere Schritt, was der Mensch eintippt; dafür braucht es keinen Codeblock. "
                 "Angaben hinter der Datei (-Name Wert) stehen nur da, wenn die Schnittstelle sie nennt. Speichert das "
                 "Programm etwas, ist ein Schritt der Neustart: beenden, denselben Befehl noch einmal, und alles ist noch "
                 "da. Die Ausgabe darf er dir einfügen (Kit-BL-580).")
FUNKTION_PWSH = ("   Ein Programm zum Starten gibt es noch nicht (direkt unter {ordner}/ liegt keins). Je Schritt ruft "
                 "darum ein Befehl im Ordner des Projekts eine Funktion auf, die die Kaskade gebaut hat, etwa "
                 "pwsh -NoProfile -Command \". ./{ordner}/logik/<datei>.ps1; <Funktion> -<Parameter> <Wert>\", mit \" "
                 "außen und ' um einen Text darin, ohne $. Datei, Funktion und Werte nimmst du aus der Schnittstelle "
                 "oben, nie geraten; was er sehen soll, ist die Ausgabe, bei einer falschen Eingabe die Meldung in Rot. "
                 "Höchstens {zeichen} Zeichen je Befehl. Die Ausgabe darf er dir einfügen (Kit-BL-580).")
# Welle S117 (Kit-BL-752): In diesen Zeilen liest das Kit, was es eintippt und was dann dastehen soll (handprobe.py)
ZEILEN_PWSH = ("   Unter dem Satz jedes Schritts stehen dafür zwei Zeilen, genau in dieser Form, bei mehreren Eingaben "
               "nacheinander auch öfter:\n"
               "     Du tippst: `1`, `Milch`, `3`\n"
               "     Du siehst: „Gespeichert.“\n"
               "   Jede Antwort steht in eigenen Backticks, auch die auf eine Rückfrage des Programms, in der Folge, in der es "
               "fragt; nur die Eingabetaste ist `Enter`. In „…“ steht wörtlich, was danach auf dem Bildschirm steht. Bei "
               "einem Befehl im Codeblock entfällt „Du tippst“. Beim nächsten Aufruf spielt das Kit alles in einer Kopie "
               "selbst durch und sagt dir, wo etwas anderes dasteht (Kit-BL-752).")
ANDERS = ("Entscheide je Stelle am Auftrag, wer recht hat (Kit-BL-752). Zeigt das Programm, was der Auftrag will, hast du dich "
          "vertan: Schreib den Schritt so um, dass er stimmt. Widerspricht das Programm dem Auftrag, ist es ein Fehler des "
          "Programms: Nimm die Stelle aus den Schritten, sag dem Menschen in einem Satz, was es tut und was es tun soll, und "
          "schlag als A den Frank-Fix vor; er kommt vor der Handabnahme. Danach trägst du alle Schritte noch einmal "
          "mit --schritte ein.")
# Welle S115 (Kit-BL-741): Im Feld probierte der Berater eine Vermutung selbst aus und brauchte fünf Anläufe. In "…"
# setzt sein Terminal jedes $ selbst ein, und pwsh bekam „; | Format-List“. In geschweiften Klammern kommt der Satz in
# PowerShell an, wie er dasteht, in Bash in einfachen Anführungszeichen.
PROBIEREN_PWSH = (" Eine Funktion in PowerShell probierst du in einem Aufruf aus, zwischen {vorn} und {hinten}, nie in \"…\", "
                  "denn dort setzt dein Terminal jedes $ ein, bevor pwsh es liest: pwsh -NoProfile -Command {vorn} . "
                  "./{ordner}/logik/<datei>.ps1; <Funktion> -<Parameter> <Wert> {hinten} (Kit-BL-741).")


# Welle S98 (Kit-BL-692): Im Feld fragte der Mensch Claude nach einem virtuellen Handy, denn der Berater hatte in der
# ganzen Kaskade keins erwähnt.
HANDY_GIBT_ES = (" Ein virtuelles Handy gibt es auf dieser Maschine noch nicht. Sag ihm unter den Schritten in einem "
                 "Satz, dass er die App auch darauf ausprobieren kann, wie auf einem echten, und dass er es einmal "
                 "einrichtet, wann er will: {android} nennt je Aufruf einen Schritt (Kit-BL-692).")


def hat_app(wurzel):
    """Ob die App eines Projekts in Flutter startet: main.dart im Produktivcode (Welle S92, Kit-BL-396)."""
    return (Path(wurzel) / kitpfade.produktivcode() / "main.dart").is_file()


def ohne_app(wurzel):
    """Ob das Projekt eine App in Flutter ist, die noch nicht startet: Dann gibt es nichts auszuprobieren. Logik in
    Dart ohne Seite ruft auch kein Befehl in einer Zeile auf, wie node -e bei JavaScript (Welle S92, Kit-BL-396)."""
    return wege.stack_oder_python(wurzel) == "flutter" and not hat_app(wurzel)


def hat_seite(wurzel):
    """Ob die Seite eines Projekts in JavaScript da ist: index.html im Produktivcode (Welle S78a, Kit-BL-583)."""
    return (Path(wurzel) / kitpfade.produktivcode() / "index.html").is_file()


def programme(wurzel):
    """Die Programme eines Projekts in PowerShell, als Pfade mit /: die Dateien .ps1 direkt im Produktivcode, die beim
    Start etwas tun (Welle S111, Kit-BL-387)."""
    src = Path(wurzel) / kitpfade.produktivcode()
    return [p.relative_to(wurzel).as_posix() for p in sorted(src.glob("*.ps1"))
            if p.is_file() and not pwshteile.tut_nichts(_lesen(p))]


def probieren(wurzel):
    """Wie der Berater selbst eine Funktion des Projekts aufruft, um etwas auszuprobieren: in PowerShell ein Satz mit
    Leerzeichen davor, in jeder anderen Sprache nichts (Welle S115, Kit-BL-741)."""
    if wege.stack_oder_python(wurzel) != "pwsh":
        return ""
    vorn, hinten = "{}" if os.name == "nt" else "''"
    return PROBIEREN_PWSH.format(vorn=vorn, hinten=hinten, ordner=kitpfade.produktivcode().rstrip("/") or ".")


def seite(wurzel):
    """Der Absatz SEITE mit dem Produktivcode, wenn das Projekt den Stack js hat (Welle S75d) und seine Seite da ist;
    ohne die Seite der Absatz MODUL, die Module in Node (Welle S78a, Kit-BL-583); bei php, flutter und pwsh ihr eigener,
    in PowerShell ohne ein Programm die Funktionen (Welle S111); sonst leer."""
    stack = wege.stack_oder_python(wurzel)
    ordner = kitpfade.produktivcode().rstrip("/") or "."
    if stack == "php":  # Welle S84a (Kit-BL-582)
        return SEITE_PHP.format(ordner=ordner)
    if stack == "flutter":  # Welle S92 (Kit-BL-396)
        import flutterapp  # spät: nur hier gebraucht
        ohne = "" if flutterapp.virtuelles_handy() else HANDY_GIBT_ES.format(android=f"{flutterapp.BEFEHL} android")
        return SEITE_FLUTTER.format(start=APP_START) + ohne
    if stack == "pwsh":  # Welle S111 (Kit-BL-387)
        start = " oder ".join(f"pwsh {p}" for p in programme(wurzel))
        satz = PROGRAMM_PWSH.format(start=start) if start else FUNKTION_PWSH.format(ordner=ordner, zeichen=BEFEHL_ZEICHEN)
        return f"{satz}\n{ZEILEN_PWSH}"
    if stack != "js":
        return ""
    if hat_seite(wurzel):
        return SEITE.format(ordner=ordner)
    return MODUL.format(ordner=ordner, seite=f"{ordner}/index.html", zeichen=BEFEHL_ZEICHEN)


def _git(wurzel, *args):
    r = subprocess.run(["git", "-C", str(wurzel), *args], capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    return r.stdout.strip() if r.returncode == 0 else ""


def datei(n):
    """Der Pfad der Handabnahme nach Kaskade n, relativ zur Wurzel, mit /."""
    return f"{kitpfade.planordner()}/kaskade-{n}-handabnahme.md"


def geschlossene(wurzel):
    """Je Kaskade mit Doc im Plan-Ordner (kaskade-<k>-abschluss.md), aufsteigend: {k: plan}, plan der Pfad des Plans
    team-kaskade-<k>-<name>.md relativ zur Wurzel, "" wenn es ihn nicht gibt."""
    wurzel = Path(wurzel)
    ordner = wurzel / kitpfade.planordner()
    zu = {}
    for doc in ordner.glob("kaskade-*-abschluss.md") if ordner.is_dir() else []:
        m = re.fullmatch(r"kaskade-(\d+)-abschluss\.md", doc.name)
        if m:
            k = int(m.group(1))
            plaene = sorted(ordner.glob(f"team-kaskade-{k}-*.md"))
            zu[k] = plaene[0].relative_to(wurzel).as_posix() if plaene else ""
    return dict(sorted(zu.items()))


_ERGEBNIS = re.compile(r"^## Ergebnis[^\n]*\n(.*?)(?=^## |\Z)", re.M | re.S)
_ANTWORT = re.compile(r"^ {0,3}\**antwort\**[ \t]*:\**", re.M | re.I)


def antwort(text):
    """Die Antwort unter „## Ergebnis“: alles nach der Zeile „Antwort:“ (auch klein, Welle S121) bis zur nächsten
    Überschrift, ohne Leerraum an den Enden; ohne Abschnitt oder Zeile leer. Steht das Blatt zweimal in der Datei (Kit-
    BL-774), zählt die letzte Antwort mit A, B oder C, ohne eine solche die unter dem letzten „## Ergebnis“."""
    werte = []
    for teil in _ERGEBNIS.findall(text.replace("\r\n", "\n")):
        m = _ANTWORT.search(teil)
        werte.append(teil[m.end():].strip() if m else "")
    return next((w for w in reversed(werte) if buchstabe(w) in ("A", "B", "C")), werte[-1] if werte else "")


def buchstabe(wert):
    """A, B oder C, wenn die Antwort damit beginnt („A“, „B — …“, „**C**“, auch klein), „?“ für eine andere, "" für
    keine."""
    if not wert:
        return ""
    m = re.match(r"[\W_]*([ABCabc])(?![A-Za-zÄÖÜäöüß0-9])", wert)
    return m.group(1).upper() if m else "?"


def ohne_buchstabe(wert):
    """Die Antwort ohne den Buchstaben vorn: aus „B — Die Hilfe fehlt.“ wird „Die Hilfe fehlt.“."""
    return re.sub(r"^[\W_]*[ABCabc](?![A-Za-zÄÖÜäöüß0-9])[\s—–:.,)*-]*", "", wert).strip() or wert


_BLOCK = re.compile(r"^[ \t]*```[^\n]*\n(.*?)^[ \t]*```", re.MULTILINE | re.DOTALL)
_BEFEHL_IM_SATZ = re.compile(r"`((?:\./\S|(?:php|python3?|bash|sh|node|npm|npx|flutter|dart|pwsh)[ \t])[^`]*)`")


def _unter_schritte(text):
    m = re.search(r"^## Schritte[^\n]*\n(.*?)(?=^## |\Z)", text.replace("\r\n", "\n"), re.M | re.S)
    return m.group(1) if m else ""


def mit_schritten(text, neu):
    """Das Blatt mit neu unter „## Schritte“, statt dessen, was dort stand (Welle S121, Kit-BL-774). Schickt der Berater
    das ganze Blatt, zählt daraus nur dieser Abschnitt."""
    neu = neu.replace("\r\n", "\n")
    if re.search(r"^## Schritte", neu, re.M):
        neu = _unter_schritte(neu)
    neu = re.sub(r"^#{1,2}(?= )", "###", neu, flags=re.M).strip("\n")
    m = re.search(r"^## Schritte[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if m:
        return f"{text[:m.start(1)]}\n{neu}\n\n{text[m.end(1):]}"
    i = text.find("## Ergebnis")
    kopf, rest = (text[:i], text[i:]) if i >= 0 else (text, f"## Ergebnis\n\n{ANTWORT}\n")
    return f"{kopf.rstrip()}\n\n## Schritte\n\n{neu}\n\n{rest}"


def mit_antwort(text, neu):
    """Das Blatt mit neu hinter „Antwort:“ unter dem letzten „## Ergebnis“, statt dessen, was dort stand (Welle S121,
    Kit-BL-774)."""
    alle = list(_ERGEBNIS.finditer(text))
    if not alle:
        return f"{text.rstrip()}\n\n## Ergebnis\n\n{ANTWORT} {neu}\n"
    m = alle[-1]
    zeile = _ANTWORT.search(m.group(1))
    davor = m.group(1)[:zeile.start()] if zeile else m.group(1).rstrip("\n") + "\n\n"
    rest = text[m.end(1):]
    return f"{text[:m.start(1)]}{davor}{ANTWORT} {neu}\n" + (f"\n{rest}" if rest else "")


def punkte(text):
    """Die nummerierten Schritte unter „## Schritte“ (1. …), je einer mit seinen Folgezeilen, ohne Codeblöcke (Welle
    S88, Kit-BL-617)."""
    return [p.strip() for p in re.split(r"^(?=\d+[.)][ \t])", _BLOCK.sub("", _unter_schritte(text)), flags=re.M)
            if re.match(r"\d+[.)][ \t]", p)]


def schritte(text):
    """Die Befehle unter „## Schritte“: je Codeblock seine Zeilen ohne Leerzeilen; [] ohne Schritt. Ohne Codeblock je
    nummeriertem Schritt die Befehle in seinem Satz, auch keiner (Welle S88, Kit-BL-617): Auf einer Seite im Browser
    sind Schritte Klicks und Eingaben. Im Feld standen fünf so da, handabnahme fand keinen und sagte nichts dazu."""
    bloecke = [[z.strip() for z in block.split("\n") if z.strip()] for block in _BLOCK.findall(_unter_schritte(text))]
    return bloecke or [[b.strip() for b in _BEFEHL_IM_SATZ.findall(p)] for p in punkte(text)]


def schritte_fehler(text, wurzel=None):
    """Welle S48 (Kit-BL-504): was an den Befehlen unter „## Schritte“ nach einem Test aussieht statt nach dem
    Programm, je ein kurzer Satz: mehr als SCHRITTE_HOECHSTENS Schritte, ein Befehl über mehrere Zeilen oder länger
    als BEFEHL_ZEICHEN, ein Stück aus TESTWERK. Mit wurzel auch ein Befehl ./<Datei>, die dort liegt und nicht
    ausführbar ist (Welle S50, Kit-BL-511), in einem Projekt in JavaScript ohne Seite der Server (Welle S78a,
    Kit-BL-583), in einem in Flutter flutter run (Welle S92), in einem in PowerShell ein Schritt, der nicht sagt, was
    der Mensch tippt und sieht (Welle S117), und der Aufruf einer Datei ohne Startblock (Kit-BL-544, Welle S118). Leer,
    wenn sie passen oder noch kein Befehl dasteht."""
    bloecke = schritte(text)
    zahl = max(len(bloecke), len(punkte(text)))  # Welle S88: auch Schritte ohne Befehl zählen
    ohne_seite = wurzel is not None and wege.stack_oder_python(wurzel) == "js" and not hat_seite(wurzel)
    fehler = [f"{zahl} Schritte, höchstens {SCHRITTE_HOECHSTENS}"] if zahl > SCHRITTE_HOECHSTENS else []
    fehler += _geschrieben(_unter_schritte(text))
    for nr, zeilen in enumerate(bloecke, 1):
        if len(zeilen) > 1:
            fehler.append(f"Schritt {nr} hat {len(zeilen)} Zeilen, ein Befehl steht in einer")
        laenge = max((len(z) for z in zeilen), default=0)
        if laenge > BEFEHL_ZEICHEN:
            fehler.append(f"Schritt {nr} hat {laenge} Zeichen, höchstens {BEFEHL_ZEICHEN}")
        klein = "\n".join(zeilen).lower()
        was = [name for muster, name in TESTWERK if muster.lower() in klein]
        if was:
            fehler.append(f"Schritt {nr}: {', '.join(was)} gehört in einen Test, nicht zum Ausprobieren")
        fehler += [f"Schritt {nr}: {satz}" for satz in _nicht_ausfuehrbar(zeilen, wurzel)]
        if ohne_seite and "http.server" in klein:
            ordner = kitpfade.produktivcode().rstrip("/") or "."
            fehler.append(f"Schritt {nr}: Die Seite gibt es noch nicht ({ordner}/index.html fehlt), der Server zeigt "
                          "nur eine Liste der Dateien; probier die Module in Node aus, wie es handabnahme sagt "
                          "(Kit-BL-583)")
        if re.search(r"\bflutter\s+run\b", klein):  # Welle S92 (Kit-BL-396)
            fehler.append(f"Schritt {nr}: Die App startet {APP_START}; mit flutter run fände sie im Browser nicht "
                          "wieder, was sie gespeichert hat")
    if wurzel is not None:
        fehler += [f"{d} tut beim Aufruf nichts, ihm fehlt der Startblock"
                   for d in ohne_start(wurzel, aufgerufen(text))]
    if wurzel is not None and wege.stack_oder_python(wurzel) == "pwsh":  # Welle S117 (Kit-BL-752)
        fehler += handprobe.form(_unter_schritte(text))
    if wurzel is not None and wege.stack_oder_python(wurzel) in ("js", "php"):  # Welle S134 (Kit-BL-828)
        fehler += [f"Schritt {nr} verspricht {farbe}, und in der Seite steht nirgends eine solche Farbe: Nimm sie heraus; "
                   "verlangt der Auftrag sie, sag dem Menschen dazu, dass sie fehlt"
                   for nr, farbe in fremde_farben(text, wurzel)]
    return fehler


def _geschrieben(teil):
    """Welle S134 (Kit-BL-833): In einer Probe endete der Aufruf des Beraters an einem geraden Anführungszeichen, mitten im
    zweiten von vier Schritten, und das Kit machte daraus einen Leitfaden. Er merkte es und schrieb alles noch einmal, aus
    Vorsicht ohne Umlaute: „Der Server laeuft“."""
    fehler = []
    if re.search(r"„[^“”\"]*\Z", teil):
        fehler.append("Der letzte Schritt bricht mitten im Satz ab, an einem geraden Anführungszeichen: Schreib alle noch "
                      "einmal, jedes Zitat vorn mit „ und hinten mit “")
    # Was in Anführungszeichen steht, zeigt das Programm so an
    ohne = verschreiber.ohne_umlaute(re.sub(r"„[^“”\"\n]*[“”\"]", " ", teil), 1)
    if ohne:
        fehler.append(f"Umlaute fehlen ({', '.join(f'{so} → {richtig}' for so, richtig in ohne[:3])}): Der Mensch liest das "
                      "so. Schreib alle Schritte noch einmal, mit ä, ö, ü und ß")
    return fehler


# Welle S134 (Kit-BL-828): In der Probe für `Feld Q` versprach ein Schritt „Orange für die kleinen Icons“. Der Berater
# hatte die Farben der Vorlage abgeschrieben; die Icons hatte der Auftrag weggelassen, und auf der Seite war nichts orange.
# Je Farbe: wie sie im Schritt heißt, welche Farbtöne (in Grad) und welche Namen in CSS dafür zählen, weit gefasst. Rot,
# Blau und Violett fehlen hier, denn die zeichnet der Browser auch selbst (ein falsches Feld, ein Link); Grau, Braun und
# Beige auch, denn wo sie anfangen, sieht jeder anders.
FARBTOENE = (("Orange", "orange", 10, 50, "orange|coral|tomato|gold|peru|chocolate|sandybrown|goldenrod"),
             ("Gelb", "gelb", 38, 78, "yellow|gold|khaki|goldenrod"),
             ("Grün", "grün", 65, 190, r"\w*green|lime|olive|chartreuse|teal|aquamarine"),
             ("Türkis", "türkis", 150, 220, r"\w*turquoise|teal|cyan|aqua"),
             ("Petrol", "petrol", 150, 220, r"\w*turquoise|teal|cyan|aqua"),
             ("Rosa", "rosa", 280, 360, r"\w*pink|orchid|magenta|fuchsia|plum|violet"),
             ("Pink", "pink", 280, 360, r"\w*pink|orchid|magenta|fuchsia|plum|violet"))
BUNT_MIN = 0.15  # so weit liegen bei einer bunten Farbe ihre Anteile Rot, Grün und Blau mindestens auseinander (0 bis 1)
_BILDER = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif", ".bmp", ".mp4", ".webm"}
_FARBWERT = re.compile(r"(?<!&)#([0-9a-f]{8}|[0-9a-f]{6}|[0-9a-f]{3,4})\b|\b(rgb|hsl)a?\(([^()]*)\)", re.I)
# Eine Farbe, die erst der Browser ausrechnet oder die ein Emoji oder ein Bild im Text mitbringt: Dann schweigt das Kit
_GERECHNET = re.compile("\\b(?:ok)?l(?:ab|ch)\\(|\\bhwb\\(|\\bcolor(?:-mix)?\\(|hue-rotate|"
                        "\\b(?:rgb|hsl)a?\\([^)]*\\(|\\d(?:turn|g?rad)\\b|data:image/|[\U0001F000-\U0001FAFF]|\uFE0F", re.I)
_FARBE_WEG = re.compile(r"\b(?:kein\w*|nicht|nie|nirgends|ohne|statt|weg|früher\w*|vorher|alte[nrsm]?|verschwunden|entfernt|"
                        r"fehlt)\b", re.I)


def _toene(text):
    """Die Farbtöne (0 bis 360) der bunten Farben in text, aus #hex, rgb() und hsl() (Kit-BL-828)."""
    for hexa, art, werte in _FARBWERT.findall(text):
        if hexa:
            kurz = len(hexa) < 6
            rgb = [int(hexa[i] * 2 if kurz else hexa[2 * i:2 * i + 2], 16) / 255 for i in range(3)]
        else:
            zahlen = [(float(z), p) for z, p in re.findall(r"(\d*\.?\d+)(%?)", werte)[:3]]
            if len(zahlen) < 3:
                continue
            (x, _), (y, _), (z, _) = zahlen
            rgb = (colorsys.hls_to_rgb(x % 360 / 360, z / 100, y / 100) if art.lower() == "hsl"
                   else [w / (100 if p else 255) for w, p in zahlen])
        if max(rgb) - min(rgb) >= BUNT_MIN:
            yield colorsys.rgb_to_hsv(*rgb)[0] * 360


def fremde_farben(text, wurzel):
    """[(Nummer des Schritts, Farbe)] für jede Farbe aus FARBTOENE, die ein Schritt verspricht und die in der Seite nirgends
    steht (Welle S134, Kit-BL-828). Leer, wo sie auch von woanders kommen kann: aus einem Bild, einem Emoji oder einer
    gerechneten Farbe. Was in „…“ oder Backticks steht, ist ein Name auf der Seite, und ein Satz, der sagt, dass die Farbe
    weg ist, verspricht sie nicht."""
    dateien = [p for p in (Path(wurzel) / kitpfade.produktivcode()).rglob("*") if p.is_file()]
    seite = "\n".join(_lesen(p) for p in dateien if p.suffix.lower() in (".css", ".html", ".js", ".php", ".svg"))
    if any(p.suffix.lower() in _BILDER for p in dateien) or _GERECHNET.search(seite):
        return []
    toene, fremd = list(_toene(seite)), []
    for nr, schritt in enumerate(punkte(text), 1):
        saetze = re.split(r"[.;!?]\s|\n", re.sub(r"`[^`]*`|„[^“”]*[“”]|\"[^\"]*\"", "", schritt))
        gesagt = " ".join(s for s in saetze if not _FARBE_WEG.search(s))
        for farbe, klein, von, bis, namen in FARBTOENE:
            wort = rf"\b(?:{farbe}(?:n?e[nrsm]?)?|[a-zäöü]*{klein}(?:n?e[nrsm]?|n|farben\w*|lich\w*)?)\b"
            if (re.search(wort, gesagt) and not any(von <= t <= bis for t in toene)
                    and not re.search(rf"\b(?:{namen})\b", seite, re.I)):
                fremd.append((nr, farbe))
    return fremd


def _nicht_ausfuehrbar(zeilen, wurzel):
    """Kit-BL-511: je Zeile, die mit ./<Datei> beginnt, deren Datei unter wurzel liegt und nicht ausführbar ist, ein
    Satz; ohne wurzel keiner."""
    saetze = []
    for z in zeilen if wurzel is not None else []:
        m = re.match(r"\./(\S+)", z)
        ziel = Path(wurzel) / m.group(1) if m else None
        if ziel is None or not ziel.is_file() or os.access(ziel, os.X_OK):
            continue
        so = SO_STARTEN.get(ziel.suffix)
        saetze.append(f"./{m.group(1)} endet mit Permission denied, die Datei ist nicht ausführbar; nimm den Aufruf "
                      "aus der README oder der Hilfe" + (f", etwa {so} {m.group(1)}" if so else ""))
    return saetze


def ohne_start(wurzel, pfade):
    """Welle S61 (Kit-BL-544): die Dateien in Python unter pfade (relativ zu wurzel), die main auf oberster Ebene
    haben, aber keinen Startblock if __name__ == "__main__": Ihr Aufruf `python3 <datei>` tut nichts. Im Feld legte der
    Berater so einen Aufruf als Schritt 1 vor, und der Mensch sah „Keine Reaktion und keine neue Datei“."""
    fehlt = []
    for rel in dict.fromkeys(pfade):
        if not str(rel).endswith(".py"):
            continue
        try:
            baum = ast.parse((Path(wurzel) / rel).read_text(encoding="utf-8", errors="replace"))
        except (OSError, SyntaxError, ValueError):
            continue
        hat_main = any(isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef)) and k.name == "main" for k in baum.body)
        hat_start = any(isinstance(k, ast.If) and "__main__" in ast.unparse(k.test) for k in baum.body)
        if hat_main and not hat_start:
            fehlt.append(rel)
    return fehlt


def aufgerufen(text):
    """Die Dateien .py, die die Schritte mit python oder python3 aufrufen, in ihrer Folge; seit S118 auch mit -m."""
    treffer = [m for zeilen in schritte(text) for z in zeilen
               for m in [re.match(r"(?:python3?|\S*/python3?)\s+(?:(\S+\.py)\b|-m\s+([\w.]+))", z)] if m]
    return [m.group(1) or m.group(2).replace(".", "/") + ".py" for m in treffer]


def pruefsatz(fehler):
    """Der Satz zu schritte_fehler, für stand und das Verb."""
    return (f"Die Schritte sind noch keine Handabnahme: {'; '.join(fehler)}. Schreib sie neu, als Aufrufe des "
            "Programms, wie der Mensch es benutzt, bevor du sie ihm vorlegst (Kit-BL-504).")


def ergebnis(wurzel, n):
    """(Buchstabe, Antwort) der Handabnahme nach Kaskade n; ("", "") ohne Datei oder Antwort."""
    try:
        text = (Path(wurzel) / datei(n)).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return "", ""
    wert = antwort(text)
    return buchstabe(wert), wert


def _angelegt(wurzel, plan):
    """Der Commit, der plan anlegte (Kurzhash), sonst ""."""
    return _git(wurzel, "log", "--format=%h", "--diff-filter=A", "--", plan).split("\n")[-1] if plan else ""


def geaendert(wurzel, plan):
    """Ob seit dem Commit, der plan anlegte, ein Commit den Produktivcode änderte."""
    von = _angelegt(wurzel, plan)
    return bool(von and _git(wurzel, "log", "-1", "--format=%h", f"{von}..HEAD", "--", kitpfade.produktivcode()))


def lm_aus(wurzel, n):
    """Welle S53 (Kit-BL-523): die Zeiten, in denen LM Studio aus war (lmzeiten), zwischen dem Commit vor der Antwort
    der Handabnahme nach Kaskade n und dem Commit, der sie trägt; ist sie noch nicht committet, zwischen dem letzten
    Commit und jetzt."""
    rel = datei(n)
    zuletzt = _git(wurzel, "log", "-1", "--format=%H %ct", "--", rel).split()
    if len(zuletzt) == 2:
        bis = datetime.fromtimestamp(int(zuletzt[1]))
        vor = _git(wurzel, "log", "-1", "--format=%ct", f"{zuletzt[0]}^")
    else:
        bis = datetime.now()
        vor = _git(wurzel, "log", "-1", "--format=%ct")
    if not vor.isdigit():
        return []
    return lmzeiten.zwischen(wurzel, datetime.fromtimestamp(int(vor)), bis)


def lage(wurzel, n=None):
    """Die Lage der Handabnahme nach Kaskade n (Vorgabe: die höchste mit Doc) als dict: n, plan, datei, noetig (ihr Doc
    liegt, seit ihrem Plan änderte sich der Produktivcode, und die Datei trägt keine Antwort), buchstabe und antwort,
    umfasst (die Kaskaden mit Doc nach der letzten Handabnahme mit A, B oder ?, bis n) und befund (die Antwort, wenn
    jene B war), bis (deren Kaskade, sonst 0) und angelegt (ob die Datei liegt). None, wenn n kein Doc hat oder es
    keine Kaskade mit Doc gibt. Seit Welle S53 (Kit-BL-523) bei B auch lm_aus: die Zeiten, in denen LM Studio
    während der Handabnahme aus war."""
    zu = geschlossene(wurzel)
    if n is None and zu:
        n = max(zu)
    if n not in zu:
        return None
    b, wert = ergebnis(wurzel, n)
    bis, befund = 0, ""
    for k in zu:
        kb, kw = ergebnis(wurzel, k) if k < n else ("", "")
        if kb in GEPRUEFT:
            bis, befund = k, (ohne_buchstabe(kw) if kb == "B" else "")
    pfad = Path(wurzel) / datei(n)
    return {"n": n, "plan": zu[n], "datei": datei(n), "noetig": not b and geaendert(wurzel, zu[n]),
            "buchstabe": b, "antwort": wert, "umfasst": [k for k in zu if bis < k <= n], "befund": befund,
            "bis": bis, "angelegt": pfad.exists(),
            "schritte_fehler": [] if b or not pfad.exists() else schritte_fehler(_lesen(pfad), wurzel),  # BL-504, 511
            # Welle S53 (Kit-BL-523); seit S61 (Kit-BL-545) nur, wenn das Programm ein Modell anspricht
            "lm_aus": lm_aus(wurzel, n) if b == "B" and lmzeiten.programm_nutzt_modell(wurzel) else []}


_ADRESSE = re.compile(r"https?://(?:localhost|127\.0\.0\.1)(?::\d+)?(?:/[\w./?=&%-]*)?")


def ansehen(wurzel):
    """Womit der Mensch das Programm bei seiner letzten Handabnahme gestartet hat, als Satz für den Berater (Welle S124,
    Kit-BL-784): der erste Befehl unter „## Schritte“ und die Adresse, die dort steht. "" ohne einen Befehl. Nach einem
    Frank-Fix nannte der Berater nur Commits; ansehen konnte es sich nur, wer den Befehl noch wusste."""
    for n in sorted(geschlossene(wurzel), reverse=True):
        text = _lesen(Path(wurzel) / datei(n))
        befehle = [z for block in schritte(text) for z in block]
        if not befehle:
            continue
        adresse = _ADRESSE.search(_unter_schritte(text))
        return (f"Sag ihm dazu, wie er es sich ansieht. Bei seiner letzten Handabnahme ({datei(n)}) startete er im "
                f"Terminal des Projekts: {befehle[0]}"
                + (f" und öffnete {adresse.group(0)} im Browser; ist die Seite dort noch offen, lädt er sie nur neu"
                   if adresse else "") + ".")
    return ""


def umfang(h):
    """„Kaskade 7“ oder „Kaskade 1 bis 7“ für die Kaskaden, die h umfasst."""
    k = h["umfasst"] or [h["n"]]
    return f"Kaskade {k[0]}" if len(k) == 1 else f"Kaskade {k[0]} bis {k[-1]}"


def zeile(h):
    """Die Zeile für stand: was die Handabnahme nach Kaskade n sagt."""
    if h["buchstabe"]:
        was = {"A": "A, passt", "B": "B, etwas stimmt nicht", "C": "C, später"}.get(h["buchstabe"], "beantwortet")
        return f"Handabnahme nach Kaskade {h['n']}: {was} — „{ohne_buchstabe(h['antwort'])[:160]}“ ({h['datei']})"
    if not h["noetig"]:
        return f"Handabnahme nach Kaskade {h['n']}: nicht nötig, der Produktivcode blieb seit ihrem Plan gleich."
    da = "liegt ohne Antwort" if h.get("angelegt") else "noch nicht angelegt"
    fehler = h.get("schritte_fehler")
    return (f"Handabnahme nach Kaskade {h['n']}: offen, umfasst {umfang(h)} ({h['datei']} {da})."
            + (f" {pruefsatz(fehler)}" if fehler else ""))


def schritt(h, vor=None, leer=False):
    """Schritt 5 für stand: die Handabnahme nach Kaskade h["n"]. Mit vor (die Nummer der nächsten Kaskade, die schon
    begonnen, aber noch keine Stufe gebaut hat) wartet diese auf sie. Mit leer (der Arbeitsbaum ist leer) ist alles
    davor committet (Welle S124, Kit-BL-783)."""
    n = h["n"]
    if vor:
        anfang = (f"Schritt 5 von Kaskade {n} fehlt noch: die Handabnahme. Kaskade {vor} hat noch keine Stufe gebaut "
                  "und wartet darauf, denn der Mensch probiert aus, was gebaut ist, bevor die nächste Kaskade baut "
                  "(Kit-BL-487). Was von ihr schon daliegt, bleibt liegen.")
    else:
        anfang = (f"Schritt 5: die Handabnahme nach Kaskade {n}. Der Mensch probiert aus, was gebaut ist, bevor die "
                  "nächste Kaskade beginnt (Kit-BL-487). "
                  + ("Doc, Fragen und .budget-ledger sind committet; hast" if leer else
                     "Doc, Fragen und .budget-ledger vorher committen, falls nicht committet; hast")
                  + " du ihm noch nicht vorgelegt, was Antwort 5 offen lässt, tust du das zuerst.")
    return (anfang + f" Sie umfasst {umfang(h)}. Dann fährst du selbst werkbank.py handabnahme, wie stand, ohne "
            "Freigabe; dem Menschen gibst du diesen Befehl nicht (Kit-BL-491). Es legt "
            f"{h['datei']} an, macht aus deinen Schritten den Leitfaden, öffnet ihn dem Menschen und gibt dir die "
            "Nachricht an ihn (Kit-BL-754). Nur das Programm des Projekts startest du nicht: "
            "Ausprobieren tut es der Mensch. Seine Antwort (A passt, B etwas stimmt nicht, C später) trägst du wörtlich "
            "mit werkbank.py handabnahme --antwort ein, und das Kit committet sie (Kit-BL-774); fügt er statt dessen "
            "ein, was er sieht (Text oder Bild), liest du A oder B daraus (Kit-BL-580). Erst danach "
            + (f"geht Kaskade {vor} weiter, mit dem Schritt, den stand dann nennt." if vor
               else "der Auftrag der nächsten Kaskade."))


# Welle S53 (Kit-BL-522, Kit-BL-523): Die Handabnahme von Kaskade 13 lief, während LM Studio aus war (der Owner hatte
# den Berater beendet, damit kein Modell geladen sei); der Berater schlug auf ihr B die nächste Kaskade vor, „selbst
# wenn der Server läuft“. stand liest die Zeiten aus Dateien und sagt es auch nach einem Neustart.
LM_AUS_SATZ = ("Während der Handabnahme war LM Studio aus: {fenster} (Kit-BL-523). Lief sein Versuch in dieser Zeit "
               "und braucht sein Programm LM Studio, fand es keinen Server; sein B zeigt dann nur, wie es ohne LM "
               "Studio läuft. Bevor du darauf etwas beheben lässt, fragst du ihn mit einer Frage "
               "(Kit-BL-522): **A** — es soll auch gehen, wenn LM Studio ganz aus ist, so wie eben; **B** — es "
               "reicht, wenn LM Studio läuft: Er probiert es noch einmal und beendet dich dafür nicht.")


def nachsatz(h):
    """Der Satz nach Schritt 4, wenn die Handabnahme beantwortet ist: B nennt den Befund, für Frank oder für den
    nächsten Auftrag (Welle S118, Kit-BL-756), C sagt, dass die nächste Handabnahme diese Kaskade mit umfasst; sonst
    leer. Seit Welle S53 (Kit-BL-523) nennt B auch die Zeiten, in denen LM Studio während der Handabnahme aus war."""
    if h["buchstabe"] == "B":
        return (f" Die Handabnahme nach Kaskade {h['n']} fand: „{ohne_buchstabe(h['antwort'])[:300]}“ Hat Frank "
                "es noch nicht behoben, schlägst du ihn als A vor (Frank-Fix), wenn es ein Fehler an einer Stelle "
                "ist, den ein Test zeigen kann (Kit-BL-756). Sonst beginnt der Auftrag der nächsten Kaskade damit: "
                "als A empfohlen, sein Satz wörtlich unter Lage (Kit-BL-487)."
                + (" " + LM_AUS_SATZ.format(fenster=lmzeiten.satz(h["lm_aus"])) if h.get("lm_aus") else ""))
    if h["buchstabe"] == "C":
        return (f" Die Handabnahme nach Kaskade {h['n']} steht aus (C, später): Die nächste umfasst auch diese "
                "Kaskade (Kit-BL-487).")
    return ""


def vorlage(h):
    """Der Inhalt der Datei, die werkbank.py handabnahme anlegt."""
    return (f"# Handabnahme nach Kaskade {h['n']}\n\n"
            f"Umfasst: {umfang(h)}\n\n"
            "Der Mensch probiert aus, was gebaut ist, bevor die nächste Kaskade beginnt (Kit-BL-487). Unter Schritte "
            "schreibt der Berater, was er ausprobiert; unter Ergebnis seine Antwort wörtlich, den Buchstaben vorn: A "
            "(passt), B (etwas stimmt nicht, sein Satz) oder C (später). Fügt er ein, was er sieht (Text oder Bild), "
            "steht vorn der Buchstabe, den der Berater daraus liest, und dahinter, was er darin sieht.\n\n"
            "## Schritte\n\n"
            "## Ergebnis\n\n"
            f"{ANTWORT}\n")


def _lesen(pfad):
    try:
        return Path(pfad).read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    except OSError:
        return ""


def kopf(text):
    """Die Zeilen des Kopfs eines Auftrags (bis zur ersten Zeile ---) als dict, so nachsichtig wie planer."""
    werte = {}
    for z in text.split("\n---\n", 1)[0].split("\n"):
        m = re.fullmatch(r"\**([A-Za-zÄÖÜäöü]+)\**:?\s*\**\s+(.+)", z.strip())
        if m:
            werte[m.group(1)] = m.group(2).strip()
    return werte


def abschnitt(text, titel, zeilen=None):
    """Die Zeilen des Abschnitts „## <titel>…“ ohne Leerzeilen, höchstens zeilen (None: alle); [] ohne ihn."""
    m = re.search(rf"^## {re.escape(titel)}[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return [z.rstrip() for z in (m.group(1) if m else "").split("\n") if z.strip()][:zeilen]


def produkt_dateien(wurzel, plan):
    """Die Dateien im Produktivcode, die seit dem Commit anders sind, der plan anlegte; was er löschte, zählt nicht
    (Welle S134, Kit-BL-813)."""
    von = _angelegt(wurzel, plan)
    namen = (_git(wurzel, "diff", "--name-only", "--diff-filter=d", von, "HEAD", "--", kitpfade.produktivcode())
             if von else "")
    return [z for z in namen.split("\n") if z]


def agents(wurzel):
    """Die Zeilen Zweck, Produktivcode und Auslieferung der Tabelle in AGENTS.md: [(Was, Wert)]."""
    werte = []
    for z in _lesen(Path(wurzel) / "AGENTS.md").split("\n"):
        m = re.fullmatch(r"\|\s*(Zweck|Produktivcode|Auslieferung)\s*\|\s*(.*?)\s*\|", z.strip())
        if m:
            werte.append((m.group(1), m.group(2)[:200]))
    return werte


def _nummer(werte):
    """Die Kaskade aus der Angabe: eine Zahl oder ein Pfad mit kaskade-<N>; sonst None."""
    for wert in werte or []:
        m = re.fullmatch(r"\d+", wert) or re.search(r"kaskade-(\d+)", wert)
        if m:
            return int(m.group(1) if m.groups() else m.group(0))
    return None


def _noch_keine_app(wurzel, h):
    """Welle S92 (Kit-BL-396): Fehlt main.dart noch, startet nichts, und der Mensch hat nichts auszuprobieren. Die
    Antwort C steht dann gleich in der Datei: Die nächste Handabnahme umfasst auch diese Kaskade, und stand geht
    weiter. Das Diagramm bekommt er trotzdem zu sehen."""
    start = f"{kitpfade.produktivcode()}/main.dart"
    ziel = wurzel / h["datei"]
    text = _lesen(ziel) if ziel.exists() else vorlage(h)
    grund = f"C — Die App startet noch nicht ({start} fehlt); die nächste Handabnahme umfasst auch diese Kaskade."
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text(text.replace(ANTWORT, f"{ANTWORT} {grund}", 1) if ANTWORT in text
                    else f"{text.rstrip()}\n\n## Ergebnis\n\n{ANTWORT} {grund}\n", encoding="utf-8")
    import diagramm
    print(f"Handabnahme nach Kaskade {h['n']} (Kit-BL-487): Es gibt noch nichts auszuprobieren, die App startet noch "
          f"nicht ({start} fehlt). In {h['datei']} steht darum schon die Antwort C, später.")
    print(diagramm.zusammenfassung(diagramm.schreiben(wurzel, h["n"])))
    print()
    print("So gehst du vor:")
    print(f"1. Committen: git add {h['datei']} {diagramm.pfad()} && git commit -m \"docs(plan): Handabnahme nach "
          f"Kaskade {h['n']}\"")
    print("2. Sag dem Menschen in einem Satz, dass noch nichts zu sehen ist und warum. Zeig ihm, was gebaut ist: "
          f"{kitpfade.editor()} {diagramm.pfad()}, dann Strg+K V; grün ist, was neu ist.")
    print(f"3. Schlag ihm als A vor, dass die nächste Kaskade die App startbar macht ({start} und eine erste Seite, "
          "die zeigt, was es schon gibt): Dann sieht und bedient er sie.")
    return EXIT_OK


# Welle S118 (Kit-BL-759): Dieser Absatz stand in jeder Anleitung. Für ein Programm, das mit LM Studio nichts zu tun
# hat, schrieb der Berater dem Menschen darum in Schritt 1: „LM Studio läuft dabei an, dein Modell ist geladen.“
MIT_LM_STUDIO = (" Es braucht LM Studio, darum schreibst du in Schritt 1, ob LM Studio dabei läuft: Solange du läufst, "
                 "ist es an und dein Modell geladen; beendet er dich, schaltet das Kit LM Studio ganz aus "
                 "(Kit-BL-522). Eine Voraussetzung, für die er dich beenden müsste (etwa: kein Modell geladen), "
                 "schreibst du nicht; soll das Programm auch ohne LM Studio gehen, sagt ein eigener Schritt, dass er "
                 "dich dafür vorher beendet.")


def braucht_lm_studio(wurzel):
    """Ob das Programm mit LM Studio spricht: sein Name, sein Befehl lms oder seine Adresse im Produktivcode."""
    return bool(_git(wurzel, "grep", "-ilE", r"(^|[^a-z])(lm[ _-]?studio|lms([^a-z]|$))|"
                     r"(localhost|127\.0\.0\.1):1234([^0-9]|$)", "--", kitpfade.produktivcode()))


def aufruf(h, was):
    """Der Aufruf des Verbs mit was dahinter, etwa --antwort A; die Nummer der Kaskade nur, wenn sie genannt war."""
    return " ".join([kitpfade.PYTHON, "team/werkbank/werkbank.py", "handabnahme", *h.get("genannt", []), was])


def _blatt(wurzel, h):
    """Der Text der Datei, sonst die Vorlage; ihr Ordner ist danach da."""
    ziel = wurzel / h["datei"]
    ziel.parent.mkdir(parents=True, exist_ok=True)
    return _lesen(ziel) if ziel.exists() else vorlage(h)


SCHRITTE_BEISPIEL = ("1. <was er tut: der Befehl allein in einem Codeblock, eine Eingabe oder ein Klick>\n"
                     "   <ein Satz, was er dann sieht>\n2. <der nächste Schritt>")
SATZ_BEISPIEL = "B — <sein Satz, wörtlich>"


def schritte_eintragen(wurzel, h):
    """--schritte mit den Schritten dahinter (Welle S121, Kit-BL-774): schreibt sie in die Datei. True, wenn sie jetzt
    dort stehen; ob sie passen, prüft main wie bei jedem Aufruf."""
    neu = kitpfade.eingabe()
    if not neu.strip() or neu.strip() == SCHRITTE_BEISPIEL:
        print("Hinter dem Aufruf steht kein Schritt. Es ist nichts eingetragen. So geht es, in einem Aufruf:")
        print("```\n" + kitpfade.mit_text(aufruf(h, "--schritte"), SCHRITTE_BEISPIEL) + "\n```")
        return False
    (wurzel / h["datei"]).write_text(mit_schritten(_blatt(wurzel, h), neu), encoding="utf-8", newline="\n")
    return True


def antwort_eintragen(wurzel, h, worte):
    """--antwort <Buchstabe>, sein Satz dahinter (Welle S121, Kit-BL-774): schreibt die Antwort des Menschen in die Datei
    und committet sie mit dem Diagramm. True, wenn sie jetzt dort steht."""
    import diagramm  # erst hier geladen: diagramm nutzt dieses Modul
    wert = " ".join(worte).strip()
    if not wert or re.fullmatch(r"[Bb]\W*", wert):  # sein Satz kommt mit dem Text dahinter
        dahinter = kitpfade.eingabe().strip()
        wert = dahinter if buchstabe(dahinter) in ("A", "B", "C") or not wert else f"{wert[0].upper()} — {dahinter}"
    wert = re.sub(rf"\A{_ANTWORT.pattern}\s*", "", wert.strip(), flags=re.I)
    b = buchstabe(wert)
    if b not in ("A", "B", "C") or wert == SATZ_BEISPIEL or (b == "B" and not re.search(r"\w", wert[wert.upper().find("B") + 1:])):
        was = ("Zu B gehört sein Satz, was nicht stimmt." if b == "B" else
               "Vorn steht der Buchstabe: A (passt), B (etwas stimmt nicht) oder C (später).")
        print(f"{was} Es ist nichts eingetragen. So geht es, in einem Aufruf:")
        print(f"```\n{aufruf(h, '--antwort A')}\n```")
        print("```\n" + kitpfade.mit_text(aufruf(h, "--antwort"), SATZ_BEISPIEL) + "\n```")
        return False
    (wurzel / h["datei"]).write_text(mit_antwort(_blatt(wurzel, h), wert), encoding="utf-8", newline="\n")
    pfade = [p for p in (h["datei"], diagramm.pfad()) if (wurzel / p).is_file()]
    fehler = kitpfade.committen(wurzel, pfade, f"docs(plan): Handabnahme nach Kaskade {h['n']}")
    print(f"Eingetragen in {h['datei']}" + (f", aber nicht committet: {fehler}" if fehler else " und committet."))
    return True


def main(werte=None, wurzel=None, schritte_neu=False, antwort_neu=None):
    """Das Verb werkbank.py handabnahme [<N>|<plan>]: legt die Datei an, wenn sie fehlt, und zeigt dem Berater, was er
    dem Menschen wie vorlegt. Mit schritte_neu und antwort_neu (die Worte hinter --antwort) trägt es vorher ein, was
    hinter dem Aufruf steht. Exit 0; Exit 2 ohne Kaskade mit Doc oder ohne Text."""
    wurzel = Path(wurzel or Path.cwd())
    h = lage(wurzel, _nummer(werte))
    if h is None:
        print("handabnahme: keine Kaskade mit Doc im Plan-Ordner (oder die genannte hat keins). Die Handabnahme folgt "
              "auf den Closeout, nach der Buchung der Kosten (Kit-BL-487).")
        return EXIT_AUFRUF
    n = h["n"]
    genannt = h["genannt"] = [str(n)] if _nummer(werte) else []
    if (antwort_neu is not None and (h["noetig"] or h["buchstabe"])) or (schritte_neu and h["noetig"]):
        if not (schritte_eintragen(wurzel, h) if antwort_neu is None else antwort_eintragen(wurzel, h, antwort_neu)):
            return EXIT_AUFRUF
        h = {**lage(wurzel, n), "genannt": genannt}
    import leitfaden  # erst hier geladen: leitfaden nutzt dieses Modul
    if h["buchstabe"]:
        leitfaden.erledigt(wurzel, h)  # Kit-BL-754
        print(zeile(h))
        print("Sie ist beantwortet; ist die Datei committet, nennt stand den nächsten Schritt." + nachsatz(h)
              + ("" if h["buchstabe"] in ("B", "C") else f" {ALLES}"))  # Welle S50 (Kit-BL-510)
        return EXIT_OK
    if not h["noetig"]:
        print(zeile(h) + " Die nächste Kaskade beginnt mit dem Auftrag.")
        return EXIT_OK
    if ohne_app(wurzel):  # Welle S92 (Kit-BL-396)
        return _noch_keine_app(wurzel, h)
    ziel = wurzel / h["datei"]
    neu = not ziel.exists()
    if neu:
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(vorlage(h), encoding="utf-8")
    print(f"Handabnahme nach Kaskade {n} (Kit-BL-487): Der Mensch probiert aus, was gebaut ist, bevor die nächste "
          "Kaskade beginnt.")
    print(f"Datei: {h['datei']} — " + ("eben angelegt." if neu else "liegt da, ohne Antwort."))
    passt = False
    if not neu and schritte(_lesen(ziel)):  # Welle S48 (Kit-BL-504): der zweite Aufruf prüft die Schritte
        fehler = schritte_fehler(_lesen(ziel), wurzel)  # Welle S50 (Kit-BL-511): auch, ob ./<Datei> startet
        passt = not fehler
        probe = ""
        if passt and wege.stack_oder_python(wurzel) == "pwsh":  # Welle S117 (Kit-BL-752)
            grund, funde = handprobe.probiere(wurzel, _unter_schritte(_lesen(ziel)))
            if funde:
                print("Das Kit hat die Schritte eben in einer Kopie selbst durchgespielt. An diesen Stellen steht etwas "
                      "anderes da, als du versprichst:")
                for f in funde:
                    print(f"- {f}")
                print(ANDERS)
                return EXIT_OK
            probe = (f" Selbst durchgespielt hat das Kit sie nicht ({grund}): Prüf jeden Text darin noch einmal am Code, an "
                     "einem Test oder am Auftrag, nie im Kopf (Kit-BL-752)." if grund else
                     " Das Kit hat sie eben in einer Kopie selbst durchgespielt, und alles steht da (Kit-BL-752).")
        print(pruefsatz(fehler) if fehler else f"Die Schritte passen (Kit-BL-504).{probe}")
    elif not neu:  # Welle S88 (Kit-BL-617): nie schweigen; im Feld hieß das für den Berater „ohne Beanstandung“
        print("Geprüft ist noch nichts: Unter „## Schritte“ steht kein Schritt. Schreib sie als nummerierte Liste "
              "(1. …), wie unten unter 1., und trag sie mit --schritte ein, wie unter 2. (Kit-BL-617).")
    # Welle S88 (Kit-BL-617): Passen die Schritte, steht hier nur noch, wie er sie vorlegt. Im Feld kamen bei jedem
    # Aufruf dieselben 9000 Zeichen, ohne ein Ergebnis; der Berater suchte es dreimal. Welle S118 (Kit-BL-754): Vorher
    # steht hier dafür nur, wie er sie schreibt; was er dem Menschen sagt, gibt es erst mit dem Leitfaden.
    zu = geschlossene(wurzel)
    dateien = produkt_dateien(wurzel, (zu.get(h["umfasst"][0]) if h["umfasst"] else "") or h["plan"])
    if not passt:
        print(f"Umfasst: {umfang(h)}; " + (f"die letzte Handabnahme war nach Kaskade {h['bis']}." if h["bis"]
                                           else "abgenommen ist bisher keine."))
        print("Was die Kaskaden zusagen (Zeile Auftrag):")
        for k in h["umfasst"]:
            werte_k = kopf(_lesen(wurzel / zu[k][:-3] / "auftrag.md")) if zu[k] else {}
            titel = werte_k.get("Plan", f"Kaskade {k}")[:120]
            print(f"- {titel}: {werte_k.get('Auftrag', '(kein Auftrag)')[:300]}")
        auftrag = _lesen(wurzel / h["plan"][:-3] / "auftrag.md")
        # Kit-BL-504: ohne die Zeilen „Geänderte Datei“, die nennen Tests, und ausprobiert wird das Programm
        schnitt = [z for z in abschnitt(auftrag, "Schnittstelle") if not re.match(r"[-*]\s*Geänderte Datei:", z.strip())]
        if schnitt:
            print(f"Schnittstelle (Auftrag von Kaskade {n}):")
            for z in schnitt[:SCHNITTSTELLE_ZEILEN]:
                print(f"  {z[:160]}")
            if len(schnitt) > SCHNITTSTELLE_ZEILEN:
                print(f"  … und {len(schnitt) - SCHNITTSTELLE_ZEILEN} Zeilen mehr: Lies sie in "
                      f"{h['plan'][:-3]}/auftrag.md, ehe du die Schritte schreibst.")
        menschen = " ".join(abschnitt(_lesen(wurzel / kitpfade.planordner() / f"kaskade-{n}-abschluss.md"),
                                      "0. Für Menschen", 12))
        if menschen:
            print(f"Für Menschen (Doc von Kaskade {n}): {menschen[:900]}")
        if dateien:
            print(f"Geändert im Produktivcode seit {umfang(h)}: " + ", ".join(dateien[:12])
                  + (f" und {len(dateien) - 12} weitere" if len(dateien) > 12 else ""))
    # Welle S61 (Kit-BL-544). Passen die Schritte, hat jede Datei darin ihren Startblock (schritte_fehler, Welle S118).
    kaputt = [] if passt else ohne_start(wurzel, [*dateien, *aufgerufen(_lesen(ziel))])
    if kaputt:
        print(f"Achtung (Kit-BL-544): {', '.join(kaputt)} hat main, aber keinen Startblock "
              f"(if __name__ == \"__main__\":); `{kitpfade.PYTHON} <datei>` tut darum nichts. Leg ihm so keine Schritte vor: Sag "
              "ihm in einem Satz, was fehlt, und schlag als A vor, dass die nächste Kaskade den Startblock nachträgt; "
              "dann trägst du B mit diesem Satz ein, das Kit committet es:\n```\n"
              + kitpfade.mit_text(aufruf(h, "--antwort"), "B — <der Satz>") + "\n```")
    if not passt:
        projekt = agents(wurzel)
        if projekt:
            print("Das Projekt (AGENTS.md): " + "; ".join(f"{was}: {wert}" for was, wert in projekt))
        if h["befund"]:
            print(f"Bei der letzten Handabnahme (nach Kaskade {h['bis']}) fand der Mensch: „{h['befund'][:300]}“ Prüf mit "
                  "ihm, ob das jetzt passt.")
    # Kit-BL-536 (Welle S58): das Diagramm des Programms, nach jeder Kaskade ausgebaut. Erst hier geladen: diagramm
    # nutzt dieses Modul (geschlossene, kopf, agents).
    import diagramm
    print(diagramm.zusammenfassung(diagramm.schreiben(wurzel, n)))
    if not passt:
        print()
        print("So gehst du vor:")
        print(f"1. Schreib höchstens {SCHRITTE_HOECHSTENS} Schritte, nummeriert (1. …), die der Mensch in einem "
              "eigenen Terminal im Ordner des Projekts macht: je Schritt ein Befehl in einer Zeile im Codeblock "
              "und ein Satz, was er sehen soll. Schritt 1 zeigt, wie er das Programm startet; zu jeder Zusage, die er am "
              "Programm sehen kann, ein Schritt. Jeder Befehl ruft das Programm so auf, wie der Mensch es benutzt, mit "
              "einer echten Eingabe; den Aufruf nimmst du aus der Hilfe des Programms, der README oder seinem Startblock "
              "(git grep -n), nie geraten. Rechnet das Programm etwas aus, nimmst du Eingabe und Ergebnis zusammen aus "
              "einem Test oder dem Auftrag, nie aus dem Kopf (Kit-BL-752). Keine Attrappe, kein Ordner aus mktemp, keine "
              "Variable der Tests, kein bash -c: Was nur eine Attrappe zeigt, etwa ein Fehler, den man am Rechner nicht "
              "herbeiführt, prüfen die Tests; das lässt du weg (Kit-BL-504). Das Programm des Projekts startest du nicht selbst: Es kann am Rechner etwas "
              "ändern, und sehen soll es der Mensch." + (MIT_LM_STUDIO if braucht_lm_studio(wurzel) else ""))
        print(SELTEN)  # Welle S83 (Kit-BL-601)
        if seite(wurzel):
            print(seite(wurzel))
        print("2. Trag sie in einem Aufruf ein, den Editor brauchst du dafür nicht: Das Kit prüft sie gleich. Passen "
              "sie, macht es daraus den Leitfaden, öffnet ihn dem Menschen im Editor und gibt dir die Nachricht an ihn. "
              "Bis dahin legst du ihm nichts vor (Kit-BL-504, Kit-BL-754, Kit-BL-774).")
        print("```\n" + kitpfade.mit_text(aufruf(h, "--schritte"), SCHRITTE_BEISPIEL) + "\n```")
        return EXIT_OK
    zahl, offen = leitfaden.schreiben(wurzel, h), leitfaden.oeffnen(wurzel)  # Welle S118 (Kit-BL-754)
    print(f"Leitfaden: {leitfaden.name(wurzel)} — eben geschrieben" + (
        " und beim Menschen im Editor geöffnet (Kit-BL-754)." if offen else " (Kit-BL-754)."))
    print("3. Schreib ihm genau diese Nachricht. Die Schritte stehen im Leitfaden, im Chat wiederholst du sie "
          "nicht; kein Befehl für das Kit und keine Frage zum Selbst-Fahren:")
    print(leitfaden.nachricht(wurzel, h, zahl, offen))
    # Welle S121 (Kit-BL-774): Bis dahin schrieb er sie mit dem Editor in die Datei und committete selbst.
    print("4. Seine Antwort trägst du wörtlich ein, den Buchstaben vorn; das Kit committet sie mit dem Diagramm "
          f"(Kit-BL-774). {ALLES} Passt alles:")
    print(f"```\n{aufruf(h, '--antwort A')} && {kitpfade.PYTHON} team/werkbank/werkbank.py stand\n```")
    print("   Sonst, auch bei C, mit seinem Satz:")
    print("```\n" + kitpfade.mit_text(aufruf(h, "--antwort"), SATZ_BEISPIEL) + "\n```")
    print(f"   {VERGLEICH}")  # Welle S77d (Kit-BL-580)
    print("   Will er mehr ausprobieren, etwa weitere Eingaben, trägst du alle Schritte noch einmal mit --schritte ein, "
          "die neuen dabei: Dann stehen sie, geprüft, im Leitfaden (Kit-BL-754).")
    # Welle S101: Bis dahin stand hier nur die nächste Kaskade, im Briefing des Beraters auch der Frank-Fix.
    print("5. Auf B schlägst du als A vor, wer es behebt: Frank gleich (Frank-Fix, Kit-BL-552), wenn es ein Fehler an "
          "einer Stelle ist, den ein Test zeigen kann; sonst die nächste Kaskade, sein Satz steht dann wörtlich in "
          "ihrem Auftrag unter Lage. Auf A oder C beginnt die nächste Kaskade mit dem Auftrag.")
    gesichert = datenbank.zur_handabnahme(wurzel)  # Welle S91
    if gesichert:
        print(f"   {gesichert}")
    return EXIT_OK
