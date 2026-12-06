#!/usr/bin/env bash
# Bahn: bash | Gegenstueck: marv.ps1
# marv.sh — Read-Only Red Team, Schwerpunkt Chaos/Regression.
# Duenner Wrapper: setzt Rolle + Auftrag, Rest macht redteam.sh.
#
# Aufruf: ./marv.sh [--lokal | --openrouter | --entfernt]
#         Der Zuruf ersetzt TEAM_WEG_MARV für diesen Lauf (BL-354, Welle
#         S3): lokal und openrouter sweepen mit dem Programm aus
#         TEAM_PROGRAMM_MARV, entfernt über die Agenten-CLI. Exit-Codes:
#         siehe team/redteam.sh. --hilfe zeigt diesen Kopf.
#
# BL-20: siehe harry.sh — der Default nennt keine Technologie mehr, sondern die
# Methode. Projektseitige Uebersteuerung: TEAM_REDTEAM_AUFTRAG_MARV in
# team.config.sh.
#
# BL-21: Der zweite Absatz ist neu und schliesst eine DIMENSION, nicht eine
# Stack-Luecke. Alle Rollenauftraege des Kits waren adversarisch (was kann ein
# Angreifer, was bricht bei Missbrauch); was der GEWOEHNLICHE Pfad kostet,
# fragte keiner. Feld-Beleg: ein Spiel zog 42 % CPU-Last bei 103 gruenen Tests
# — eine @property berechnete einen invarianten Wert ~600x je Frame neu. Harry
# hatte dieselbe Datei kurz zuvor gelesen und drei Zeilen darueber einen Fund
# gelandet; seine Frage zeigte auf Einlese-Robustheit, nicht auf Dauerkosten.
# Die Schwelle im Text ist Absicht: "das ginge schneller" ist unbegrenzt.
set -euo pipefail
cd "$(dirname "$0")"
export ROLLE="marv"
# BL-285: Die Konfiguration ZUERST laden. Der Grundauftrag steht in
# team.config.sh — und die Zeile darunter las ihn, bevor redteam.sh die
# Bibliothek und damit die Konfiguration lud. Ein Wert aus der Datei kam so
# NIE an, nur einer aus der Umgebung, und das ohne jedes Signal. Die
# pwsh-Bahn importiert das Modul vor dem Lesen und war nie betroffen.
# shellcheck source=team.config.sh disable=SC1091
[ -f ./team.config.sh ] && source ./team.config.sh
# BL-172: Hier steht nur noch der GRUNDAUFTRAG (oder der stackneutrale
# Default). Den Fokus haengt team/redteam.sh an — dort liegt die
# Bibliothek, und dort steht auch die Scope-Zeile, bei der Ersetzen
# richtig ist. Die beiden Faelle sollen nebeneinander sichtbar sein.
export AUFTRAG="${TEAM_REDTEAM_AUFTRAG_MARV:-Chaos/Regression — wirf dem Programm Steine in den Weg: kaputte, leere, riesige oder widerspruechliche Daten; Sonderzeichen und Encoding-Fallen; Zustaende in falscher Reihenfolge; abgebrochene Vorgaenge; alles, was ein ungeduldiger Anwender dreimal hintereinander tut. Pruefe ausserdem, was der GEWOEHNLICHE Pfad kostet: Wird Invariantes bei jedem Aufruf neu berechnet, waechst Arbeit mit einer Groesse, die nicht wachsen muesste? Melde das NUR, wenn der normale Betrieb asymptotisch mehr kostet als noetig — kein Feintuning. Diese Luecke liegt zwischen Korrektheit und Kosten und ist bei gruener Suite unsichtbar.}"
# shellcheck source=redteam.sh
source ./team/redteam.sh
