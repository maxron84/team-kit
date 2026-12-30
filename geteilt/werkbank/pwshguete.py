"""Die Mindestqualität für PowerShell (Skizze H, Welle S110, Kit-BL-387): feste Regeln der Werkbank, ohne Module.

Für Bash prüft der Bau mit shellcheck, für Python mit ruff (Welle S9c, guete.py). Für PowerShell gibt es
PSScriptAnalyzer, aber es gehört nicht zu PowerShell 7 und käme aus dem Netz; auch kennt es die Fehler nicht, an denen
das lokale Modell in der Probe scheiterte (Welle S109). Die Werkbank prüft darum selbst, am Syntaxbaum, den PowerShell
liefert (pwsh/pwshpruefer.ps1), und führt dabei nichts aus. Die Regeln nennen auch die Karten unter wissen/pwsh/ und die
Vorgabe des Planers:

    PWSH01  ein Typ oder ein Attribut, das es nicht gibt
    PWSH02  ein statisches Mitglied, das es nicht gibt ([Console]::ErrorEncoding)
    PWSH03  ein Befehl, den es weder in PowerShell noch im Projekt gibt
    PWSH04  ein Schalter, den ein Befehl nicht kennt; Schalter, die nicht zusammen gehen; zu viele Werte; F(1, 2)
    PWSH05  ein Kürzel statt des Befehls (%, ?, sort)
    PWSH06  ein Name, den PowerShell schon belegt ($input, eine Funktion wie ein Kürzel, eine Methode wie ihr Feld)
    PWSH07  $null rechts vom Vergleich; = und > in einer Bedingung
    PWSH08  ein leeres catch
    PWSH09  Text als Code (Invoke-Expression)
    PWSH10  exit in einer Funktion
    PWSH11  Bildschirm und Tastatur unter src/logik/ und src/daten/
    PWSH12  Zahlen aus Text, den niemand prüfte oder ohne Stil: aus "3,5" wird 35, aus "" wird 0
    PWSH13  ein Wert, der ungewollt in der Rückgabe landet ($liste.Add(1))
    PWSH14  "$name?" liest eine Variable name?
    PWSH15  eine Datei laden ohne $PSScriptRoot
    PWSH16  oben fehlt Set-StrictMode oder $ErrorActionPreference
    PWSH17  ein verschluckter Fehler beim Lesen oder Schreiben einer Datei
    PWSH18  ConvertTo-Json hinter einem Rohr oder ohne -Depth
    PWSH19  0..($liste.Count - 1) zählt bei einer leeren Liste rückwärts
    PWSH20  $treffer.Count nach einem Rohr ohne @(…)
    PWSH21  Anführungszeichen wie im Druck in einem Text
    PWSH22  Text vom Menschen oder ein Zeichen wie . als Muster hinter -match, -replace und -split
    PWSH23  ein Programm direkt im Produktivcode, das beim Start nichts tut: Der Wächter fehlt
    PWSH24  ein Tag mit Uhrzeit ($Heute = Get-Date): Der Geburtstag von heute liegt dann schon zurück
    PWSH25  ein Doppelpunkt am Ende einer Frage von Read-Host: Dort stehen dann zwei
    PWSH26  ein Menü, das ein Satz der Logik für den Menschen beendet: Um das switch fehlt das try (Welle S117, Kit-BL-749)

Aufruf wie ein Werkzeug: python3 pwshguete.py <datei.ps1> …; je Befund eine Zeile <datei>:<zeile>:<spalte>: <Regel>
<Meldung>, Exit 1 mit Befund, sonst 0. Eine Datei mit einem Syntaxfehler hat keinen Befund: Den meldet die Syntaxprüfung
vorher. Was die anderen Dateien im Produktivcode anlegen, kennt der Prüfer; liegt die Datei nicht im Projekt (guete.neue
prüft so ihren Stand von vorher), nennt GUETE_WURZEL dessen Ordner. Exit 2 ohne lesbare Datei oder ohne pwsh.
"""
import os
import sys
from pathlib import Path

import kitpfade
import pwshteile


def _lesen(pfad):
    return Path(pfad).read_text(encoding="utf-8-sig", errors="replace").replace("\r\n", "\n")


def ordner(pfad, produktivcode=None):
    """Der Ordner unter dem Produktivcode, in dem eine Datei liegt (logik, daten, oberflaeche); leer bei einem Programm
    direkt darin und bei einer Datei anderswo."""
    teile, src = Path(pfad).as_posix().split("/"), Path(produktivcode or kitpfade.produktivcode()).as_posix().split("/")
    return teile[len(src)] if teile[:len(src)] == src and len(teile) > len(src) + 1 else ""


def ist_programm(pfad, produktivcode=None):
    """Ob eine Datei direkt im Produktivcode liegt: Dort steht, was der Mensch startet."""
    return Path(pfad).parent.as_posix() == Path(produktivcode or kitpfade.produktivcode()).as_posix()


def andere(wurzel, pfad):
    """Die Texte der übrigen Dateien in PowerShell im Produktivcode eines Projekts, nach ihrem Pfad geordnet."""
    src = Path(wurzel) / kitpfade.produktivcode()
    return [_lesen(p) for p in sorted(src.rglob("*.ps1")) if p.relative_to(wurzel).as_posix() != Path(pfad).as_posix()]


def befunde(text, pfad="", rest=()):
    """Die Befunde einer Datei als (Zeile, Spalte, Regel, Meldung), nach Zeile und Spalte; rest sind die Texte der
    übrigen Dateien des Projekts. TeilFalsch, wenn pwsh fehlt."""
    bericht = pwshteile.pruefe(text, ordner=ordner(pfad), andere=list(rest), kopf=True)
    alle = [(b["zeile"], b["spalte"], b["regel"], b["meldung"]) for b in bericht["befunde"]]
    if ist_programm(pfad) and not bericht["syntax"] and pwshteile.tut_nichts(text):
        alle.append((max(1, text.rstrip("\n").count("\n") + 1), 1, "PWSH23",
                     "das Programm tut beim Start nichts: Unten fehlt der Wächter mit dem, was es tut, genau so: "
                     f"{pwshteile.WAECHTER} … }}"))
    return alle


def main(argv=None):
    """Prüft jede Datei aus argv (siehe oben)."""
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print("Aufruf: pwshguete.py <datei.ps1> …", file=sys.stderr)
        return 2
    hier, gefunden = Path.cwd().resolve(), False
    wurzel = Path(os.environ.get("GUETE_WURZEL") or hier).resolve()
    try:
        texte = {name: _lesen(name) for name in argv}
        for name, text in texte.items():
            ganz = Path(name).resolve()
            pfad = ganz.relative_to(hier).as_posix() if hier in ganz.parents else name
            for zeile, spalte, regel, meldung in befunde(text, pfad, andere(wurzel, pfad)):
                print(f"{name}:{zeile}:{spalte}: {regel} {meldung}")
                gefunden = True
    except OSError as e:
        print(f"pwshguete: {e.filename}: {e.strerror}", file=sys.stderr)
        return 2
    except pwshteile.TeilFalsch as e:
        print(f"pwshguete: {e}", file=sys.stderr)
        return 2
    return 1 if gefunden else 0


if __name__ == "__main__":
    kitpfade.ausgabe_utf8()
    sys.exit(main())
