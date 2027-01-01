"""Stufe 1 — Plankopf und Bereich der Kaskade."""
import os
import re
import subprocess
import sys
import time
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path

import bausteine
import bauauftrag
import lmrest
import lmsteuerung
import kitpfade
import openrouter
import protokoll
from modellwahl import kurzname


class AbschlussFalsch(Exception):
    """Falsche Eingabe (später Exit 3)."""


EXIT_FRAGEN_OFFEN = 7
KOPF_PFLICHT = ("Plan", "Stufen", "Typ", "RALPH_CAP", "BUDGET_EMPFEHLUNG_USD")


def kaskade(plan):
    """Die Zahl N aus dem Dateinamen team-kaskade-<N>-<rest>.md (im Kit auch ralph-kaskade-<N>-<rest>.md)."""
    name = plan.replace("\\", "/").rsplit("/", 1)[-1]
    m = re.fullmatch(r"(?:team|ralph)-kaskade-(\d+)-.+\.md", name)
    if not m:
        raise AbschlussFalsch(f"{plan} ist kein Plan einer Kaskade (team-kaskade-<N>-<name>.md)")
    return int(m.group(1))


def gebaute_stufen(wurzel, plan):
    """Wie viele Stufen von plan gebaut sind: die Commits mit einem Betreff feat(stufe…) seit dem Commit, der den Plan
    zuerst anlegte (so zählte stand schon; seit Welle S29 hier, für stand und werkbank.py verwerfen, Kit-BL-452).
    Ohne Git oder ohne diesen Commit 0."""
    def git(*args):
        r = subprocess.run(["git", "-C", str(wurzel), *args], capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        return r.stdout.strip() if r.returncode == 0 else ""
    von = git("log", "--format=%h", "--diff-filter=A", "--", plan).split("\n")[-1]
    if not von:
        return 0
    return sum(1 for s in git("log", "--format=%s", f"{von}..HEAD").split("\n") if s.startswith("feat(stufe"))


def kopf(text):
    """Zeilen bis zur ersten '---' als dict."""
    ergebnis = {}
    for zeile in text.split("\n"):
        if zeile == "---":
            break
        m = re.fullmatch(r"\*\*(.+?):\*\*\s*(.*)", zeile)
        if m:
            ergebnis[m.group(1)] = m.group(2).strip()
            continue
        if zeile.startswith("RALPH_CAP="):
            ergebnis["RALPH_CAP"] = zeile[len("RALPH_CAP="):].strip()
            continue
        if zeile.startswith("BUDGET_EMPFEHLUNG_USD="):
            ergebnis["BUDGET_EMPFEHLUNG_USD"] = zeile[len("BUDGET_EMPFEHLUNG_USD="):].strip()
    return ergebnis


def _parse(out):
    """Git-Log-Ausgabe in Einträge zerlegen (neueste zuerst)."""
    hash_re = re.compile(r"^[0-9a-f]{40}$")
    lines = out.split("\n")
    eintraege = []
    i = 0
    while i < len(lines):
        if hash_re.match(lines[i]):
            h = lines[i]
            ci = lines[i + 1]
            subject = lines[i + 2]
            j = i + 3
            body_lines = []
            while j < len(lines) and not hash_re.match(lines[j]):
                body_lines.append(lines[j])
                j += 1
            body = "\n".join(body_lines)
            if body:
                body += "\n"
            eintraege.append({"hash": h, "ci": ci, "subject": subject, "body": body})
            i = j
        else:
            i += 1
    return eintraege


def commits(wurzel, plan):
    """Commits der Kaskade, älteste zuerst."""
    n = kaskade(plan)
    fmt = "%H%n%ci%n%s%n%B"

    # Alle Commits (neueste zuerst)
    out_all = bausteine.git(wurzel, "log", "--format=" + fmt)
    alle = _parse(out_all)

    # Commits, die plan anfassten
    out_plan = bausteine.git(wurzel, "log", "--format=%H", "--follow", "--", plan)
    plan_hashes = set(out_plan.split())
    if not plan_hashes:
        raise AbschlussFalsch(f"{plan} steht in keinem Commit: erst den Plan committen")

    # Commits, die den Plan der nächsten Kaskade ANLEGTEN (nicht jeder, der ihn berührt)
    plaene = kitpfade.planordner()  # Welle S5c: der Plan-Ordner aus TEAM_PLAN_ORDNER
    out_next = bausteine.git(wurzel, "log", "--format=%H", "--diff-filter=A", "--",
                             f"{plaene}/team-kaskade-{n + 1}-*.md", f"{plaene}/ralph-kaskade-{n + 1}-*.md")
    next_hashes = set(out_next.split())

    # Umkehren: älteste zuerst
    alle.reverse()

    # Start: erster (ältester) Commit, der plan anfasst
    start = None
    for i, e in enumerate(alle):
        if e["hash"] in plan_hashes:
            start = i
            break
    if start is None:
        raise AbschlussFalsch(f"{plan}: Der Commit, der den Plan anlegte, liegt nicht auf diesem Zweig")

    # Ende: erster Commit nach start, der den nächsten Kaskadenplan anfasst
    end = len(alle)
    for i in range(start + 1, len(alle)):
        if alle[i]["hash"] in next_hashes:
            end = i
            break

    return [
        {"hash": alle[i]["hash"], "zeit": alle[i]["ci"][:16],
         "betreff": alle[i]["subject"], "nachricht": alle[i]["body"]}
        for i in range(start, end)
    ]


def _trailer(nachricht, feld):
    for zeile in nachricht.split("\n"):
        m = re.fullmatch(rf"Werkbank-{re.escape(feld)}: (.*)", zeile)
        if m:
            return m.group(1).strip()
    return None


def _zahl_de(s):
    s = s.strip()
    if "." in s:
        return s.replace(".", ",")
    return format(int(s), ",d").replace(",", ".")


def stufen(wurzel, plan):
    eintraege = []
    for c in commits(wurzel, plan):
        m = re.fullmatch(r"feat\(stufe(\d+)\): (.+)", c["betreff"])
        if not m:
            continue
        n = int(m.group(1))
        titel = m.group(2)
        commit = c["hash"][:7]

        trailer_modell = _trailer(c["nachricht"], "Modell")

        if trailer_modell is None:
            eintraege.append({
                "stufe": n, "commit": commit, "zeit": c["zeit"], "titel": titel,
                "modell": "Ralph", "versuche": "—", "sekunden": "—",
                "token": "—", "abnahme": "—", "weg": "Cloud",
            })
            continue

        modell_werte = [v.strip() for v in trailer_modell.split(",")]
        modell = ", ".join(kurzname(v) for v in modell_werte)
        if all(v.startswith("lokal/") for v in modell_werte):
            weg = "lokal"
        elif all(v.startswith("openrouter/") for v in modell_werte):
            usd = _trailer(c["nachricht"], "USD")
            weg = f"OpenRouter, {usd.replace('.', ',')} USD" if usd else "OpenRouter"
            ohne = _trailer(c["nachricht"], "Ohne-Messung")
            if usd and ohne:
                weg += f" (ohne {ohne} Versuch(e) ohne Messung)"
        else:
            weg = "Cloud"

        versuche = _trailer(c["nachricht"], "Versuche") or "—"

        sekunden_raw = _trailer(c["nachricht"], "Sekunden")
        if sekunden_raw:
            m2 = re.fullmatch(
                r"([\d.]+) \(laden ([\d.]+), einlesen ([\d.]+), erzeugen ([\d.]+), pruefen ([\d.]+)\)",
                sekunden_raw,
            )
            if m2:
                sekunden = (f"{_zahl_de(m2.group(1))} "
                            f"({_zahl_de(m2.group(2))} / {_zahl_de(m2.group(3))} / "
                            f"{_zahl_de(m2.group(4))} / {_zahl_de(m2.group(5))})")
            else:
                sekunden = sekunden_raw
        else:
            sekunden = "—"

        token_raw = _trailer(c["nachricht"], "Token")
        if token_raw:
            m3 = re.fullmatch(r"prompt (\d+), ausgabe (\d+), denken (\d+)", token_raw)
            if m3:
                token = f"{_zahl_de(m3.group(1))} / {_zahl_de(m3.group(2))} / {_zahl_de(m3.group(3))}"
            else:
                token = token_raw
        else:
            token = "—"

        try:
            plan_obj = bauauftrag.lies(wurzel, plan, n)
        except bauauftrag.AuftragFalsch:
            abnahme = "Zaun nicht lesbar"
        else:
            fehler = []
            for ab in plan_obj.abnahme:
                try:
                    blob_ziel = bausteine.git(wurzel, "rev-parse", f"{commit}:{ab.ziel}").strip()
                except Exception:
                    blob_ziel = None
                try:
                    blob_quelle = bausteine.git(wurzel, "rev-parse", f"{commit}:{ab.quelle}").strip()
                except Exception:
                    blob_quelle = None
                if blob_ziel is None or blob_quelle is None or blob_ziel != blob_quelle:
                    fehler.append(ab.ziel)
            abnahme = "nein (" + ", ".join(fehler) + ")" if fehler else "ja"

        eintraege.append({
            "stufe": n, "commit": commit, "zeit": c["zeit"], "titel": titel,
            "modell": modell, "versuche": versuche, "sekunden": sekunden,
            "token": token, "abnahme": abnahme, "weg": weg,
        })
    return eintraege


def tabelle_stufen(eintraege):
    if not eintraege:
        return "Keine Stufen-Commits."
    zeilen = [
        "| Stufe | Commit | Weg | Modell | Versuche | Sekunden (laden / einlesen / erzeugen / prüfen) "
        "| Token (prompt / ausgabe / denken) | Abnahme gleich Vorlage |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for e in eintraege:
        zeilen.append(
            f"| {e['stufe']} {e['titel']} | `{e['commit']}` | {e['weg']} | {e['modell']} | {e['versuche']} "
            f"| {e['sekunden']} | {e['token']} | {e['abnahme']} |"
        )
    return "\n".join(zeilen)


def funde(wurzel, plan):
    ks = commits(wurzel, plan)
    if not ks:
        return []
    first_hash = ks[0]["hash"]
    last_hash = ks[-1]["hash"]

    diff = bausteine.git(wurzel, "diff", f"{first_hash}^", last_hash, "--", kitpfade.beutebuch())

    # HM-67: Nummern, die schon vor dem Bereich im Buch oder Archiv standen, zaehlen nicht mit.
    vorher = ""
    for datei in (kitpfade.beutebuch(), kitpfade.beutebuch_archiv()):
        try:
            vorher += bausteine.git(wurzel, "show", f"{first_hash}^:{datei}")
        except bausteine.BausteinFehler:
            pass
    schon = set(re.findall(r"^### HM-(\d+) ", vorher.replace("\r", ""), re.M))

    hmin = re.compile(r"^\+### HM-(\d+) — (.+)$")
    funde_list = []
    gesehen = set()
    for line in diff.replace("\r", "").split("\n"):
        m = hmin.match(line)
        if m and m.group(1) not in schon and m.group(1) not in gesehen:
            gesehen.add(m.group(1))
            funde_list.append((m.group(1), m.group(2).strip()))

    buecher = []
    for datei in (kitpfade.beutebuch(), kitpfade.beutebuch_archiv()):
        pfad = wurzel / datei
        if pfad.exists():
            buecher.append(pfad.read_text(encoding="utf-8").replace("\r", "").split("\n"))

    felder = (("- **Angreifer**: ", "angreifer"), ("- **Schweregrad**: ", "schweregrad"),
              ("- **Status**: ", "status"))
    result = []
    for nummer, titel in funde_list:
        werte = {k: "—" for _, k in felder}
        kopf = f"### HM-{nummer} — "
        for zeilen in buecher:
            start_idx = next((i for i, z in enumerate(zeilen) if z.startswith(kopf)), None)
            if start_idx is None:
                continue
            for z in zeilen[start_idx + 1:]:
                if z.startswith("### "):
                    break
                for vorsatz, key in felder:
                    if z.startswith(vorsatz):
                        werte[key] = z[len(vorsatz):].strip()
            break
        result.append({"nummer": f"HM-{nummer}", "titel": titel, **werte})
    return result


def tabelle_funde(eintraege):
    if not eintraege:
        return "Keine Funde."
    zeilen = [
        "| Fund | Von | Schwere | Status | Titel |",
        "|---|---|---|---|---|",
    ]
    for e in eintraege:
        zeilen.append(
            f"| {e['nummer']} | {e['angreifer']} | {e['schweregrad']} | {e['status']} | {e['titel']} |"
        )
    return "\n".join(zeilen)


def kosten(wurzel, kaskade):
    path = wurzel / (os.environ.get("TEAM_LEDGER") or ".budget-ledger")
    if not path.exists():
        return []
    lines = path.read_text(encoding="utf-8").split("\n")
    result = []
    for line in lines:
        if not line.strip():
            continue
        fields = [f.strip() for f in line.split(" | ")]
        if len(fields) < 6:
            continue
        if fields[1] == str(kaskade):
            result.append((fields[5], fields[2], fields[3]))
    return result


def tabelle_kosten(eintraege):
    zeilen = [
        "| Rolle | USD | Auth |",
        "|---|---|---|",
    ]
    hat_ralph = False
    summe = 0.0
    for rolle, usd, auth in eintraege:
        zeilen.append(f"| {rolle} | {usd.replace('.', ',')} | {auth} |")
        if rolle == "ralph":
            hat_ralph = True
        summe += float(usd)
    if not hat_ralph:
        zeilen.append("| Bau | lokal | \u2014 |")
    summe_str = f"{summe:.4f}".replace(".", ",")
    zeilen.append(f"| Summe | {summe_str} | |")
    return "\n".join(zeilen)


# Skizze H, Welle S6 — der Rueckkanal als Pflicht: Der Closeout verlangt im Abschluss-Doc die Zeile
# „Kit-Meldungen dieser Kaskade:“ (gemeldet, abgelegt oder keine; Entscheid des Owners vor S6). Die Fragen-Datei
# traegt sie vorn, vorbelegt mit „keine“, wenn keine Kit-Datei von team/.kit-stand abweicht; sonst ist sie offen.
KIT_ZEILE = "Kit-Meldungen dieser Kaskade"
KIT_ERKLAERUNG = "Was diese Kaskade ans Kit gemeldet hat: gemeldet (Datei), abgelegt (Datei) oder keine."


def _kit_stand():
    """kit_stand.py des Kits neben der Werkbank (../tools/; im Projekt team/tools/), sonst None."""
    werkzeuge = Path(__file__).resolve().parent.parent / "tools"
    if not (werkzeuge / "kit_stand.py").is_file():
        return None
    if str(werkzeuge) not in sys.path:
        sys.path.insert(0, str(werkzeuge))
    import kit_stand
    return kit_stand


def kit_vorbelegung(wurzel):
    """(Wert, Hinweis) fuer die Zeile der Kit-Meldungen: „keine“ ohne Hinweis, wenn keine Kit-Datei des Projekts
    von team/.kit-stand abweicht (oder es keine Liste gibt); sonst leer — offen — mit den abweichenden Dateien."""
    werkzeug = _kit_stand()
    liste = werkzeug.abweichungen(str(wurzel)) if werkzeug else None
    if not liste:
        return "keine", ""
    namen = ", ".join(rel for rel, _ in liste[:5]) + (" …" if len(liste) > 5 else "")
    return "", f"Abweichend von team/.kit-stand: {namen} — eine Aenderung am Kit gehoert ans Kit (kit-melden).\n"


def kit_block(wert="keine", hinweis=""):
    return f"{KIT_ZEILE}: {wert}\n{KIT_ERKLAERUNG}\n{hinweis}\n"


def kit_meldungen(text):
    """Der Wert der Zeile „Kit-Meldungen dieser Kaskade:“ vor dem ersten Abschnitt der Fragen-Datei: None ohne Zeile
    (eine Datei von vor Welle S6), "" offen."""
    for zeile in text.replace("\r\n", "\n").split("\n"):
        if zeile.startswith("## "):
            break
        if zeile.startswith(KIT_ZEILE + ":"):
            return zeile[len(KIT_ZEILE) + 1:].strip()
    return None


def fragen(n, auftrag, lokal=False, kit=("keine", "")):
    text = (
        f"# Fragen zum Abschluss von Kaskade {n}\n"
        "\n"
        "Die Antwort kommt unter die Zeile \u201eAntwort:\u201c. Leer heißt offen.\n"
        "\n"
        + kit_block(*kit) +
        "## 1. Abnahme und Qualitäts-Gates\n"
        "\n"
        f"Auftrag: {auftrag}\n"
        "\n"
        "Je Punkt erfüllt oder nicht, mit Beleg; ohne Beleg ist es die Frage an den Menschen. Dazu die letzte volle Suite.\n"
        "\n"
        "Antwort:\n"
        "\n"
        "## 2. Bewertung des Bauwegs\n"
        "\n"
        "War der Weg das richtige Werkzeug? Was kostete mehr als erwartet?\n"
        "\n"
        "Antwort:\n"
        "\n"
        "## 3. Closeout-Funde\n"
        "\n"
        "Pflicht: Welche offenen Punkte hat dieser Lauf nebenbei eingelöst, und wer zitiert sie?\n"
        "\n"
        "Antwort:\n"
        "\n"
        "## 4. Release-Strategie\n"
        "\n"
        "Antwort:\n"
        "\n"
        "## 5. Offene operative Schritte\n"
        "\n"
        "Antwort:\n"
        "\n"
        "## 6. Für Menschen\n"
        "\n"
        "Zehn Sätze ohne Fachkürzel: Frage, gebaut, Überraschung, Kosten, offen.\n"
        "\n"
        "Antwort:\n"
    )
    if lokal:
        text = text[:text.index("\n## 6. Für Menschen\n")]
    return text


# Die Zeile „Antwort:“, auch klein oder fett (Welle S121, Kit-BL-774): Im Feld schrieb der Berater „antwort:“.
ANTWORT_ZEILE = re.compile(r" {0,3}\**antwort\**[ \t]*:\**", re.I)
_FRAGE = re.compile(r"## (\d+)\. .+")


def antworten(text):
    text = text.replace("\r\n", "\n")
    ergebnis = {}
    zeilen = text.split("\n")
    nr = None
    in_antwort = False
    teile = []
    for zeile in zeilen:
        m = _FRAGE.fullmatch(zeile)
        # Nur die nächste Zahl der Reihenfolge (1 bis 6, je einmal) trennt
        # Abschnitte; jede andere Zeile gehört zur Antwort (HM-62).
        if m and int(m.group(1)) == (nr or 0) + 1 and int(m.group(1)) <= 6:
            if nr is not None:
                ergebnis[nr] = "\n".join(teile).strip()
            nr = int(m.group(1))
            in_antwort = False
            teile = []
        elif nr is not None:
            beginn = ANTWORT_ZEILE.match(zeile)
            if beginn and not in_antwort:
                # Auch hinter dem Doppelpunkt (BL-670): Sonst bliebe „Antwort: Ja.“ offen, und niemand sagt, warum.
                in_antwort = True
                teile.append(zeile[beginn.end():])
            elif in_antwort:
                teile.append(zeile)
    if nr is not None:
        ergebnis[nr] = "\n".join(teile).strip()
    return ergebnis


def mit_ueberschriften(text):
    """(text, die Überschriften, die darin fehlten und jetzt wieder dastehen). Ohne ihre Überschrift zählt eine Antwort
    zur Frage davor (Kit-BL-741): Im Feld ersetzte der Berater eine Antwort samt ihrer Überschrift, in jeder von vier
    Kaskaden. Seit Welle S121 (Kit-BL-774) setzt das Kit sie selbst wieder ein, vor die zweite Zeile „Antwort:“ des
    Abschnitts davor; gibt es keine, kommt die Frage mit leerer Antwort hinter ihn."""
    zeilen, wieder_da = text.replace("\r\n", "\n").split("\n"), []
    vorlage = [z for z in fragen(0, "").split("\n") if not ANTWORT_ZEILE.match(z)]  # auch die Sätze unter den Fragen
    koepfe = {int(m.group(1)): m.group(0) for m in map(_FRAGE.fullmatch, vorlage) if m}

    def nummern():
        return {int(m.group(1)): i for i, m in reversed(list(enumerate(map(_FRAGE.fullmatch, zeilen)))) if m}

    for k in range(1, max([5, *(n for n in nummern() if n <= 6)]) + 1):
        da = nummern()
        if k in da:
            continue
        von = da.get(k - 1, -1) + 1
        bis = min((i for n, i in da.items() if n > k and i >= von), default=len(zeilen))
        stellen = [i for i in range(von, bis) if ANTWORT_ZEILE.match(zeilen[i])][1 if k > 1 else 0:]
        if stellen:
            i = stellen[0]
            while i > von and zeilen[i - 1] in vorlage:  # eine Leerzeile ist auch in der Vorlage
                i -= 1
            i += next(j for j, z in enumerate(zeilen[i:]) if z.strip())
            zeilen[i:i] = [koepfe[k], ""]
        else:
            while bis > von and not zeilen[bis - 1].strip():
                bis -= 1
            zeilen[bis:bis] = ["", koepfe[k], "", "Antwort:", ""]
        wieder_da.append(koepfe[k])
    return "\n".join(zeilen), wieder_da


def eintragen(text, nr, antwort):
    """Die Fragen-Datei mit antwort unter der Frage nr, statt dessen, was dort stand (Welle S121, Kit-BL-774). Was das
    Modell gern mitschreibt, fällt weg: die Überschrift der Frage und die Zeile „Antwort:“ davor. Eine Zeile, die wie
    die Überschrift einer Frage aussieht, rückt eine Stufe tiefer, sonst trennte sie die Antwort."""
    antwort = re.sub(rf"\A\s*#+[ \t]*{nr}\.[^\n]*\n+", "", antwort.replace("\r\n", "\n"))
    antwort = re.sub(rf"\A\s*{ANTWORT_ZEILE.pattern}", "", antwort, flags=re.I)
    antwort = re.sub(r"^## (?=\d+\. )", "### ", antwort, flags=re.M).strip()
    zeilen = text.replace("\r\n", "\n").split("\n")
    von = next(i for i, z in enumerate(zeilen) if (m := _FRAGE.fullmatch(z)) and int(m.group(1)) == nr)
    bis = next((i for i in range(von + 1, len(zeilen))
                if (m := _FRAGE.fullmatch(zeilen[i])) and int(m.group(1)) == nr + 1 <= 6), len(zeilen))
    ab = next((i for i in range(von + 1, bis) if ANTWORT_ZEILE.match(zeilen[i])), bis)
    davor = zeilen[:ab] if ab < bis or not zeilen[bis - 1].strip() else [*zeilen[:bis], ""]
    return "\n".join([*davor, "Antwort:", antwort, "", *zeilen[bis:]]) if bis < len(zeilen) else (
        "\n".join([*davor, "Antwort:", antwort]) + "\n")


def mit_kit_zeile(text, wert):
    """Die Fragen-Datei mit wert in der Zeile der Kit-Meldungen (KIT_ZEILE) vor der ersten Frage."""
    if kit_meldungen(text) is None:  # eine Datei von vor Welle S6
        return re.sub(r"^(?=## 1\. )", lambda m: kit_block(wert), text, count=1, flags=re.M)
    return re.sub(rf"^{re.escape(KIT_ZEILE)}:.*$", lambda m: f"{KIT_ZEILE}: {wert}", text, count=1, flags=re.M)


def anfrage_lokal(wurzel, plan, antworten):
    n = kaskade(plan)
    text = (wurzel / plan).read_text(encoding="utf-8")
    werte = kopf(text)
    thema = werte["Plan"]
    prefix = f"Kaskade {n} — "
    if thema.startswith(prefix):
        thema = thema[len(prefix):]
    auftrag = werte["Auftrag"]
    tabellen = "\n\n".join([
        tabelle_stufen(stufen(wurzel, plan)),
        tabelle_funde(funde(wurzel, plan)),
        tabelle_kosten(kosten(wurzel, n)),
    ])
    titel = [
        "Abnahme und Qualitäts-Gates",
        "Bewertung des Bauwegs",
        "Closeout-Funde",
        "Release-Strategie",
        "Offene operative Schritte",
    ]
    teile = []
    for i in range(1, 6):
        teile.append(f"{i}. {titel[i - 1]}:\n{antworten[i]}")
    antworten_text = "\n\n".join(teile)
    return auftrag_menschen(thema, auftrag, tabellen, antworten_text)


def _schreibe_ziel(ziel_path, text):
    """Schreibt das Ziel exklusiv (Modus "x"): Das Ziel wird nie überschrieben, auch nicht im Wettlauf."""
    ziel_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(ziel_path, "x", encoding="utf-8", newline="\n") as f:
            f.write(text)
    except FileExistsError:
        raise AbschlussFalsch(f"Abschluss-Doc gibt es schon: {ziel_path}")


def verb(plan, ziel=None, lokal=None):
    """Exit-Code für das Verb `abschluss`."""
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True, text=True,
        )
        if out.returncode != 0:
            raise AbschlussFalsch("Wurzel nicht gefunden")
        wurzel = Path(out.stdout.strip())
        # Im Kit (Welle S5c): werkbank.toml traegt keinen Weg mehr. Ohne Schalter gilt entfernt, wie in `Feld H`
        # und wie TEAM_WEG_ARCHITEKT im Kit: Den Abschnitt „Für Menschen“ schreibt der Architekt in der Sitzung;
        # mit --lokal das Modell — so ruft das Kit die Werkbank (TEAM_PROGRAMM_ABSCHLUSS).
        lokal = False if lokal is None else lokal

        n = kaskade(plan)

        plan_pfad = wurzel / plan
        if not plan_pfad.exists():
            raise AbschlussFalsch(f"Plan fehlt: {plan}")

        fehlt = [k for k in KOPF_PFLICHT + (("Auftrag",) if lokal else ())
                 if k not in kopf(plan_pfad.read_text(encoding="utf-8"))]
        if fehlt:
            raise AbschlussFalsch(f"Plankopf unvollständig, es fehlt: {', '.join(fehlt)}")

        if ziel is None:
            # Neben dem Plan (in `Feld H` fest unter plans/) — die Zone des Abschlusses im Kit (Welle S4, S5c).
            ziel_path = (wurzel / plan).parent / f"kaskade-{n}-abschluss.md"
        else:
            ziel_path = Path(ziel)
            if not ziel_path.parent.is_dir():
                raise AbschlussFalsch(f"Ordner fehlt: {ziel_path.parent}")
            eingang = Path(os.environ.get("WERKBANK_RAW") or "raw").resolve()
            ziel_ordner = ziel_path.parent.resolve()
            if ziel_ordner == eingang or eingang in ziel_ordner.parents:
                raise AbschlussFalsch(f"Ziel liegt im Eingang (nur lesen): {ziel_path}")

        if ziel_path.exists():
            # Welle S36 (Kit-BL-472): Im Feld lief abschluss ein zweites Mal, nachdem der erste Lauf das Doc
            # geschrieben hatte. Der Mensch meldete „exit 2“, und der Berater suchte sechs Minuten in den Logs: stand
            # zeigte als letzten Eintrag den grünen Lauf. Jetzt steht der Halt im Protokoll.
            protokoll.anhaengen(Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen"), art="abschluss", quelle=plan,
                                ergebnis="abgelehnt", exit=3,
                                grund="Abschluss-Doc gibt es schon: ein früherer Lauf schrieb es, dieser nichts")
            raise AbschlussFalsch(f"Abschluss-Doc gibt es schon: {ziel_path}. Ein früherer Lauf schrieb es, dieser "
                                  "schreibt nichts; weiter mit dem Schritt, den stand nennt")

        fragen_pfad = ziel_path.parent / (ziel_path.stem + "-fragen.md")

        if not fragen_pfad.exists():
            text = plan_pfad.read_text(encoding="utf-8")
            auftrag = kopf(text).get("Auftrag", "")
            fragen_pfad.parent.mkdir(parents=True, exist_ok=True)
            with open(fragen_pfad, "w", encoding="utf-8", newline="\n") as f:
                f.write(fragen(n, auftrag, lokal=lokal, kit=kit_vorbelegung(wurzel)))

        fragen_text = fragen_pfad.read_text(encoding="utf-8")
        if kit_meldungen(fragen_text) is None:
            # Eine Fragen-Datei von vor Welle S6: die Zeile vor Abschnitt 1 einfuegen, vorbelegt wie eine neue.
            marke = "\n## 1. "
            stelle = fragen_text.find(marke) + 1 if marke in fragen_text else len(fragen_text)
            neu = fragen_text[:stelle] + kit_block(*kit_vorbelegung(wurzel)) + fragen_text[stelle:]
            with open(fragen_pfad, "w", encoding="utf-8", newline="\n") as f:
                f.write(neu)
            fragen_text = neu
            print(f"Die Zeile {KIT_ZEILE} fehlte in {fragen_pfad} und wurde eingefügt (Welle S6).")
        if not lokal and not re.search(r"^## 6\. ", fragen_text, re.MULTILINE):
            # Datei stammt aus einem --lokal-Lauf (ohne Abschnitt 6): Abschnitt
            # anhängen, sonst wäre Frage 6 offen und nichts könnte sie füllen (HM-64).
            voll = fragen(n, "", lokal=False)
            abschnitt = voll[voll.index("## 6. Für Menschen\n"):]
            trenner = "" if fragen_text.endswith("\n") else "\n"
            with open(fragen_pfad, "a", encoding="utf-8", newline="\n") as f:
                f.write(trenner + "\n" + abschnitt)
            fragen_text = fragen_pfad.read_text(encoding="utf-8")
            print(f"Abschnitt 6 fehlte in {fragen_pfad} und wurde angehängt.")

        antw = antworten(fragen_text)

        offen = [i for i in range(1, 6 if lokal else 7) if not antw.get(i)]
        kit = kit_meldungen(fragen_text)
        if not kit:
            offen = [KIT_ZEILE] + offen
        if offen:
            print(f"Fragen offen: {', '.join(str(i) for i in offen)} in {fragen_pfad}")
            return EXIT_FRAGEN_OFFEN

        if lokal:
            erg = lokal_lauf(wurzel, plan, antw)
            if erg["code"] == 0:
                antw[6] = erg["text"]
                doc_text = doc(wurzel, plan, antw, fragen_pfad.name, kit_meldungen=kit)
                _schreibe_ziel(ziel_path, doc_text)
                print(f"Abschluss-Doc: {ziel_path}")
                return 0
            elif erg["code"] == 6:
                print(f"werkbank: abschluss: Text für Menschen nach 3 Versuchen nicht in Form: {'; '.join(erg['fehler'])}", file=sys.stderr)
                # Welle S7d: „nach drei Versuchen bleibt der Abschnitt offen“ — ohne --lokal hängt abschluss ihn an.
                print(f"werkbank: abschluss: Für Menschen bleibt offen: ohne --lokal hängt abschluss Abschnitt 6 an "
                      f"die Fragen-Datei; die Belege und die Form zeigt werkbank.py fakten {plan} 6", file=sys.stderr)
                return 6
            elif erg["code"] == 4:
                print(f"werkbank: abschluss: LM Studio: {'; '.join(erg['fehler'])}", file=sys.stderr)
                return 4
            else:
                return 130

        doc_text = doc(wurzel, plan, antw, fragen_pfad.name, kit_meldungen=kit)
        _schreibe_ziel(ziel_path, doc_text)
        print(f"Abschluss-Doc: {ziel_path}")
        return 0
    except AbschlussFalsch as e:
        print(f"werkbank: abschluss: {e}", file=sys.stderr)
        return 3
    except openrouter.OpenRouterFalsch as e:
        print(f"werkbank: abschluss: {e}", file=sys.stderr)
        return 3
    except ValueError as e:  # u. a. UnicodeDecodeError (Fragen-Datei in ANSI), Ledger-Zahl (HM-68)
        print(f"werkbank: abschluss: Eingabe nicht lesbar: {e}", file=sys.stderr)
        return 3
    except (bausteine.BausteinFehler, OSError) as e:  # git-Fehler, Schreibschutz (HM-68)
        print(f"werkbank: abschluss: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:  # Strg+C an jeder Stelle, auch vor dem try in lokal_lauf (HM-69)
        print("werkbank: abschluss: abgebrochen (Strg+C)", file=sys.stderr)
        return 130


def doc(wurzel, plan, antworten, fragen_name, kit_meldungen="keine"):
    n = kaskade(plan)
    text = (wurzel / plan).read_text(encoding="utf-8")
    werte = kopf(text)

    thema = werte["Plan"]
    prefix = f"Kaskade {n} — "
    if thema.startswith(prefix):
        thema = thema[len(prefix):]

    stufen_list = stufen(wurzel, plan)
    t_stufen = tabelle_stufen(stufen_list)
    t_funde = tabelle_funde(funde(wurzel, plan))
    t_kosten = tabelle_kosten(kosten(wurzel, n))

    if stufen_list:
        erste = stufen_list[0]["zeit"]
        letzte = stufen_list[-1]["zeit"]
        lauf = f"**Lauf:** Stufen-Commits {erste} bis {letzte}."
    else:
        lauf = "**Lauf:** keine Stufen-Commits."

    return (
        f"# Kaskade {n} — Abschluss-Protokoll\n\n"
        f"**Thema:** {thema}\n"
        f"**Plan:** `{plan}`, Stufen {werte['Stufen']}, "
        f"`RALPH_CAP={werte['RALPH_CAP']}`, "
        f"`BUDGET_EMPFEHLUNG_USD={werte['BUDGET_EMPFEHLUNG_USD']}`. **Typ:** {werte['Typ']}\n"
        f"{lauf}\n"
        f"**Erzeugt** mit `werkbank.py abschluss`: Tabellen aus Trailern, Beutebuch und Ledger; "
        f"Text aus `{fragen_name}`.\n"
        f"**{KIT_ZEILE}:** {kit_meldungen}\n\n"
        f"## 0. Für Menschen\n\n{antworten[6]}\n\n"
        f"## 1. Ist-Stand\n\n{t_stufen}\n\n"
        f"### Abnahme und Qualitäts-Gates\n\n{antworten[1]}\n\n"
        f"## 2. Bewertung des Bauwegs\n\n{antworten[2]}\n\n"
        f"## 3. Funde des Red Teams\n\n{t_funde}\n\n"
        f"## 4. Closeout-Funde\n\n{antworten[3]}\n\n"
        f"## 5. Echte Lauf-Kosten\n\n{t_kosten}\n\n"
        f"## 6. Release-Strategie\n\n{antworten[4]}\n\n"
        f"## 7. Offene operative Schritte\n\n{antworten[5]}\n"
    )


_KUERZEL_RE = re.compile(
    r"\b(?:z\.\s?B|d\.\s?h|u\.\s?a|u\.\s?U|i\.\s?d\.\s?R|s\.\s?o|s\.\s?u|o\.\s?ä|usw|etc|ca|bzw|vgl|Nr|evtl|ggf|inkl)\.",
    re.I)
# Pfad: Verzeichnistrenner mit Name und Endung, oder Laufwerk mit Rueckstrich (HM-66)
_PFAD_RE = re.compile(r"[\w.-]+/[\w./-]*\w\.\w{1,8}\b|\b[A-Za-z]:\\|\\[\w.-]+\\")
_LISTE_RE = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s", re.M)
# Denkmarke: <think>, </think>, auch abgeschnitten (HM-73)
_DENKMARKE_RE = re.compile(r"</?\s*(?:think|thinking|reasoning)\b", re.I)


def _ohne_kuerzel(text):
    """Text ohne Abkuerzungspunkte und Auslassungspunkte, damit sie keine Satzenden sind."""
    text = _KUERZEL_RE.sub(lambda m: m.group().replace(".", ""), text)
    text = text.replace("…", " ")
    return re.sub(r"([.!?])[.!?]+", r"\1", text)


def formfehler(text):
    """Die Liste der Formfehler, leer heißt in Form."""
    text = text.strip()
    fehler = []

    # Sätze
    saetze = len(re.findall(r"[.!?](?=\s|$)", _ohne_kuerzel(text)))
    if saetze < 3 or saetze > 10:
        fehler.append(f"S\u00e4tze: {saetze}")

    # Zeichen
    if len(text) > 2000:
        fehler.append(f"Zeichen: {len(text)}")

    # \u00dcberschrift
    if any(zeile.startswith("#") for zeile in text.split("\n")):
        fehler.append("\u00dcberschrift")

    # Hash
    hash_re = re.compile(r"\b[0-9a-f]{7,40}\b", re.I)
    for m in hash_re.finditer(text):
        w = m.group()
        if any(c.isdigit() for c in w) and any(c.isalpha() for c in w):
            fehler.append("Hash")
            break

    # Pfad
    if _PFAD_RE.search(text):
        fehler.append("Pfad")

    # Liste
    if _LISTE_RE.search(text):
        fehler.append("Liste")

    # Nummer
    if re.search(r"\b(?:HM|BL)[-\s]?\d", text, re.I):
        fehler.append("Nummer")

    # Denkmarke (HM-73): auch offen, ohne Schluss oder mitten im Text
    if _DENKMARKE_RE.search(text):
        fehler.append("Denkmarke")

    return fehler


# Welle S7d (Entscheid des Owners vor S7d, wörtlich „Zahlen prüfen (Recommended)“): In der zweiten Probe an K44
# nannte das Modell die Bauschritte „zwanzigundeinhalb Sekunden“, die Antworten sagten 27,5. Eine Zahl in Ziffern muss
# in den Antworten 1 bis 5 stehen, gerundet darf sie sein; über zwölf steht sie in Ziffern, sonst ließe sie sich nicht
# prüfen. Bis zwölf darf sie ein Wort sein, wie üblich.
_ZAHL_RE = re.compile(r"\d+(?:[.,]\d+)*")
_ZAHLWORT_RE = re.compile(
    r"\b(?:(?:ein|zwei|drei|vier|fünf|sechs|sieben|acht|neun)und)?"
    r"(?:zwanzig|dreißig|dreissig|vierzig|fünfzig|sechzig|siebzig|achtzig|neunzig)\w*"
    r"|\b(?:drei|vier|fünf|sech|sieb|acht|neun)zehn\w*"
    r"|\b(?:ein|zwei|drei|vier|fünf|sechs|sieben|acht|neun)?(?:hundert|tausend)\w*", re.I)


def _lesarten(zahl):
    """(Wert, Nachkommastellen) je Lesart einer Zahl in Ziffern: das Komma als Dezimalzeichen und der Punkt als
    Gliederung der Tausender, oder umgekehrt; eine Gliederung hat je Gruppe drei Ziffern."""
    lesarten = set()
    for dezimal, gliederung in ((",", "."), (".", ",")):
        ganz, _, nach = zahl.partition(dezimal)
        gruppen = ganz.split(gliederung)
        if dezimal in nach or gliederung in nach or any(len(g) != 3 for g in gruppen[1:]):
            continue
        lesarten.add((Decimal("".join(gruppen) + ("." + nach if nach else "")), len(nach)))
    return lesarten


def _gerundet(wert, stellen):
    try:
        return wert.quantize(Decimal(1).scaleb(-stellen), rounding=ROUND_HALF_UP)
    except InvalidOperation:
        return None


def zahlenfehler(text, belege):
    """Die Zahlen in text, die belege (die Antworten 1 bis 5) nicht tragen: je Zahl in Ziffern, die keine Zahl der
    Belege auf ihre Nachkommastellen gerundet ergibt, und je Zahl über zwölf in Worten ein Fehler. Leer heißt: alle
    getragen."""
    werte = {wert for zahl in _ZAHL_RE.findall(belege or "") for wert, _ in _lesarten(zahl)}
    fehler = [f"Zahl {zahl} steht nicht in den Antworten 1 bis 5" for zahl in dict.fromkeys(_ZAHL_RE.findall(text))
              if not any(_gerundet(wert, stellen) == lesart for lesart, stellen in _lesarten(zahl) for wert in werte)]
    fehler += [f"Zahl über zwölf in Worten: {wort}, in Ziffern schreiben"
               for wort in dict.fromkeys(m.group(0) for m in _ZAHLWORT_RE.finditer(text))]
    return fehler


def belege_der_antworten(antworten):
    """Die Antworten 1 bis 5 (dict Nummer → Text) als ein Text, die Belege für zahlenfehler."""
    return "\n\n".join(str(antworten.get(i) or "") for i in range(1, 6))


AUFTRAG_MENSCHEN = (
    "Du schreibst den Abschnitt \u201eF\u00fcr Menschen\u201c eines Abschluss-Protokolls: "
    "was die Frage war, was gebaut wurde, was \u00fcberrascht hat, was es gekostet hat "
    "und was offen ist. Leser ist ein Mensch ohne Fachk\u00fcrzel im Kopf.\n"
    "\n"
    "Regeln:\n"
    "- Drei bis zehn S\u00e4tze, zusammen h\u00f6chstens 2.000 Zeichen.\n"
    "- Keine \u00dcberschrift, keine Liste, keine Commit-Hashes, keine Dateipfade, "
    "keine Fund- oder Backlog-Nummern wie HM-53 oder BL-20.\n"
    "- Nur Fakten aus dem Material unten, nichts dazu erfinden.\n"
    "- Zahlen bis zwölf als Wort, größere in Ziffern; jede Zahl so, wie sie in den Antworten steht, gerundet "
    "darf sie sein. Was in Anführungszeichen steht, etwa eine Meldung des Programms, übernimmst du wörtlich, auch "
    "seine Zahlen.\n"
    # Welle S130 (Kit-BL-468): Im Feld stand hier „sechs Läufe mit fünf Hälten“ und „sechs von sieben Läufern“
    "- Kurze, einfache Sätze. Es heißt ein Lauf, zwei Läufe, nach zwei Läufen; ein Halt, zwei Halte, mit zwei "
    "Halten.\n"
    "- Antworte nur mit dem Text."
)


def auftrag_menschen(thema, auftrag, tabellen, antworten):
    """Auftragstext f\u00fcr den Abschnitt \u201eF\u00fcr Menschen\u201c."""
    return (
        AUFTRAG_MENSCHEN
        + "\n\n=== THEMA ===\n" + thema
        + "\n\n=== AUFTRAG ===\n" + auftrag
        + "\n\n=== TABELLEN ===\n" + tabellen
        + "\n\n=== ANTWORTEN ===\n" + antworten
        + "\n"
    )


# Welle S118 (Kit-BL-760): Zahlen bis zwölf schreibt das Modell als Wort, so verlangt es die Regel oben. Im Feld tat es
# das auch in einer Meldung des Programms: »Zu viele Namen: maximal zwölf.«; auf dem Bildschirm steht 12.
_ZITAT_RE = re.compile(r"(?<=»)[^»«\n]+(?=«)|(?<=„)[^„“\n]+(?=“)")
_WORT_BIS_ZWOELF = {wort: str(n) for n, wort in enumerate(
    "null eins zwei drei vier fünf sechs sieben acht neun zehn elf zwölf".split())}
_WORT_BIS_ZWOELF.update(dict.fromkeys(("ein", "eine", "einen", "einem", "einer", "eines"), "1"))
_WORT_BIS_ZWOELF_RE = re.compile(r"\b(?:" + "|".join(_WORT_BIS_ZWOELF) + r")\b", re.I)


def zitate_richten(text, material):
    """text, in dem jedes Zitat, das nur mit Ziffern statt Zahlwörtern im Material steht, diese Ziffern trägt."""
    def richten(m):
        zitat = m.group(0)
        ziffern = _WORT_BIS_ZWOELF_RE.sub(lambda w: _WORT_BIS_ZWOELF[w.group(0).lower()], zitat)
        return ziffern if zitat not in material and ziffern in material else zitat
    return _ZITAT_RE.sub(richten, text)


# Seit Welle S5a liegt sie in bauauftrag (abnahmetest brauchte sie vor abschluss); der Name bleibt hier.
wiederholung_menschen = bauauftrag.wiederholung_menschen

def menschen(url, modell, anfrage, belege=None):
    """Das lokale Modell schreibt den Abschnitt „Für Menschen", bis zu drei Versuche. Mit belege (den Antworten 1 bis
    5) zählt auch jede Zahl, die sie nicht tragen, als Fehler (zahlenfehler, Welle S7d)."""
    text = anfrage
    prompt_token = 0
    ausgabe_token = 0
    denk_token = 0
    einlesen_s = 0.0
    erzeugen_s = 0.0
    fehler = []
    versuche = 0

    for i in range(3):
        versuche += 1
        try:
            # Welle S5c (Entscheid des Owners, woertlich „Ja, wie plan (Recommended)“): mit dem Schalter
            # WERKBANK_OPENROUTER fragt abschluss OpenRouter statt LM Studio, wie plan und aushaertung.
            ergebnis = openrouter.auftrag(
                url, modell, text,
                max_tokens=bauauftrag.max_tokens(text, modell),
                denkstufe="medium",
            )
        except lmrest.AntwortUnbrauchbar as e:
            antwort = ""
            fehler = ["Antwort unbrauchbar"]
            if e.ergebnis is not None:
                prompt_token += e.ergebnis.prompt_token
                ausgabe_token += e.ergebnis.ausgabe_token
                denk_token += e.ergebnis.denk_token
                einlesen_s += e.ergebnis.einlesen_s
                erzeugen_s += e.ergebnis.erzeugen_s
            if versuche < 3:
                text = wiederholung_menschen(anfrage, antwort, fehler, modell)
            continue

        prompt_token += ergebnis.prompt_token
        ausgabe_token += ergebnis.ausgabe_token
        denk_token += ergebnis.denk_token
        einlesen_s += ergebnis.einlesen_s
        erzeugen_s += ergebnis.erzeugen_s

        antwort = zitate_richten(ergebnis.text.strip(), anfrage)
        fehler = formfehler(antwort) + (zahlenfehler(antwort, belege) if belege is not None else [])

        if not fehler:
            return {
                "text": antwort,
                "fehler": fehler,
                "versuche": versuche,
                "prompt_token": prompt_token,
                "ausgabe_token": ausgabe_token,
                "denk_token": denk_token,
                "einlesen_s": einlesen_s,
                "erzeugen_s": erzeugen_s,
            }

        if versuche < 3:
            text = wiederholung_menschen(anfrage, antwort, fehler, modell)

    return {
        "text": None,
        "fehler": fehler,
        "versuche": versuche,
        "prompt_token": prompt_token,
        "ausgabe_token": ausgabe_token,
        "denk_token": denk_token,
        "einlesen_s": einlesen_s,
        "erzeugen_s": erzeugen_s,
    }


def lokal_lauf(wurzel, plan, antworten):
    """Ladet das Modell, holt den Text „Für Menschen" und schreibt ein Protokoll."""
    start = time.monotonic()

    anfrage = anfrage_lokal(wurzel, plan, antworten)
    modell = bauauftrag.modell_fuer(anfrage)
    if modell is None:
        raise AbschlussFalsch("Anfrage zu groß")

    url = os.environ.get("WERKBANK_URL", lmsteuerung.VORGABE_URL)
    notizordner = os.environ.get("WERKBANK_NOTIZEN", "notizen")

    erg = None
    laden_s = 0.0
    code = 0
    text = None
    fehler = []

    try:
        with openrouter.sitzung(url, wurzel) as sitzung:
            laden_s = sitzung.modell(modell)
            erg = menschen(url, modell, anfrage, belege=belege_der_antworten(antworten))
            code = 0 if erg["text"] is not None else 6
            text = erg["text"]
            fehler = erg["fehler"]
    except (lmsteuerung.LmStudioFehler, lmrest.ServerNichtErreichbar, openrouter.OpenRouterWeg) as e:
        code = 4
        text = None
        fehler = [str(e)]
    except KeyboardInterrupt:
        code = 130
        text = None
        fehler = ["abgebrochen (Strg+C)"]

    sekunden = time.monotonic() - start

    ergebnis = "ok" if code == 0 else "fehler"
    if erg is not None:
        versuch = erg["versuche"]
        prompt_token = erg["prompt_token"]
        ausgabe_token = erg["ausgabe_token"]
        denk_token = erg["denk_token"]
        einlesen_s = erg["einlesen_s"]
        erzeugen_s = erg["erzeugen_s"]
    else:
        versuch = None
        prompt_token = None
        ausgabe_token = None
        denk_token = None
        einlesen_s = None
        erzeugen_s = None

    protokoll.anhaengen(
        Path(notizordner),
        art="abschluss",
        quelle=plan,
        modell=openrouter.name(modell),
        ergebnis=ergebnis,
        grund="; ".join(fehler) if code != 0 and fehler else None,
        exit=code,
        sekunden=sekunden,
        laden_s=laden_s,
        versuch=versuch,
        prompt_token=prompt_token,
        ausgabe_token=ausgabe_token,
        denk_token=denk_token,
        einlesen_s=einlesen_s,
        erzeugen_s=erzeugen_s,
    )

    return {"code": code, "text": text, "fehler": fehler}
