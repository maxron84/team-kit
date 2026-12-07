#!/usr/bin/env python3
"""Messstand der Werkbank (Kaskade 5 in `Feld H`, im Kit seit Skizze H, Welle S5d): Aufgaben, Repos und Sieb.

    python -I team/werkbank/messstand/messstand.py aufgaben <benchmark> [--daten D]
    python -I team/werkbank/messstand/messstand.py repo <benchmark> <name> <ziel> [--daten D]
    python -I team/werkbank/messstand/messstand.py sieben [--nur A,B] [--daten D] [--arbeit A] [--sieb S]
    python -I team/werkbank/messstand/messstand.py stichprobe [--sieb S] [--stichprobe P] [--anzahl 20]
    python -I team/werkbank/messstand/messstand.py messen [--stichprobe P] [--messlauf M] [--arbeit A]
                                            [--daten D] [--laeufe 5] [--nur A,B] [--selbsttest]
    python -I team/werkbank/messstand/messstand.py auswerten [--messlauf M] [--stichprobe P] [--laeufe 5]

Exit 0 fertig; 2 falscher Aufruf; 3 abgelehnt (Modulname, Datenfehler); 4 LM Studio; 130 Strg+C.
Nur Standardbibliothek, dazu die Module der Werkbank und ihre Attrappen aus tests/. Die Datensaetze
(benchmarks_laden.py), die Arbeitsordner und der Messlauf liegen je Maschine unter ~/.werkbank/
(WERKBANK_HEIM), nie im Repo; Sieb und Stichprobe aus K5 liegen unter ergebnisse/ daneben.
"""
import argparse
import json
import os
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
PROJEKT = HIER.parent
for _pfad in (HIER, PROJEKT):    # -I lässt den Skriptordner weg; die Werkbank liegt eine Ebene höher
    sys.path.insert(0, str(_pfad))

import aufgabe as modell  # noqa: E402
import kitpfade  # noqa: E402
import canitedit  # noqa: E402
import classeval  # noqa: E402
import humanevalfix  # noqa: E402
import lmsteuerung  # noqa: E402
import messen  # noqa: E402
import polyglot  # noqa: E402
import quixbugs  # noqa: E402
import refactor  # noqa: E402
import sieb  # noqa: E402

BENCHMARKS = {"quixbugs": quixbugs, "humanevalfix": humanevalfix, "canitedit": canitedit,
              "classeval": classeval, "polyglot": polyglot,
              "refactor": refactor}


def vorgabe():
    """Die Pfade ohne Angabe (Welle S5d; in `Feld H` alle unter pruefstand/): die Daten der Maschine unter
    kitpfade.heim(), Sieb und Stichprobe aus K5 unter ergebnisse/ neben dem Messstand."""
    heim = kitpfade.heim()
    return {"daten": str(heim / "benchmarks"), "arbeit": str(heim / "arbeit" / "messstand"),
            "sieb": str(HIER / "ergebnisse" / "sieb-k5.json"),
            "stichprobe": str(HIER / "ergebnisse" / "stichprobe-k5.json"),
            "messlauf": str(heim / "messlauf-k5.jsonl")}


def gleiche_datei(a, b):
    """Zeigen zwei Pfade auf dieselbe Datei? Auch wenn sie fehlt: Windows schneidet beim Öffnen
    Punkte und Leerzeichen am Ende des Namens ab und liest `::$DATA` als Datenstrom derselben Datei."""
    def schluessel(pfad):
        p = Path(os.path.abspath(pfad))
        name = p.name
        if os.name == "nt":
            name = name.split(":")[0].rstrip(" .")
        voll = p.parent / name
        if voll.exists():
            # Eine vorhandene Datei löst auch ihren Kurznamen (8.3) auf; fehlt sie, gibt es keinen.
            return os.path.normcase(str(voll.resolve()))
        return os.path.normcase(str(p.parent.resolve() / name))
    return schluessel(a) == schluessel(b)


class Aufruf(Exception):
    """Exit 2."""


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Aufruf(message)


def _parser():
    VORGABE = vorgabe()
    p = _Parser(prog="messstand", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    v = p.add_subparsers(dest="verb", parser_class=_Parser)
    a = v.add_parser("aufgaben")
    a.add_argument("benchmark")
    a.add_argument("--daten", default=VORGABE["daten"])
    r = v.add_parser("repo")
    r.add_argument("benchmark")
    r.add_argument("name")
    r.add_argument("ziel")
    r.add_argument("--daten", default=VORGABE["daten"])
    s = v.add_parser("sieben")
    s.add_argument("--nur")
    s.add_argument("--daten", default=VORGABE["daten"])
    s.add_argument("--arbeit", default=VORGABE["arbeit"])
    s.add_argument("--sieb", default=VORGABE["sieb"])
    st = v.add_parser("stichprobe")
    st.add_argument("--sieb", default=VORGABE["sieb"])
    st.add_argument("--stichprobe", default=VORGABE["stichprobe"])
    st.add_argument("--anzahl", type=int, default=20)
    m = v.add_parser("messen")
    m.add_argument("--stichprobe", default=VORGABE["stichprobe"])
    m.add_argument("--messlauf")
    m.add_argument("--arbeit", default=VORGABE["arbeit"])
    m.add_argument("--daten", default=VORGABE["daten"])
    m.add_argument("--laeufe", type=int, default=5)
    m.add_argument("--nur")
    m.add_argument("--selbsttest", action="store_true")
    w = v.add_parser("auswerten")
    w.add_argument("--messlauf", default=VORGABE["messlauf"])
    w.add_argument("--stichprobe", default=VORGABE["stichprobe"])
    w.add_argument("--laeufe", type=int, default=5)
    return p


def _bekannt(name):
    if name not in BENCHMARKS:
        raise Aufruf(f"unbekannter Benchmark {name!r}; bekannt: {', '.join(BENCHMARKS)}")
    return BENCHMARKS[name]


def _lade(namen, daten):
    """Alle Aufgaben der Benchmarks; Datenfehler enden hier, vor dem ersten Bau."""
    ergebnis = []
    for name in namen:
        try:
            aufgaben = _bekannt(name).lade(daten)
        except modell.DatenFehlen as fehler:
            raise Aufruf(str(fehler)) from None
        modell.pruefe_namen(aufgaben)
        ergebnis.append((name, aufgaben))
    return ergebnis


def _aufgaben(args):
    (_, liste), = _lade([args.benchmark], args.daten)
    print(json.dumps([dict(benchmark=a.benchmark, name=a.name, art=a.art, teil=a.teil, titel=a.titel,
                           aendern=a.aendern, lesen=a.lesen, abnahme=list(a.abnahme)) for a in liste],
                     ensure_ascii=False, indent=1))
    return 0


def _repo(args):
    ziel = Path(args.ziel)
    if ziel.exists() and (not ziel.is_dir() or any(ziel.iterdir())):
        raise Aufruf(f"Ziel {ziel} existiert und ist nicht leer")
    (_, liste), = _lade([args.benchmark], args.daten)
    a = next((x for x in liste if x.name == args.name), None)
    if a is None:
        raise Aufruf(f"unbekannte Aufgabe {args.name!r} in {args.benchmark}")
    modul = modell.modulname(a)
    if modul:
        raise modell.Datenfehler(f"{a.benchmark}/{a.name}: Modulname {modul!r} ist ein Standard- oder Testmodul")
    modell.baue_repo(a, ziel)
    return 0


def _sieben(args):
    namen = list(BENCHMARKS)
    if args.nur:
        namen = [n.strip() for n in args.nur.split(",") if n.strip()]
        for n in namen:
            _bekannt(n)
    benchmarks = _lade(namen, args.daten)
    arbeit = Path(args.arbeit).resolve()
    zeilen = sieb.siebe(benchmarks, arbeit, args.sieb, args.daten,
                        melde=lambda z: print(z, file=sys.stderr, flush=True))
    print("\n".join(zeilen))
    return 0


def _stichprobe(args):
    if args.anzahl < 1:
        raise Aufruf("--anzahl muss mindestens 1 sein")
    print("\n".join(messen.stichprobe(args.sieb, args.stichprobe, args.anzahl)))
    return 0


def _messen(args):
    if args.laeufe < 1:
        raise Aufruf("--laeufe muss mindestens 1 sein")
    auswahl = messen.lies_stichprobe(args.stichprobe)
    if args.nur:
        namen = [n.strip() for n in args.nur.split(",") if n.strip()]
        for n in namen:
            _bekannt(n)
        auswahl = [e for e in auswahl if e["benchmark"] in namen]
    arbeit = Path(args.arbeit).resolve()
    if args.messlauf:
        messlauf = Path(args.messlauf)
        if args.selbsttest and gleiche_datei(messlauf, vorgabe()["messlauf"]):
            raise Aufruf("--selbsttest schreibt nie in die echte Messlauf-Datei " + vorgabe()["messlauf"])
    elif args.selbsttest:
        messlauf = arbeit / "selbsttest-messlauf.jsonl"
        messlauf.unlink(missing_ok=True)
    else:
        messlauf = Path(vorgabe()["messlauf"])
    messen.lies_messlauf(messlauf, True)
    benannt = list(dict.fromkeys(e["benchmark"] for e in auswahl))
    for n in benannt:
        _bekannt(n)
    aufgaben_von = dict(_lade(benannt, args.daten))
    # eigener Unterordner: der Selbsttest löscht Repos/Berichte je Aufgabe und Lauf (HM-40)
    return messen.messen(auswahl, aufgaben_von, messlauf, arbeit / "selbsttest" if args.selbsttest else arbeit,
                         args.laeufe, args.selbsttest,
                         melde=lambda z: print(z, file=sys.stderr, flush=True),
                         ausgabe=lambda z: print(z, flush=True))


def _auswerten(args):
    auswahl = messen.lies_stichprobe(args.stichprobe)
    print("\n".join(messen.auswerten(args.messlauf, auswahl, args.laeufe)))
    return 0


VERBEN = {"aufgaben": _aufgaben, "repo": _repo, "sieben": _sieben, "stichprobe": _stichprobe,
          "messen": _messen, "auswerten": _auswerten}


def main(argv=None):
    for strom in (sys.stdout, sys.stderr):
        strom.reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else argv
    verb = argv[0] if argv else "?"
    try:
        if verb not in VERBEN:
            raise Aufruf(f"unbekanntes Verb; bekannt: {', '.join(VERBEN)}")
        return VERBEN[verb](_parser().parse_args(argv))
    except (Aufruf, messen.Eingabe) as grund:
        print(f"messstand: {verb}: {grund}", file=sys.stderr)
        return 2
    except modell.Datenfehler as grund:
        print(f"messstand: {verb}: {grund}", file=sys.stderr)
        return 3
    except UnicodeEncodeError as grund:    # HM-36: Daten, die sich nicht als UTF-8 ausgeben lassen
        print(f"messstand: {verb}: Datenfehler: {ascii(str(grund))}", file=sys.stderr)
        return 3
    except lmsteuerung.LmStudioFehler as grund:
        print(f"messstand: {verb}: {grund}", file=sys.stderr)
        return 4
    except KeyboardInterrupt:
        print(f"messstand: {verb}: abgebrochen (Strg+C)", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
