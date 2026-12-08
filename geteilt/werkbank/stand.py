"""Wo steht die laufende Kaskade — die Gedächtnisstütze des Beraters (Skizze H, Welle S7b; nach `pruefstand/stand.py`
aus `Feld H`, K40, Owner 2026-11-18). Ohne Modell, nur lesen, in einer Sekunde.

Aufruf aus der Wurzel des Projekts: python3 team/werkbank/werkbank.py stand

Druckt die Kaskade N des aktiven Plans (`.ralph-plan`), je Schritt des Ablaufs im Briefing, was es schon gibt (Auftrag,
Plan, Sequenz mit dem letzten Commit, gebaute Stufen, Fragen und Doc des Closeouts), dazu die offenen Funde im
Beutebuch, abweichende Kit-Dateien (Welle S6), den letzten Eintrag im Protokoll der Werkbank, den Arbeitsbaum, die
letzten Commits und den nächsten Schritt. In `Feld H` las die Stütze die Liste der Kaskaden in seiner Skizzen-Datei;
im Kit trägt `.ralph-plan` den Plan (Entscheid des Owners vor S7b: „Kit-Fassung nach Feld H (Recommended)“).
`.ralph-plan` entsteht erst mit der Sequenz; fehlt es, gilt der Plan zum Auftrag der höchsten Kaskade im Plan-Ordner
(Welle S7f, BL-392: In `Feld J` lag der Auftrag von Kaskade 1 committet, und stand nannte trotzdem Schritt 1).
Exit 0.
"""
import json
import os
import re
import subprocess
from pathlib import Path

import abschluss
import kitpfade

ENDGUELTIG = ("erledigt", "überholt")


def _git(wurzel, *args):
    r = subprocess.run(["git", "-C", str(wurzel), *args], capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    return r.stdout.strip() if r.returncode == 0 else ""


def commit(wurzel, pfad):
    """Der letzte Commit an pfad (Kurzhash, Zeit, Betreff), „nicht committet“ oder „nein“, wenn es ihn nicht gibt."""
    if not (Path(wurzel) / pfad).exists():
        return "nein"
    zeile = _git(wurzel, "log", "-1", "--format=%h %ad %s", "--date=format:%d.%m. %H:%M", "--", pfad)
    if not zeile:
        return "nicht committet"
    geaendert = _git(wurzel, "status", "--short", "--", pfad)
    return zeile[:100] + (" (geändert, nicht committet)" if geaendert else "")


def offene_funde(wurzel):
    """Je Fund im Beutebuch, der nicht erledigt oder überholt ist: (HM-<n>, Status)."""
    try:
        text = (Path(wurzel) / kitpfade.beutebuch()).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    funde, nummer = [], None
    for zeile in text.split("\n"):
        m = re.match(r"### (HM-\d+) — ", zeile)
        if m:
            nummer = m.group(1)
            continue
        m = re.match(r"- \*\*Status\*\*: (.*)", zeile)
        if m and nummer:
            if not m.group(1).strip().startswith(ENDGUELTIG):
                funde.append((nummer, m.group(1).strip()))
            nummer = None
    return funde


def letzter_eintrag():
    """Der letzte lesbare Eintrag im Protokoll der Werkbank (<Notizordner>/protokoll.jsonl), sonst None."""
    pfad = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen") / "protokoll.jsonl"
    try:
        zeilen = pfad.read_text(encoding="utf-8", errors="replace").strip().split("\n")
    except OSError:
        return None
    for zeile in reversed(zeilen):
        try:
            d = json.loads(zeile)
        except ValueError:
            continue
        if isinstance(d, dict):
            return d
    return None


def stufen_im_plan(text):
    return len(re.findall(r"^## Stufe \d+", text, re.M))


def naechster_schritt(plan, da, gebaut, im_plan, offen_fragen, kit_offen, n):
    """Der nächste Schritt laut Briefing (Abschnitt Ablauf einer Kaskade), nach dem, was es schon gibt."""
    auftrag = f"{plan[:-3]}/auftrag.md"
    if da["doc"]:
        return (f"Schritt 4: Doc und Fragen committen, dann bucht der Mensch die Kosten: team-status --rollen-abschluss "
                f"{n} <domaene>. Danach beginnt die nächste Kaskade mit dem Auftrag.")
    if da["fragen"]:
        if kit_offen or offen_fragen:
            was = ([abschluss.KIT_ZEILE] if kit_offen else []) + [f"Antwort {k}" for k in offen_fragen]
            return (f"Schritt 4: offen {', '.join(was)}; werkbank.py fakten {plan} zeigt die Belege der ersten offenen, "
                    "sie gleich schreiben, dann derselbe Aufruf.")
        return f"Schritt 4: alle Antworten stehen; der Mensch: architekt abschluss {plan} (schreibt das Doc)."
    if im_plan and gebaut >= im_plan:
        return f"Schritt 4: Closeout; der Mensch: architekt abschluss {plan} (legt die Fragen an)."
    if da["sequenz"]:
        return (f"Schritt 3: Die Sequenz fährt der Mensch ({plan[:-3]}/sequenz.md); gebaut sind {gebaut} von "
                f"{im_plan} Stufen.")
    if da["plan"]:
        return f"Schritt 3: Plan committen, falls nicht committet; dann der Mensch: architekt aushaertung {plan}"
    if da["auftrag"]:
        return f"Schritt 2: Auftrag committen, falls nicht committet; dann der Mensch: architekt plan {auftrag}"
    return "Schritt 1: der Auftrag dieser Kaskade."


def plan_zum_auftrag(wurzel):
    """Der Plan zum Auftrag der höchsten Kaskade im Plan-Ordner: <plan-ordner>/team-kaskade-<N>-<name>/auftrag.md
    gibt <plan-ordner>/team-kaskade-<N>-<name>.md, relativ zur Wurzel mit `/`; ohne Auftrag leer (BL-392)."""
    wurzel = Path(wurzel)
    beste = None
    for auftrag in (wurzel / kitpfade.planordner()).glob("team-kaskade-*-*/auftrag.md"):
        m = re.match(r"team-kaskade-(\d+)-", auftrag.parent.name)
        if m and (beste is None or int(m.group(1)) > beste[0]):
            beste = (int(m.group(1)), auftrag.parent)
    return "" if beste is None else beste[1].relative_to(wurzel).as_posix() + ".md"


def stand(wurzel):
    """Druckt den Stand (siehe oben) für das Projekt unter wurzel. Exit 0."""
    wurzel = Path(wurzel)
    zeiger = wurzel / ".ralph-plan"
    plan = zeiger.read_text(encoding="utf-8", errors="replace").strip().replace("\\", "/") if zeiger.is_file() else ""
    herkunft = "aus .ralph-plan"
    if not plan:
        plan = plan_zum_auftrag(wurzel)
        herkunft = ".ralph-plan fehlt; der Plan zum Auftrag der höchsten Kaskade"
    try:
        n = abschluss.kaskade(plan) if plan else None
    except abschluss.AbschlussFalsch:
        n = None
    if n is None:
        print(f"Kein aktiver Plan einer Kaskade in .ralph-plan ({plan or 'fehlt'}).")
        print("Nächster Schritt laut Briefing: Schritt 1: der Auftrag unter "
              f"{kitpfade.planordner()}/team-kaskade-<N>-<name>/auftrag.md.")
        return 0
    stamm = plan[:-3]
    pfade = {"auftrag": f"{stamm}/auftrag.md", "plan": plan, "sequenz": f"{stamm}/sequenz.md",
             "fragen": (Path(plan).parent / f"kaskade-{n}-abschluss-fragen.md").as_posix(),
             "doc": (Path(plan).parent / f"kaskade-{n}-abschluss.md").as_posix()}
    da = {k: (wurzel / p).exists() for k, p in pfade.items()}
    print(f"Kaskade {n}: Plan {plan} ({herkunft})")
    for k in ("auftrag", "plan", "sequenz"):
        print(f"{k.capitalize()} {pfade[k]}: {commit(wurzel, pfade[k])}")
    text = (wurzel / plan).read_text(encoding="utf-8", errors="replace") if da["plan"] else ""
    von = _git(wurzel, "log", "--format=%h", "--diff-filter=A", "--", plan).split("\n")[-1] if da["plan"] else ""
    betreffe = _git(wurzel, "log", "--format=%s", f"{von}..HEAD").split("\n") if von else []
    gebaut = sum(1 for s in betreffe if s.startswith("feat(stufe"))
    im_plan = stufen_im_plan(text)
    zustand = wurzel / ".ralph-state"
    naechste = zustand.read_text(encoding="utf-8", errors="replace").strip() if zustand.is_file() else "?"
    print(f"Stufen gebaut seit dem Plan: {gebaut} von {im_plan}; .ralph-state: {naechste}")
    offen_fragen, kit_offen = [], False
    if da["fragen"]:
        fragen_text = (wurzel / pfade["fragen"]).read_text(encoding="utf-8", errors="replace")
        antworten = abschluss.antworten(fragen_text)
        letzte = 6 if re.search(r"^## 6\. ", fragen_text, re.M) else 5
        offen_fragen = [k for k in range(1, letzte + 1) if not antworten.get(k, "").strip()]
        kit_offen = abschluss.kit_meldungen(fragen_text) == ""
    print(f"Closeout: Fragen {'ja' if da['fragen'] else 'nein'}"
          + (f" (offen: {', '.join(([abschluss.KIT_ZEILE] if kit_offen else []) + [str(k) for k in offen_fragen])})"
             if kit_offen or offen_fragen else "") + f", Doc {'ja' if da['doc'] else 'nein'}")
    for hm, status in offene_funde(wurzel):
        print(f"Offen im Beutebuch: {hm} ({status})")
    _wert, hinweis = abschluss.kit_vorbelegung(wurzel)
    if hinweis:
        print(f"Kit-Stand: {hinweis.strip()}")
    e = letzter_eintrag()
    if e:
        print(f"Letzter Eintrag im Protokoll: {e.get('zeit')} {e.get('art')} {e.get('ergebnis')} Exit {e.get('exit')} "
              f"{str(e.get('grund') or '')[:80]}")
    status = _git(wurzel, "status", "--short")
    print("Arbeitsbaum: " + ("leer" if not status else "nicht leer: " + "; ".join(status.split("\n")[:5])))
    print("Letzte Commits:")
    for zeile in _git(wurzel, "log", "--format=%h %s", "-3").split("\n"):
        if zeile:
            print(zeile[:110])
    print("Nächster Schritt laut Briefing: "
          + naechster_schritt(plan, da, gebaut, im_plan, offen_fragen, kit_offen, n))
    return 0
