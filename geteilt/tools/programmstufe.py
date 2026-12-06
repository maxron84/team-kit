#!/usr/bin/env python3
# Bahn: beide | Gegenstueck: keines (geteiltes Werkzeug, von beiden Bahnen gerufen)
"""programmstufe.py — baut eine Stufe mit einem konfigurierten Programm statt
der Agenten-CLI und prueft die Quittung am Diff (Kit-BL-352, Kit-BL-354
Ebene 1, Kit-BL-247 Punkt 4).

DIE LAGE
    Ein lokales Modell baut nicht ueber die Agenten-CLI, sondern ueber ein
    eigenes Programm — in `Feld H` die Werkbank (`werkbank.py bau <plan>
    <stufe>`). Der Loop rief je Stufe immer die CLI; eine lokal gebaute Stufe
    quittierte ein Mensch von Hand, `.ralph-state` eingeschlossen, und sie
    hinterliess kein Log. Im Ledger fehlte deshalb die Bauzeile von neunzehn
    Kaskaden (das Muster aus Kit-BL-4).

DER VERTRAG (Skizze H, entschieden 2026-12-03 und 2026-12-06)
    Steht `TEAM_WEG_RALPH` auf `lokal`, ruft der Loop je Stufe dieses Werkzeug
    statt der CLI. Exit 0 des Programms und mindestens ein neuer Commit sind
    die Quittung; ein Promise gibt es nicht. Jeder andere Ausgang haelt den
    Loop an (Exit 47), ohne Rueckfall auf die CLI und ohne Rollback. Die
    Abnahmetests schreibt der Architekt vorher; geprueft wird am Diff, dass
    das Programm sie nicht veraendert hat.

VORAB, OHNE AUFRUF (Exit 2)
    1. Der Befehl traegt `{plan}` und `{stufe}`.
    2. Unter `<planstamm>/stufe-<N>/` liegt im HEAD mindestens eine
       Abnahmequelle. Der Planstamm ist der Pfad der Plandatei ohne `.md`;
       die Quelle `<planstamm>/stufe-<N>/<ziel>` gehoert ins Repo unter
       `<ziel>`.
    3. Der Baum ist sauber bis auf Laufzeitartefakte (`TEAM_GUARD_LAUFZEIT`
       und `TEAM_GUARD_IGNORIERT` aus der Umgebung, sonst nur die
       Log-Ordner). Die Werkbank setzt ihren Baum nach einem Fehlschlag mit
       `reset --hard` zurueck — fremde Arbeit darin waere verloren.

DER LAUF
    Erst der Stub nach LOG (`team_versuch: "abgebrochen"`, wie beim
    CLI-Aufruf, Kit-BL-326): Endet der Lauf vorher, findet der Wiederanlauf
    ihn. Dann der Befehl in der Shell, in einer eigenen Prozessgruppe, mit
    Frist. Seine Ausgabe geht in die Nebendatei `<LOG ohne .json>.ausgabe`
    (nie `.json`: die Kostenwerkzeuge lesen jedes `*.json` der Log-Ordner)
    und laufend auf die Konsole. Gemessen wird die Wanduhrzeit. Ein Abbruch
    (Strg+C, Signal) reicht das Signal an das Programm weiter und laesst den
    Stub stehen.

DIE QUITTUNG (alle Bedingungen, sonst Exit 47)
    Exit 0; HEAD ist weitergerueckt, auf dem Stand vor der Stufe; der Baum ist
    sauber; keiner der neuen Commits aendert etwas unter
    `<planstamm>/stufe-<N>/`; jede Quelle steht im HEAD byte-gleich unter
    ihrem Ziel.

DAS ERGEBNIS
    Nach LOG, im Format eines CLI-Ergebnisses, damit die Leser in kosten.py es
    nehmen: `type: result`, `subtype`, `total_cost_usd`, `duration_ms`,
    `num_turns: 0`, `result` (die letzten Zeilen des Programms), dazu
    `team_weg` und `team_programm` (Befehl, Exit, Commits, Abnahmeziele,
    Grund). Traegt ein neuer Commit die Trailer `*-Modell:` und `*-Token:
    prompt P, ausgabe A[, denken D]`, stehen die Token als `modelUsage`
    darin; das Denken zaehlt in der Ausgabe schon mit
    (`completion_tokens`). Traegt er `*-USD:`, baute das Programm entfernt
    (die Werkbank schreibt den Trailer nur dann): `team_weg: "entfernt"`, der
    Betrag in `total_cost_usd`. Sonst `team_weg: "lokal"` und 0 USD. Ein
    Fehlschlag hinterlaesst keinen Commit und damit keinen Betrag — die
    Kosten eines gescheiterten entfernten Laufs stehen nur im Bericht des
    Programms.

DER CHANGELOG-EINTRAG (Verb `changelog`, Entscheid des Owners 2026-12-06)
    Nach der Quittung traegt der Loop die Stufe in den [Unreleased]-Block ein,
    unter `### Added` (changelog.py, `eintragen`): `- Stufe N (lokal gebaut,
    <hash>): <Betreff>`, in einem eigenen Commit `docs(stufe<N>):
    CHANGELOG`. Das Programm kennt den Block nicht. Hat es doch selbst etwas
    hineingeschrieben, bleibt es bei seinem Eintrag.

Aufruf:
  programmstufe.py fahren --plan P --stufe N --befehl B --log DATEI [--frist S]
  programmstufe.py changelog --log DATEI [--datei CHANGELOG]
  programmstufe.py --hilfe          diesen Kopf zeigen (auch --help, -h)
Exit: fahren: 0 = quittiert · 47 = nicht quittiert (Grund und die letzten
      Zeilen auf stderr) · 2 = vorab abgelehnt oder Bedienfehler, das
      Programm lief nicht · 130 = abgebrochen (der Stub bleibt stehen)
      changelog: 0 = eingetragen oder schon da · 3 = nicht eingetragen (der
      Grund auf stderr, der Baum wie vorher) · 2 = Bedienfehler
"""
import json
import os
import re
import shlex
import signal
import subprocess
import sys
import time

for _strom in (sys.stdout, sys.stderr):
    try:
        _strom.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError, OSError):
        pass

HILFE_SCHALTER = ("--hilfe", "--help", "-h")
QUITTIERT, NICHT_QUITTIERT, BEDIENFEHLER, ABGEBROCHEN = 0, 47, 2, 130
CHANGELOG_NICHT = 3
MARKE = "Kit-BL-352"
FRIST_DEFAULT = 10800
LETZTE_ZEILEN = 20
NACHFRIST_S = 30
# Ohne die Muster der Bibliothek (ein Aufruf von Hand): nur die Log-Ordner,
# in die dieses Werkzeug selbst schreibt.
LAUFZEIT_OHNE_BIBLIOTHEK = r"^(\.ralph-logs/|\.team-logs/)"

TRAILER_MODELL = re.compile(r"^[A-Za-z][\w-]*-Modell:[ \t]*(\S[^\r\n]*?)[ \t]*$",
                            re.M)
TRAILER_TOKEN = re.compile(
    r"^[A-Za-z][\w-]*-Token:[ \t]*prompt[ \t]+(\d+)[ \t]*,[ \t]*ausgabe[ \t]+(\d+)"
    r"(?:[ \t]*,[ \t]*denken[ \t]+(\d+))?", re.M | re.I)
TRAILER_USD = re.compile(r"^[A-Za-z][\w-]*-USD:[ \t]*(\d+(?:[.,]\d+)?)", re.M)


class _Abbruch(Exception):
    """Ein Signal von aussen (SIGTERM) — behandelt wie Strg+C."""


def _bei_signal(_signum, _rahmen):
    raise _Abbruch()


def _fehler(satz):
    print(f"programmstufe.py: {satz}", file=sys.stderr)
    return BEDIENFEHLER


def _git(*args, cwd="."):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True,
                          text=True, encoding="utf-8", errors="replace")


def _jetzt():
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _json_schreiben(pfad, daten):
    """Atomar: Ein Abbruch mitten im Schreiben laesst den Stub stehen, nie
    ein halbes Objekt."""
    tmp = f"{pfad}.tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(daten, fh, ensure_ascii=False)
    os.replace(tmp, pfad)


# --- Pfade ---------------------------------------------------------------------

def plan_relativ(plan, wurzel):
    """Der Plan relativ zur Wurzel des Repos, mit `/` — so bekommt ihn das
    Programm, das in der Wurzel laeuft (die Werkbank nimmt auch `\\`)."""
    if os.name == "nt":
        plan = plan.replace("/", "\\")
    pfad = os.path.relpath(os.path.realpath(plan), os.path.realpath(wurzel))
    return pfad.replace("\\", "/")


def planstamm(plan_rel):
    """Der Pfad der Plandatei ohne `.md` — der Ordner der Abnahmequellen."""
    return plan_rel[:-3] if plan_rel.lower().endswith(".md") else plan_rel


def befehl_fuer(befehl, plan, stufe, betriebssystem=None):
    """Der Befehl mit `{plan}` und `{stufe}` ersetzt. Der Plan wird fuer die
    Shell gequotet, wo er es braucht (dieselbe Regel wie gegenprobe.py)."""
    if (betriebssystem or os.name) == "nt":
        zitiert = f'"{plan}"' if " " in plan else plan
    else:
        zitiert = shlex.quote(plan)
    return befehl.replace("{plan}", zitiert).replace("{stufe}", str(stufe))


def _fuer_die_shell(befehl):
    """Dieselbe Windows-Regel wie beim Smoke-Test (Kit-BL-345) — aus
    smoke_warten.py, damit es eine Fassung bleibt."""
    werkzeuge = os.path.dirname(os.path.abspath(__file__))
    if werkzeuge not in sys.path:
        sys.path.insert(0, werkzeuge)
    try:
        from smoke_warten import _fuer_die_shell as regel
    except ImportError:
        return befehl
    return regel(befehl)


def quellen(wurzel, stamm, stufe, rev="HEAD"):
    """[(quelle, ziel)] der Abnahmequellen der Stufe im Stand `rev`."""
    ordner = f"{stamm}/stufe-{stufe}/"
    r = _git("ls-tree", "-r", "-z", "--name-only", rev, "--", ordner, cwd=wurzel)
    if r.returncode != 0:
        return []
    return [(n, n[len(ordner):]) for n in r.stdout.split("\0")
            if n.startswith(ordner) and len(n) > len(ordner)]


def schmutzige_pfade(wurzel, umgebung):
    """Was uncommittet im Baum liegt, ohne Laufzeitartefakte und Ignoriertes."""
    laufzeit = umgebung.get("TEAM_GUARD_LAUFZEIT") or LAUFZEIT_OHNE_BIBLIOTHEK
    ignoriert = umgebung.get("TEAM_GUARD_IGNORIERT") or ""
    r = _git("status", "--porcelain", "-z", cwd=wurzel)
    if r.returncode != 0:
        return [f"(git status scheiterte: {r.stderr.strip()[:120]})"]
    teile = r.stdout.split("\0")
    pfade = []
    i = 0
    while i < len(teile):
        eintrag = teile[i]
        i += 1
        if len(eintrag) < 4:
            continue
        art, pfad = eintrag[:2], eintrag[3:]
        if "R" in art or "C" in art:
            i += 1          # der alte Name folgt als eigenes Feld
        if re.search(laufzeit, pfad) or (ignoriert and re.search(ignoriert, pfad)):
            continue
        pfade.append(pfad)
    return pfade


# --- Der Lauf --------------------------------------------------------------------

def _weiterreichen(leser, konsole):
    stueck = leser.read()
    if not stueck:
        return
    ziel = getattr(konsole, "buffer", None)
    if ziel is not None:
        ziel.write(stueck)
    else:
        konsole.write(stueck.decode("utf-8", errors="replace"))
    konsole.flush()


def _abschiessen(proc, sanft):
    """Beendet die Prozessgruppe des Programms: erst sanft (SIGINT bzw.
    SIGTERM, unter Windows CTRL_BREAK), nach einer Nachfrist hart — unter
    Windows mit `taskkill /T`, sonst mit SIGKILL an die Gruppe. Hart
    abgeraeumt wird auch, wenn das Programm sanft endet: Ein Kind im
    Hintergrund ueberlebte sonst den Abbruch."""
    try:
        if proc.poll() is None:
            if os.name == "nt":
                proc.send_signal(signal.CTRL_BREAK_EVENT)
            else:
                os.killpg(proc.pid, signal.SIGINT if sanft else signal.SIGTERM)
            proc.wait(timeout=NACHFRIST_S)
    except (OSError, ValueError, subprocess.TimeoutExpired, KeyboardInterrupt,
            _Abbruch):
        pass
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                       capture_output=True)
    else:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            pass
    try:
        proc.wait(timeout=NACHFRIST_S)
    except subprocess.TimeoutExpired:
        pass


def programm_fahren(befehl, wurzel, frist, neben, konsole=None):
    """(exit oder None bei gerissener Frist, sekunden, abgebrochen).

    Die Ausgabe geht in eine Datei, nicht in eine Pipe: Ein Enkel, der den
    Abschuss ueberlebt, hielte eine Pipe offen (Kit-BL-347). Die Konsole
    bekommt sie, indem die Datei mitgelesen wird."""
    konsole = konsole or sys.stdout
    zusatz = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
              if os.name == "nt" else {"start_new_session": True})
    start = time.monotonic()
    with open(neben, "wb") as aus:
        try:
            proc = subprocess.Popen(_fuer_die_shell(befehl), shell=True,
                                    cwd=wurzel, stdin=subprocess.DEVNULL,
                                    stdout=aus, stderr=subprocess.STDOUT,
                                    **zusatz)
        except OSError as fehler:
            aus.write(f"[programmstufe] Start gescheitert: {fehler}\n".encode("utf-8"))
            return 127, time.monotonic() - start, False
    code, abgebrochen = None, False
    with open(neben, "rb") as leser:
        try:
            while True:
                _weiterreichen(leser, konsole)
                code = proc.poll()
                if code is not None:
                    break
                if time.monotonic() - start > frist:
                    _abschiessen(proc, sanft=False)
                    code = None
                    break
                time.sleep(0.2)
        except (KeyboardInterrupt, _Abbruch):
            abgebrochen = True
            _abschiessen(proc, sanft=True)
        _weiterreichen(leser, konsole)
    return code, time.monotonic() - start, abgebrochen


def letzte_zeilen(neben, anzahl=LETZTE_ZEILEN):
    try:
        with open(neben, "rb") as fh:
            text = fh.read().decode("utf-8", errors="replace")
    except OSError:
        return []
    return [z.rstrip() for z in text.splitlines() if z.strip()][-anzahl:]


def neue_commits(wurzel, vorher):
    """[(hash, betreff, nachricht)] von vorher..HEAD, aelteste zuerst."""
    r = _git("log", "--reverse", "--format=%H%x1f%s%x1f%B%x1e",
             f"{vorher}..HEAD", cwd=wurzel)
    commits = []
    for satz in r.stdout.split("\x1e"):
        felder = satz.strip("\n").split("\x1f")
        if len(felder) == 3 and felder[0].strip():
            commits.append((felder[0].strip(), felder[1], felder[2]))
    return commits


def trailer_lesen(commits):
    """(modelUsage, token, modelle, usd oder None) aus den Trailern der
    Commits. `token` ist {prompt, ausgabe, denken}, summiert ueber alle."""
    nutzung, modelle = {}, []
    token = {"prompt": 0, "ausgabe": 0, "denken": 0}
    gefunden, usd = False, None
    for _hash, _betreff, nachricht in commits:
        m_modell = TRAILER_MODELL.search(nachricht)
        modell = m_modell.group(1).strip() if m_modell else "unbekannt"
        m_token = TRAILER_TOKEN.search(nachricht)
        m_usd = TRAILER_USD.search(nachricht)
        betrag = None
        if m_usd:
            betrag = float(m_usd.group(1).replace(",", "."))
            usd = (usd or 0.0) + betrag
        if m_token:
            gefunden = True
            prompt, ausgabe = int(m_token.group(1)), int(m_token.group(2))
            denken = int(m_token.group(3) or 0)
            token["prompt"] += prompt
            token["ausgabe"] += ausgabe
            token["denken"] += denken
            eintrag = nutzung.setdefault(modell, {
                "inputTokens": 0, "outputTokens": 0,
                "cacheReadInputTokens": 0, "cacheCreationInputTokens": 0,
                "costUSD": 0.0})
            eintrag["inputTokens"] += prompt
            eintrag["outputTokens"] += ausgabe
            eintrag["costUSD"] = round(eintrag["costUSD"] + (betrag or 0.0), 6)
            if modell not in modelle:
                modelle.append(modell)
    return nutzung, (token if gefunden else None), modelle, usd


def quittung_pruefen(wurzel, vorher, stamm, stufe, ziele, umgebung):
    """Die Gruende, aus denen die Stufe NICHT quittiert ist — leer heisst
    quittiert. Geprueft wird nur nach Exit 0 (siehe fahren)."""
    gruende = []
    nachher = _git("rev-parse", "HEAD", cwd=wurzel).stdout.strip()
    if nachher == vorher:
        return ["Das Programm endete mit Exit 0, hat aber nichts committet — "
                "ohne Commit ist die Stufe nicht gebaut."]
    if _git("merge-base", "--is-ancestor", vorher, "HEAD",
            cwd=wurzel).returncode != 0:
        return [f"HEAD ({nachher[:12]}) steht nicht mehr auf dem Stand vor der "
                f"Stufe ({vorher[:12]}) auf — das Programm hat die Geschichte "
                f"umgeschrieben."]
    schmutz = schmutzige_pfade(wurzel, umgebung)
    if schmutz:
        gruende.append(f"Der Baum ist nach dem Programm nicht sauber ({len(schmutz)} "
                       f"Pfad(e)): " + ", ".join(schmutz[:5])
                       + (" …" if len(schmutz) > 5 else ""))
    ordner = f"{stamm}/stufe-{stufe}/"
    r = _git("log", "--format=", "--name-only", f"{vorher}..HEAD", "--", ordner,
             cwd=wurzel)
    angefasst = sorted({z.strip() for z in r.stdout.splitlines() if z.strip()})
    if angefasst:
        gruende.append("Ein neuer Commit aendert die Abnahmequellen: "
                       + ", ".join(angefasst[:5])
                       + (" …" if len(angefasst) > 5 else ""))
    for quelle, ziel in ziele:
        q = _git("rev-parse", "--verify", "--quiet", f"HEAD:{quelle}", cwd=wurzel)
        z = _git("rev-parse", "--verify", "--quiet", f"HEAD:{ziel}", cwd=wurzel)
        if z.returncode != 0:
            gruende.append(f"Das Abnahmeziel {ziel} fehlt im HEAD (Quelle {quelle}).")
        elif q.returncode != 0 or q.stdout.strip() != z.stdout.strip():
            gruende.append(f"Das Abnahmeziel {ziel} weicht im HEAD von seiner "
                           f"Quelle {quelle} ab — das Programm hat den "
                           f"Abnahmetest veraendert.")
    return gruende


def fahren(plan, stufe, befehl, log, frist, umgebung=None, konsole=None):
    umgebung = os.environ if umgebung is None else umgebung
    oben = _git("rev-parse", "--show-toplevel")
    if oben.returncode != 0:
        return _fehler(f"kein Git-Arbeitsbaum — die Stufe wird nicht gebaut ({MARKE}).")
    wurzel = oben.stdout.strip()
    if not befehl.strip():
        return _fehler(f"Der Befehl ist leer — TEAM_PROGRAMM_BAU eintragen; das "
                       f"Programm lief nicht ({MARKE}).")
    fehlt = [p for p in ("{plan}", "{stufe}") if p not in befehl]
    if fehlt:
        return _fehler(f"Der Befehl traegt {' und '.join(fehlt)} nicht — ohne "
                       f"Platzhalter baute das Programm eine andere Stufe als "
                       f"der Loop zaehlt. Das Programm lief nicht ({MARKE}).")
    plan_rel = plan_relativ(plan, wurzel)
    stamm = planstamm(plan_rel)
    ziele = quellen(wurzel, stamm, stufe)
    if not ziele:
        return _fehler(
            f"Unter {stamm}/stufe-{stufe}/ liegt im HEAD keine Abnahmequelle — "
            f"die Abnahmetests der Stufe schreibt der Architekt VOR dem Bau "
            f"und committet sie mit dem Plan. Das Programm lief nicht ({MARKE}).")
    schmutz = schmutzige_pfade(wurzel, umgebung)
    if schmutz:
        print(f"programmstufe.py: Der Baum ist vor der Stufe nicht sauber "
              f"({len(schmutz)} Pfad(e)):", file=sys.stderr)
        for p in schmutz[:20]:
            print(f"    {p}", file=sys.stderr)
        print("  Das Programm setzt seinen Baum nach einem Fehlschlag zurueck "
              "(`reset --hard`) — diese Arbeit waere verloren. Erst committen "
              f"oder verwerfen, dann erneut starten. Das Programm lief nicht "
              f"({MARKE}).", file=sys.stderr)
        return BEDIENFEHLER
    vorher = _git("rev-parse", "HEAD", cwd=wurzel).stdout.strip()
    ausgefuellt = befehl_fuer(befehl, plan_rel, stufe)
    start_zeit = _jetzt()
    stub = {"is_error": True, "result": "", "total_cost_usd": None,
            "team_versuch": "abgebrochen", "team_rolle": "ralph",
            "team_start": start_zeit, "team_weg": "lokal",
            "team_programm": {"befehl": ausgefuellt, "stufe": stufe}}
    try:
        _json_schreiben(log, stub)
    except OSError as fehler:
        return _fehler(f"Der Stub liess sich nicht nach {log} schreiben ({fehler}) "
                       f"— ohne ihn faende ein Wiederanlauf einen Abbruch nicht. "
                       f"Das Programm lief nicht ({MARKE}).")
    neben = (log[:-5] if log.endswith(".json") else log) + ".ausgabe"
    if os.name != "nt":
        signal.signal(signal.SIGTERM, _bei_signal)
    try:
        code, sekunden, abgebrochen = programm_fahren(ausgefuellt, wurzel, frist,
                                                      neben, konsole)
    finally:
        if os.name != "nt":
            signal.signal(signal.SIGTERM, signal.SIG_DFL)
    if abgebrochen:
        print(f"programmstufe.py: abgebrochen — Stufe {stufe} ist nicht "
              f"quittiert. Der Stub bleibt in {log} (Kit-BL-326); der Baum "
              f"steht, wie das Programm ihn hinterlassen hat. Die Ausgabe: "
              f"{neben}", file=sys.stderr)
        return ABGEBROCHEN
    if code is None:
        gruende = [f"Das Programm riss die Frist von {frist} s "
                   f"(TEAM_PROGRAMM_BAU_FRIST) und wurde beendet."]
    elif code != 0:
        gruende = [f"Das Programm endete mit Exit {code}."]
    else:
        gruende = quittung_pruefen(wurzel, vorher, stamm, stufe, ziele, umgebung)
    nachher = _git("rev-parse", "HEAD", cwd=wurzel).stdout.strip()
    commits = (neue_commits(wurzel, vorher)
               if _git("merge-base", "--is-ancestor", vorher, "HEAD",
                       cwd=wurzel).returncode == 0 else [])
    nutzung, token, modelle, usd = trailer_lesen(commits)
    weg = "entfernt" if usd is not None else "lokal"
    letzte = letzte_zeilen(neben)
    quittiert = not gruende
    ergebnis = {
        "type": "result",
        "subtype": "success" if quittiert else "error",
        "is_error": not quittiert,
        "total_cost_usd": round(usd, 6) if usd is not None else 0,
        "duration_ms": int(sekunden * 1000),
        "num_turns": 0,
        "result": "\n".join(letzte),
        "team_rolle": "ralph",
        "team_start": start_zeit,
        "team_weg": weg,
        "team_programm": {
            "befehl": ausgefuellt, "stufe": stufe, "plan": plan_rel,
            "exit": code, "frist_s": frist, "sekunden": round(sekunden, 1),
            "head_vorher": vorher, "head_nachher": nachher,
            "commits": [{"hash": h, "betreff": b} for h, b, _ in commits],
            "abnahme": [z for _, z in ziele],
            "quittiert": quittiert, "gruende": gruende,
            "modell": ", ".join(modelle) or None, "token": token,
            "ausgabe": os.path.basename(neben),
        },
    }
    if nutzung:
        ergebnis["modelUsage"] = nutzung
    _json_schreiben(log, ergebnis)
    if quittiert:
        betrag = f", {usd:.4f} USD" if usd is not None else ""
        print(f"Programm-Stufe {stufe} quittiert ({weg}{betrag}, {sekunden:.0f} s): "
              f"{len(commits)} Commit(s), {len(ziele)} Abnahmeziel(e) "
              f"unveraendert ({MARKE}).")
        return QUITTIERT
    print(f"programmstufe.py: Stufe {stufe} ist NICHT quittiert ({MARKE}):",
          file=sys.stderr)
    for grund in gruende:
        print(f"  - {grund}", file=sys.stderr)
    if letzte:
        print(f"  Die letzten Zeilen des Programms ({neben}):", file=sys.stderr)
        for zeile in letzte:
            print(f"    | {zeile}", file=sys.stderr)
    return NICHT_QUITTIERT


# --- Der CHANGELOG-Eintrag -------------------------------------------------------

def eintragszeile(stufe, commits, weg, usd):
    """`- Stufe N (lokal gebaut, `abc1234`): <Betreff>` — der Betreff ohne
    das Praefix `<art>(stufe<N>): `."""
    titel = []
    for c in commits:
        betreff = re.sub(r"^\S+\(stufe\d+\):\s*", "", c.get("betreff") or "").strip()
        if betreff and betreff not in titel:
            titel.append(betreff)
    hashes = ", ".join(f"`{c['hash'][:7]}`" for c in commits if c.get("hash"))
    if weg == "entfernt":
        wie = f"entfernt gebaut, {usd:.4f} USD" if usd else "entfernt gebaut"
    else:
        wie = "lokal gebaut"
    return f"- Stufe {stufe} ({wie}{', ' + hashes if hashes else ''}): " \
           f"{'; '.join(titel) or 'Programm-Stufe'}"


def changelog(log, datei):
    werkzeuge = os.path.dirname(os.path.abspath(__file__))
    if werkzeuge not in sys.path:
        sys.path.insert(0, werkzeuge)
    try:
        import changelog as cl
    except ImportError:
        print(f"programmstufe.py: changelog.py fehlt neben diesem Werkzeug — "
              f"kein Eintrag ({MARKE}).", file=sys.stderr)
        return CHANGELOG_NICHT
    try:
        with open(log, encoding="utf-8-sig") as fh:
            daten = json.load(fh)
    except (OSError, ValueError) as fehler:
        return _fehler(f"{log} ist nicht lesbar ({fehler}).")
    programm = daten.get("team_programm") if isinstance(daten, dict) else None
    if not isinstance(programm, dict) or not programm.get("quittiert"):
        print(f"programmstufe.py: {log} ist keine quittierte Programm-Stufe — "
              f"kein Eintrag ({MARKE}).", file=sys.stderr)
        return CHANGELOG_NICHT
    oben = _git("rev-parse", "--show-toplevel")
    if oben.returncode != 0:
        return _fehler("kein Git-Arbeitsbaum.")
    wurzel = oben.stdout.strip()
    datei = datei.replace("\\", "/")
    vorher = programm.get("head_vorher") or ""
    os.chdir(wurzel)
    if vorher and cl.im_block(vorher, datei):
        print(f"CHANGELOG: Seit dem Stand vor Stufe {programm.get('stufe')} steht "
              f"schon ein Eintrag im [Unreleased]-Block von {datei} — kein "
              f"zweiter ({MARKE}).")
        return 0
    zeile = eintragszeile(programm.get("stufe"), programm.get("commits") or [],
                          daten.get("team_weg"), daten.get("total_cost_usd") or 0)
    try:
        with open(datei, "rb") as fh:
            roh = fh.read()
    except FileNotFoundError:
        roh = b"# Changelog\n"
    except OSError as fehler:
        print(f"programmstufe.py: {datei} ist nicht lesbar ({fehler}) — kein "
              f"Eintrag ({MARKE}).", file=sys.stderr)
        return CHANGELOG_NICHT
    bom = roh.startswith(b"\xef\xbb\xbf")
    text = roh.decode("utf-8-sig", errors="replace")
    neu = cl.eintragen(text, "Added", zeile)
    with open(datei, "wb") as fh:
        fh.write((b"\xef\xbb\xbf" if bom else b"") + neu.encode("utf-8"))
    stufe = programm.get("stufe")
    nachricht = (f"docs(stufe{stufe}): CHANGELOG\n\n"
                 f"Der Eintrag der Programm-Stufe {stufe} im [Unreleased]-Block, "
                 f"geschrieben vom Loop nach der Quittung: Das Programm kennt den "
                 f"Block nicht ({MARKE}, Entscheid des Owners 2026-12-06).\n")
    add = _git("add", "--", datei)
    commit = _git("commit", "-q", "-m", nachricht, "--", datei) \
        if add.returncode == 0 else add
    if commit.returncode != 0:
        # Zurueck auf den Stand davor: Ein liegengebliebener Eintrag machte den
        # Baum schmutzig, und die naechste Stufe hielte vorab an.
        _git("reset", "-q", "--", datei)
        if _git("ls-files", "--error-unmatch", "--", datei).returncode == 0:
            _git("checkout", "-q", "--", datei)
        else:
            try:
                os.remove(datei)
            except OSError:
                pass
        grund = (commit.stderr or commit.stdout).strip().splitlines()
        print(f"programmstufe.py: Der Eintrag fuer Stufe {stufe} liess sich nicht "
              f"committen ({grund[-1] if grund else 'git commit scheiterte'}) — "
              f"{datei} steht wieder wie vorher. Von Hand nachtragen: {zeile} "
              f"({MARKE}).", file=sys.stderr)
        return CHANGELOG_NICHT
    print(f"CHANGELOG: Stufe {stufe} unter '### Added' im [Unreleased]-Block "
          f"eingetragen, Commit docs(stufe{stufe}): CHANGELOG ({MARKE}).")
    return 0


# --- Aufruf ----------------------------------------------------------------------

def _werte(rest, erlaubt):
    werte = dict(erlaubt)
    i = 0
    while i < len(rest):
        a = rest[i]
        if a not in werte:
            return None, _fehler(f"unbekannte Angabe '{a}' (--hilfe zeigt den Kopf).")
        if i + 1 >= len(rest):
            return None, _fehler(f"{a} braucht einen Wert.")
        werte[a] = rest[i + 1]
        i += 2
    return werte, None


def main(argv):
    if any(a in HILFE_SCHALTER for a in argv):
        print(__doc__.strip())
        return 0
    if not argv:
        return _fehler("Aufruf: programmstufe.py fahren --plan P --stufe N "
                       "--befehl B --log DATEI [--frist S] (--hilfe zeigt den Kopf).")
    verb, rest = argv[0], argv[1:]
    if verb == "changelog":
        werte, rc = _werte(rest, {"--log": None, "--datei": None})
        if werte is None:
            return rc
        if not werte["--log"]:
            return _fehler("changelog braucht --log DATEI.")
        datei = werte["--datei"] or os.environ.get("TEAM_CHANGELOG") or "CHANGELOG.md"
        return changelog(werte["--log"], datei)
    if verb != "fahren":
        return _fehler(f"unbekanntes Verb '{verb}' — bekannt sind 'fahren' und "
                       f"'changelog' (--hilfe zeigt den Kopf).")
    werte, rc = _werte(rest, {"--plan": None, "--stufe": None, "--befehl": None,
                              "--log": None, "--frist": str(FRIST_DEFAULT)})
    if werte is None:
        return rc
    fehlt = [k for k in ("--plan", "--stufe", "--log") if not werte[k]]
    if werte["--befehl"] is None:
        fehlt.append("--befehl")
    if fehlt:
        return _fehler(f"fahren braucht {', '.join(fehlt)}.")
    try:
        stufe = int(werte["--stufe"])
    except ValueError:
        return _fehler(f"--stufe braucht eine Zahl, nicht '{werte['--stufe']}'.")
    try:
        frist = int(werte["--frist"] or FRIST_DEFAULT)
    except ValueError:
        return _fehler(f"--frist braucht eine Zahl in Sekunden, nicht "
                       f"'{werte['--frist']}'.")
    return fahren(werte["--plan"], stufe, werte["--befehl"], werte["--log"],
                  max(frist, 1))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
