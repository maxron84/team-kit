"""Umsetzer CanItEdit: eine Zeile der JSONL-Datei sind zwei Aufgaben, ausführlich und knapp (Stufe 2)."""
import io
import tokenize
from pathlib import Path

from aufgabe import Aufgabe, DatenFehlen, Datenfehler, lies_jsonl

NAME = "canitedit"
KOPF = ("import aufgabe\n"
        'globals().update({k: v for k, v in vars(aufgabe).items() if not k.startswith("__")})\n')
FELDER = ("full_name", "before", "after", "tests", "instruction_descriptive", "instruction_lazy")
ANWEISUNG = (("ausfuehrlich", "instruction_descriptive"), ("knapp", "instruction_lazy"))


def _folgezeilen(text):
    """Nummern (ab 1) der Zeilen, die mitten in einem mehrzeiligen String-Literal beginnen."""
    folge, offen = set(), []
    for tok in tokenize.generate_tokens(io.StringIO(text).readline):
        if tok.type == tokenize.FSTRING_START:
            offen.append(tok.start[0])
        elif tok.type == tokenize.FSTRING_END:
            folge.update(range(offen.pop() + 1, tok.end[0] + 1))
        elif tok.type == tokenize.STRING and tok.end[0] > tok.start[0]:
            folge.update(range(tok.start[0] + 1, tok.end[0] + 1))
    return folge


def einruecken(text):
    """Jede nicht leere Zeile um vier Leerzeichen, außer den Folgezeilen mehrzeiliger Literale."""
    folge = _folgezeilen(text)
    return "".join(("    " + z if z.strip() and n not in folge else z) + "\n"
                   for n, z in enumerate(text.rstrip("\n").split("\n"), 1))


def lade(daten):
    datei = Path(daten) / "canitedit" / "canitedit.jsonl"
    if not datei.is_file():
        raise DatenFehlen(f"Daten fehlen: {datei}")
    aufgaben = []
    for nummer, e in lies_jsonl(datei, FELDER):
        try:
            tests = einruecken(e["tests"])
        except (tokenize.TokenError, SyntaxError) as fehler:
            raise Datenfehler(f"{datei} Zeile {nummer}: tests nicht lesbar ({fehler})") from None
        abnahme = f"{KOPF}def test_aufgabe():\n{tests}"
        for teil, feld in ANWEISUNG:
            name = f"{e['full_name']}-{teil}"
            aufgaben.append(Aufgabe(
                benchmark=NAME, name=name, art="anweisung", teil=teil, titel=f"CanItEdit: {name}",
                text=e[feld], dateien={"src/aufgabe.py": e["before"]}, aendern=["src/aufgabe.py"], lesen=[],
                abnahme={"tests/test_aufgabe.py": abnahme}, muster={"src/aufgabe.py": e["after"]}))
    return aufgaben
