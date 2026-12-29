"""Interview zum Techstack (BL-9): Fragen in einer Datei, Empfehlung nach festen Regeln, Entscheid in werkbank.toml."""
import re
import tomllib
from pathlib import Path

import abschluss
import kitpfade
import wege

# Im Kit unter dem Plan-Ordner aus TEAM_PLAN_ORDNER (Welle S5d; in `Feld H` fest plans/), beim Start gelesen wie
# die Pfade in frank.py.
DATEI = f"{kitpfade.planordner()}/techstack.md"
PLATTFORMEN = ("kommandozeile", "server", "browser", "desktop", "mobil", "daten")
STACKS = {
    "python": ("Python", ("kommandozeile", "server", "daten")),
    "csharp": ("C# (.NET)", ("kommandozeile", "server", "desktop", "mobil")),
    "typescript": ("TypeScript", ("kommandozeile", "server", "browser")),
    "java": ("Java", ("kommandozeile", "server", "desktop", "mobil")),
    "kotlin": ("Kotlin", ("server", "mobil")),
    "go": ("Go", ("kommandozeile", "server")),
    "rust": ("Rust", ("kommandozeile", "server")),
    "cpp": ("C++", ("kommandozeile", "desktop")),
    "powershell": ("PowerShell", ("kommandozeile",)),
    "dart": ("Dart (Flutter)", ("browser", "desktop", "mobil")),
    "flutter": ("Flutter", ("browser", "desktop", "mobil")),
}
ANDERE_NAMEN = {"c#": "csharp", "c++": "cpp"}
GETRAGEN = ("python", "powershell", "dart", "flutter")
STACK_IN_DER_DATEI = {"powershell": "pwsh"}  # Welle S111 (Kit-BL-387): so heißt die Sprache in werkbank.toml
GEWICHT = {"wenig": 1, "mittel": 2, "stark": 3}
BONUS_GETRAGEN = 3
PFLICHT = (1, 2, 3, 5)
KOPF = ("# Interview Techstack\n\nBis zur Zeile „## 1.“ schreibt das Programm, bei jedem Lauf neu. Deine Antwort "
        "kommt unter die Zeile „Antwort:“, leer heißt offen. Danach das Verb `interview` der Werkbank erneut "
        "aufrufen.\n\n")


class InterviewFalsch(Exception):
    """Antwort, Entscheid oder werkbank.toml passen nicht (Exit 3)."""


def fragen():
    """Die Fragen-Datei, wie der erste Lauf sie anlegt: sechs Abschnitte mit „Antwort:“ wie beim Abschluss."""
    return KOPF + (
        "## 1. Aufgabe\n\nWas soll das Projekt tun? Ein bis drei Sätze.\n\nAntwort:\n\n"
        f"## 2. Zielplattform\n\nGenau eine: {', '.join(PLATTFORMEN)}. server heißt Web-Dienst oder "
        "Schnittstelle, browser eine Oberfläche im Browser.\n\nAntwort:\n\n"
        "## 3. Sprachen und Kenntnis\n\nJe Sprache Name und Kenntnis, durch Komma getrennt, zum Beispiel "
        "`python 3, csharp 2`. Kenntnis: 0 nie benutzt, 1 lesen, 2 schreiben mit Hilfe, 3 sicher. Kennst du "
        f"keine, schreib keine. In der Liste: {', '.join(STACKS)}.\n\nAntwort:\n\n"
        "## 4. Vorlieben und Konzepte\n\nWas du gern nutzt oder meiden willst, Sprachen wie Konzepte. Es steht "
        "für deinen Entscheid da und zählt nicht in den Punkten. Leer heißt keine.\n\nAntwort:\n\n"
        "## 5. Gewicht\n\nWie stark zählt deine Kenntnis bei der Wahl? wenig, mittel oder stark.\n\nAntwort:\n\n"
        "## 6. Entscheid\n\nErst nach der Empfehlung oben: der Name eines Stacks aus der Liste, zum Beispiel "
        "`python`.\n\nAntwort:\n"
    )


def _wort(text):
    """Ein Wort aus einer Antwort: ohne Leerraum und Backticks am Rand, klein geschrieben."""
    return text.strip().strip("`").strip().lower()


def lesen(text):
    """Liest die Fragen-Datei. Gibt (daten, offen); offen sind die leeren Pflichtfragen aus PFLICHT.
    Formfehler kommen alle zusammen als InterviewFalsch."""
    antw = abschluss.antworten(text)
    offen = [n for n in PFLICHT if not antw.get(n)]
    fehler, kenntnis, unbekannt = [], {}, []
    plattform = _wort(antw.get(2, ""))
    if plattform and plattform not in PLATTFORMEN:
        fehler.append(f"2. Zielplattform {plattform!r} unbekannt, erlaubt: {', '.join(PLATTFORMEN)}")
    teile = [] if _wort(antw.get(3, "")) == "keine" else re.split(r"[,\n]", antw.get(3, ""))
    for teil in teile:
        teil = teil.strip()
        if not teil:
            continue
        m = re.fullmatch(r"(\S+)\s+([0-3])", teil)
        if not m:
            fehler.append(f"3. {teil!r} ist nicht Name und Kenntnis 0 bis 3")
            continue
        name = ANDERE_NAMEN.get(m.group(1).lower(), m.group(1).lower())
        if name in kenntnis or name in unbekannt:
            fehler.append(f"3. {name} doppelt")
        elif name in STACKS:
            kenntnis[name] = int(m.group(2))
        else:
            unbekannt.append(name)
    gewicht = _wort(antw.get(5, ""))
    if gewicht and gewicht not in GEWICHT:
        fehler.append(f"5. Gewicht {gewicht!r}, erlaubt: wenig, mittel, stark")
    entscheid = _wort(antw.get(6, ""))
    entscheid = ANDERE_NAMEN.get(entscheid, entscheid)
    if entscheid and entscheid not in STACKS:
        fehler.append(f"6. Entscheid {entscheid!r} nicht in der Liste: {', '.join(STACKS)}")
    if fehler:
        raise InterviewFalsch("; ".join(fehler))
    daten = {"aufgabe": antw.get(1, ""), "plattform": plattform, "kenntnis": kenntnis, "unbekannt": unbekannt,
             "vorlieben": antw.get(4, ""), "gewicht": gewicht, "entscheid": entscheid}
    return daten, offen


def empfehlung(daten):
    """Die Kandidaten der Zielplattform als Liste von (name, punkte, grund), die meisten Punkte zuerst, bei
    Gleichstand wie in STACKS. Punkte: Kenntnis mal Gewicht, dazu BONUS_GETRAGEN, wenn die Werkbank den Stack
    trägt."""
    faktor = GEWICHT[daten["gewicht"]]
    liste = []
    for name, (_, plattformen) in STACKS.items():
        if daten["plattform"] not in plattformen:
            continue
        k = daten["kenntnis"].get(name, 0)
        punkte = k * faktor
        grund = f"Kenntnis {k} mal Gewicht {faktor}"
        if name in GETRAGEN:
            punkte += BONUS_GETRAGEN
            grund += f", die Werkbank trägt ihn (plus {BONUS_GETRAGEN})"
        else:
            grund += ", die Werkbank trägt ihn noch nicht (am Prüfstand ungemessen)"
        liste.append((name, punkte, grund))
    return sorted(liste, key=lambda z: -z[1])


def kopf_mit_empfehlung(daten, liste):
    """Der Teil vor der Zeile \u201e## 1.\u201c, wenn alle Pflichtfragen beantwortet sind: KOPF und die Empfehlung."""
    zeilen = ["## Empfehlung", "",
              f"Zielplattform {daten['plattform']}, Gewicht {daten['gewicht']}. Punkte: Kenntnis mal Gewicht "
              f"(wenig 1, mittel 2, stark 3), dazu {BONUS_GETRAGEN}, wenn die Werkbank den Stack trägt. Vorlieben "
              "und Konzepte zählen nicht in den Punkten.", ""]
    for i, (name, punkte, grund) in enumerate(liste, 1):
        zeilen.append(f"{i}. {STACKS[name][0]} (`{name}`): {punkte} Punkte; {grund}.")
    if daten["unbekannt"]:
        zeilen += ["", "Nicht in der Liste, zählt nicht: " + ", ".join(daten["unbekannt"]) + "."]
    return KOPF + "\n".join(zeilen) + "\n\n"


def kopf_ersetzen(text, neuer_kopf):
    """Ersetzt alles vor der ersten Zeile \u201e## 1. …\u201c durch neuer_kopf; ab dort bleibt der Text, Zeilenenden als LF."""
    zeilen = text.replace("\r\n", "\n").split("\n")
    for i, zeile in enumerate(zeilen):
        if re.fullmatch(r"## 1\. .+", zeile):
            return neuer_kopf + "\n".join(zeilen[i:])
    raise InterviewFalsch(f"{DATEI}: die Zeile \u201e## 1. …\u201c fehlt")


EIGENER_KOMMENTAR = "# vom Interview (BL-9); werkbank.py interview schreibt diese Tabelle neu"


def tabelle(daten):
    """Die Tabelle [techstack] als TOML-Text, nur aus Namen in STACKS, PLATTFORMEN, GEWICHT und Zahlen 0 bis 3."""
    paare = ", ".join(f"{n} = {daten['kenntnis'][n]}" for n in STACKS if n in daten["kenntnis"])
    return ("[techstack]\n"
            f"{EIGENER_KOMMENTAR}\n"
            f'stack = "{STACK_IN_DER_DATEI.get(daten["entscheid"], daten["entscheid"])}"\n'
            f'plattform = "{daten["plattform"]}"\n'
            f'gewicht = "{daten["gewicht"]}"\n'
            f"kenntnis = {{{paare}}}\n")


def _toml(text):
    """werkbank.toml als dict; kaputt laut als InterviewFalsch."""
    try:
        return tomllib.loads(text)
    except tomllib.TOMLDecodeError as e:
        raise InterviewFalsch(f"{wege.DATEI} nicht lesbar: {e}")


def eintragen(wurzel, daten):
    """Schreibt [techstack] nach werkbank.toml: eine alte Tabelle [techstack] fällt weg, alles andere bleibt
    (Zeilenenden als LF). Ohne Datei steht nur [techstack] darin: Im Kit traegt werkbank.toml keinen Weg (Welle S5d;
    in `Feld H` kam [wege] mit der Vorgabe dazu)."""
    p = Path(wurzel) / wege.DATEI
    if p.exists():
        try:
            alt = p.read_text(encoding="utf-8-sig")
        except (UnicodeDecodeError, OSError) as e:
            raise InterviewFalsch(f"{wege.DATEI} nicht lesbar: {e}")
        _toml(alt)
    else:
        alt = ""
    # Alles bis zum nächsten Tabellenkopf gehört zu [techstack] (TOML), auch nach Leerzeile oder Kommentar (HM-101).
    # Leerzeilen/Kommentare dort warten auf die nächste Zeile: folgt ein Schlüssel, fallen sie mit ihm weg;
    # folgt ein Kopf, bleiben sie stehen, sie gehören dem nächsten Kopf (HM-100).
    behalten, drin, zeichenkette, wartend = [], False, None, []
    for zeile in alt.replace("\r\n", "\n").split("\n"):
        if zeichenkette is None:
            st = zeile.strip()
            if st.startswith("["):
                if drin:
                    behalten += [w for w in wartend if w.strip() != EIGENER_KOMMENTAR]
                wartend = []
                drin = st == "[techstack]"
                if not drin:
                    behalten.append(zeile)
            elif drin:
                if st == "" or st.startswith("#"):
                    wartend.append(zeile)
                else:
                    wartend = []  # Schlüssel der alten Tabelle samt davorstehender Leerzeilen/Kommentare
            else:
                behalten.append(zeile)
        elif not drin:
            behalten.append(zeile)
        for marke in ('"""', "'''"):
            if zeile.count(marke) % 2 and zeichenkette in (None, marke):
                zeichenkette = None if zeichenkette == marke else marke
    rest = "\n".join(behalten).rstrip("\n")
    if "techstack" in _toml(rest):
        raise InterviewFalsch(f"{wege.DATEI}: techstack steht nicht als eigene Tabelle [techstack] da, "
                              "bitte von Hand entfernen")
    neu = (rest + "\n\n" if rest else "") + tabelle(daten)
    if _toml(neu).get("techstack", {}).get("stack") != STACK_IN_DER_DATEI.get(daten["entscheid"], daten["entscheid"]):
        raise InterviewFalsch(f"{wege.DATEI}: [techstack] nicht eintragbar")
    p.write_text(neu, encoding="utf-8", newline="\n")


def interview(wurzel):
    """Ein Lauf des Verbs im Ordner wurzel. Gibt (Exit-Code, Meldung): 7 heißt offen (Fragen angelegt, Fragen
    offen, Entscheid offen), 0 eingetragen. Formfehler und eine kaputte werkbank.toml kommen als InterviewFalsch,
    bevor etwas geschrieben ist."""
    p = Path(wurzel) / DATEI
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(fragen(), encoding="utf-8", newline="\n")
        return 7, f"Fragen angelegt: {DATEI}. Antworten unter „Antwort:“ eintragen, dann erneut aufrufen."
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (UnicodeDecodeError, OSError) as e:
        raise InterviewFalsch(f"{DATEI} nicht lesbar: {e}")
    kopf_ersetzen(text, "")  # Formfehler (fehlende Zeile ## 1.) zuerst, sonst meldet ein leerer Rest "Fragen offen" (HM-99)
    daten, offen = lesen(text)
    if offen:
        return 7, f"Fragen offen: {', '.join(str(n) for n in offen)} in {DATEI}"
    liste = empfehlung(daten)
    neu = kopf_ersetzen(text, kopf_mit_empfehlung(daten, liste))
    if daten["entscheid"]:
        eintragen(wurzel, daten)
    p.write_text(neu, encoding="utf-8", newline="\n")
    if not daten["entscheid"]:
        rang = "\n".join(f"  {i}. {STACKS[n][0]}: {punkte} Punkte" for i, (n, punkte, _) in enumerate(liste, 1))
        return 7, f"Empfehlung in {DATEI}:\n{rang}\nEntscheid unter 6. eintragen, dann erneut aufrufen."
    name = STACKS[daten["entscheid"]][0]
    return 0, (f"Entscheid {name}: werkbank.toml, Tabelle [techstack], eingetragen.\n"
               f"Für AGENTS.md, Zeile Technik: {name}")  # Kit-BL-420: im local kit keine CLAUDE.md
