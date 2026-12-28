"""Was der Mensch für das ganze Projekt festlegt, kommt bei plan, Harry, Marv und Frank an (Skizze H, Welle S98,
Kit-BL-689).

DER ANLASS
    Sagt der Mensch „Ändere die Specs: Mobile First statt Web.“, trägt der Berater das seit Welle S95 in AGENTS.md ein
    (Kit-BL-686). Dort las es nur er: plan, die Prüfrollen und Frank kannten die Datei nicht, und der Berater sollte
    daran denken, es in jeden Auftrag zu schreiben. In der Probe mit dem lokalen Modell fehlte es gleich im ersten. Bei
    „immer große Schrift“ oder „überall Aufgabe, nie Posten“ hätte es erst der Mensch am fertigen Programm gemerkt.

WAS ES TUT
    Es liest unter ## Regeln in AGENTS.md, was nicht vom Kit stammt, und gibt es weiter, ohne dass jemand daran denken
    muss: plan als eigenen Abschnitt hinter dem Auftrag, so steht es auch im Plan; Harry und Marv neben dem, was
    bewusst so ist; Frank neben dem Fund. Eine Regel kostet im Fenster rund 40 Token; mehr als ZEICHEN Zeichen gehen
    nicht mit, dann sagt es, dass es noch mehr gibt.
"""
import re
from pathlib import Path

DATEI = "AGENTS.md"
# So beginnen die Regeln, die das Kit selbst anlegt (bootstrap/AGENTS.md.vorlage); sie gelten dem Berater, nicht dem
# Code
VOM_KIT = ("eine kaskade, eine verantwortung", "rollen, pläne und läufe startet der mensch",
           "fertig ist, was der prüfbefehl grün zeigt")
TITEL = "## Vorgaben für das ganze Projekt"
ZEICHEN = 3000


def regeln(wurzel):
    """Die Regeln des Menschen, je eine Zeile ohne Aufzählungszeichen; leer ohne die Datei oder ohne eigene Regel."""
    try:
        text = (Path(wurzel) / DATEI).read_text(encoding="utf-8-sig", errors="replace").replace("\r\n", "\n")
    except OSError:
        return []
    m = re.search(r"(?m)^## Regeln[^\n]*\n((?:(?!^## )[^\n]*(?:\n|\Z))*)", text)
    punkte = []
    for zeile in re.sub(r"<!--.*?-->", "", m.group(1) if m else "", flags=re.DOTALL).split("\n"):
        roh = zeile.strip()
        if not roh or roh.startswith(("#", "`" * 3)):
            punkte.append("")
        elif re.match(r"[-*+] |\d+[.)] ", roh) and not zeile.startswith(("   ", "\t")):
            punkte.append(re.sub(r"^(?:[-*+]|\d+[.)])\s+", "", roh))
        elif punkte:
            punkte[-1] = f"{punkte[-1]} {roh}".strip()
        else:
            punkte.append(roh)
    eigene = [p for p in punkte if p and not re.sub(r"[*_`]", "", p).lower().startswith(VOM_KIT)]
    return list(dict.fromkeys(eigene))


def _liste(wurzel):
    """Die Regeln als Aufzählung, höchstens ZEICHEN Zeichen; leer ohne."""
    zeilen, laenge = [], 0
    for regel in regeln(wurzel):
        laenge += len(regel) + 3
        if laenge > ZEICHEN:
            zeilen.append(f"- … (weitere stehen in {DATEI})")
            break
        zeilen.append(f"- {regel}")
    return "\n".join(zeilen)


def fuer_den_plan(wurzel):
    """Der Abschnitt hinter dem Auftrag, für plan und damit im Plan selbst; leer ohne Regel des Menschen."""
    liste = _liste(wurzel)
    return (f"{TITEL}\n\nDer Mensch hat sie festgelegt ({DATEI}), sie gelten in jeder Kaskade. Halte ein, was davon "
            f"den Code dieser Kaskade betrifft; was der Auftrag ausdrücklich anders sagt, geht vor.\n\n{liste}"
            if liste else "")


def fuer_die_pruefung(wurzel):
    """Der Abschnitt für Harry und Marv; leer ohne Regel des Menschen."""
    liste = _liste(wurzel)
    return ("\n=== WAS DER MENSCH FÜR DAS GANZE PROJEKT FESTGELEGT HAT ===\nWas ihm folgt, ist gewollt und kein Fund. "
            f"Verstößt die Änderung dagegen und kann ein Test es zeigen, ist es einer.\n{liste}\n" if liste else "")


def fuer_frank(wurzel):
    """Der Absatz neben dem Fund; leer ohne Regel des Menschen."""
    liste = _liste(wurzel)
    return f"Für das ganze Projekt hat der Mensch festgelegt, und der Fix hält es ein:\n\n{liste}\n\n" if liste else ""
