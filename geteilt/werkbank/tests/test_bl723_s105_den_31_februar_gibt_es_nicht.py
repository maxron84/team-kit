"""Kit-BL-723, Welle S105: was am fertigen Programm in Python erst von Hand auffiel.

Alle Tests waren grün, Harry und Marv zufrieden. Von Hand bedient nahm das Programm den 31.02.2026 an: Der Plan prüfte den
Tag auf 1 bis 31 und den Monat auf 1 bis 12, und aus diesem Code entstand auch, woran Harry ihn maß. Die Datei hatte je
Eintrag eine Zeile mit Tabs dazwischen. Ein Tab im Namen machte sie unlesbar, dann ein Zeilenumbruch, und nach zwei Fixes
noch immer ein Wagenrücklauf; aus C:\\neu wurden dabei zwei Zeilen.
"""
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

HIER = Path(__file__).resolve()
WERKBANK = HIER.parents[1]
sys.path.insert(0, str(WERKBANK))

import bauauftrag  # noqa: E402
import guete  # noqa: E402
import planer  # noqa: E402
import verschreiber  # noqa: E402
import wege  # noqa: E402

PY_DATUM = '''def datum_pruefen(datum):
    teile = datum.split(".")
    try:
        tag, monat, jahr = int(teile[0]), int(teile[1]), int(teile[2])
    except ValueError:
        raise ValueError("Datum im Format TT.MM.JJJJ") from None
    if not (1 <= tag <= 31 and 1 <= monat <= 12 and 1000 <= jahr <= 9999):
        raise ValueError("Datum im Format TT.MM.JJJJ")
    return f"{tag:02d}.{monat:02d}.{jahr}"
'''
NUR_ZAHLEN = {
    "python": [PY_DATUM,
               "def ok(tag, monat, jahr):\n    return tag in range(1, 32) and monat in range(1, 13)\n",
               'DATUM = re.compile(r"(0[1-9]|[12]\\d|3[01])\\.(0[1-9]|1[0-2])\\.\\d{4}")\n'],
    "js": ["function datumOk(tag, monat, jahr) {\n  return tag >= 1 && tag <= 31 && monat >= 1 && monat <= 12;\n}\n",
           "if (tag < 1 || tag > 31 || monat < 1 || monat > 12) throw new RangeError(`kein Datum: ${text}`);\n",
           "const DATUM = /^(0[1-9]|[12][0-9]|3[0-1])\\.(0[1-9]|1[012])\\.(\\d{4})$/;\n"],
    "php": ["function datum_ok(int $tag, int $monat, int $jahr): bool\n{\n    return $tag >= 1 && $tag < 32 && $monat < 13;\n}\n"],
    "flutter": ["bool datumOk(int tag, int monat, int jahr) => tag > 0 && tag <= 31 && monat > 0 && monat <= 12;\n"],
    "bash": ['datum_ok() {\n    if [[ $tag -gt 31 || $monat -gt 12 ]]; then\n        return 1\n    fi\n}\n',
             "datum_ok() {\n    ((tag >= 1 && tag <= 31 && monat <= 12))\n}\n"],
}
MIT_KALENDER = {
    "python": ['def tag_aus(text):\n    d = datetime.strptime(text, "%d.%m.%Y")\n    return d.day <= 31 and d.month <= 12, d.year\n',
               "def ok(jahr, monat, tag):\n    if tag > 31 or monat > 12:\n        return False\n    date(jahr, monat, tag)\n",
               "def ok(jahr, monat, tag):\n    if monat > 12 or tag > 31:\n        return False\n    return tag <= LAENGE[monat]\n"
               "\n\nLAENGE = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]\n",
               "def frist(tage, monate):\n    return tage <= 31 and monate <= 12\n",  # kein Datum, eine Dauer
               "JANUAR = {'jahr': 1, 'tage': 31}\nDEZEMBER = 12\n"],
    "js": ["const d = new Date(jahr, monat - 1, tag);\nif (tag > 31 || monat > 12 || d.getDate() !== tag) throw falsch;\n",
           "const jahre = liste.map((x) => 31).concat(alle.map((x) => 12));\n"],
    "php": ["if ($tag > 31 || $monat > 12 || !checkdate($monat, $tag, $jahr)) {\n    return false;\n}\n",
            "$jahr = ['januar' => 31, 'monate' => 12];\n"],
    "flutter": ["final d = DateTime.utc(jahr, monat, tag);\nreturn tag <= 31 && monat <= 12 && d.day == tag;\n"],
    "bash": ['if ((tag > 31 || monat > 12)) || ! date -d "$jahr-$monat-$tag" +%F >/dev/null; then\n    return 1\nfi\n'],
}


def _regeln(name, text):
    return [b.code for b in guete._selbst(name, text)]


@pytest.mark.parametrize("name, code", [(n, c) for n, alle in NUR_ZAHLEN.items() for c in alle])
def test_wer_nur_auf_31_und_12_prüft_erfährt_wie_es_richtig_geht(name, code):
    (fund,) = guete._selbst(name, code)
    assert fund.code == "datum" and "31.02." in fund.meldung and guete.KALENDER[name][1] in fund.meldung


@pytest.mark.parametrize("name, code", [(n, c) for n, alle in MIT_KALENDER.items() for c in alle])
def test_wer_den_kalender_fragt_und_wer_kein_datum_prüft_bleibt_in_ruhe(name, code):
    assert _regeln(name, code) == []


TSV = '''from pathlib import Path

PFAD = Path("daten") / "leihen.tsv"


def laden():
    zeilen = PFAD.read_text(encoding="utf-8").splitlines()
    return [zeile.split("\\t") for zeile in zeilen]


def speichern(eintraege):
    with PFAD.open("w", encoding="utf-8") as f:
        for nummer, name in eintraege:
            f.write(f"{nummer}\\t{name}\\n")
'''
MIT_CSV = '''import csv


def laden(pfad):
    with pfad.open(encoding="utf-8", newline="") as f:
        return list(csv.reader(f, delimiter="\\t"))


def speichern(pfad, eintraege):
    with pfad.open("w", encoding="utf-8", newline="") as f:
        csv.writer(f, delimiter="\\t", lineterminator="\\n").writerows(eintraege)
'''


def test_eine_datei_mit_eigenen_trennzeichen_wird_json_oder_csv():
    (fund,) = guete._selbst("python", TSV)
    assert (fund.zeile, fund.code) == (8, "format")
    assert "JSON" in fund.meldung and "delimiter='\\t'" in fund.meldung and "lineterminator='\\n'" in fund.meldung
    assert _regeln("python", TSV.replace("\\t", ";")) == ["format"]
    assert _regeln("python", TSV.replace('f"{nummer}\\t{name}\\n"', '"\\t".join([nummer, name]) + "\\n"')) == ["format"]
    assert _regeln("python", MIT_CSV) == []
    nur_lesen = TSV.split("def speichern")[0]
    assert _regeln("python", nur_lesen) == [], "eine fremde Datei darf jeder lesen"
    assert _regeln("python", nur_lesen + 'def zeige(a, b):\n    print(f"{a}\\t{b}")\n') == [], "das liest nur ein Mensch"
    assert _regeln("python", 'def f(p, w):\n    p.write_text("x")\n    return "|".join(w), "a|b".split("|")\n') == []
    assert _regeln("python", "def kaputt(:\n") == [], "Syntaxfehler meldet ruff"


def test_was_csv_schreibt_kommt_genau_so_zurück(tmp_path):
    """Der Rat selbst: Was das Modul csv schreibt, liest es wieder, auch was die Datei des Programms unlesbar machte."""
    raum = {}
    exec(MIT_CSV, raum)
    schwierig = [["1", "Tom\tund Eva"], ["2", "zwei\nZeilen"], ["3", "a\rb"], ["4", "C:\\neu"], ["5", 'sagt "ja"; nein'], ["6", ""]]
    raum["speichern"](tmp_path / "x.tsv", schwierig)
    assert raum["laden"](tmp_path / "x.tsv") == schwierig


def test_wer_den_zeilenumbruch_ersetzt_denkt_an_den_schrägstrich():
    hin, zurueck = '    return t.replace("\\n", "\\\\n")\n', '    return t.replace("\\\\n", "\\n")\n'
    (fund,) = guete._selbst("python", f"def hin(t):\n{hin}\n\ndef her(t):\n{zurueck}")
    assert (fund.zeile, fund.code) == (6, "format") and "C:\\neu" in fund.meldung
    assert _regeln("python", f"def hin(t):\n{hin}") == [], "für die Anzeige ist das richtig"


def test_alter_code_bleibt_neuer_zählt(tmp_path):
    (tmp_path / "src").mkdir()
    datei, sprache = tmp_path / "src/buch.py", wege.SPRACHEN["python"]
    datei.write_text(PY_DATUM + "\n\nHEUTE = 1\n", encoding="utf-8")
    assert [b.code for b in guete.selbst(sprache, tmp_path, "src/buch.py")] == ["datum"]
    assert guete.selbst(sprache, tmp_path, "src/buch.py", PY_DATUM.encode()) == []
    assert guete.selbst(sprache, tmp_path, "src/fehlt.py") == []


def test_schon_der_plan_gibt_so_einen_entwurf_zurück(tmp_path):
    """Auch ohne ruff, wie hier im Test (conftest): Diese Regeln kennt die Werkbank selbst."""
    (tmp_path / "src").mkdir()
    (tmp_path / "werkbank.toml").write_text('[techstack]\nstack = "python"\n', encoding="utf-8")
    schnitt = [{"nr": 1, "titel": "Buch", "datei": "src/buch.py", "neu": True, "namen": "datum_pruefen"}]
    a = {"sprache": wege.SPRACHEN["python"]}
    with pytest.raises(planer.NichtInForm, match=r"datum Tag und Monat .* 31\.02\..*strptime"):
        planer.mit_guete(tmp_path, a, schnitt, [], schnitt[0], f"```python\n{PY_DATUM}```\n")


AUFTRAG = """## Entscheide
- „Ich moechte sehen, was laenger weg ist.“

## Schnittstelle
Der Befehl `laenger` zeigt alles, was länger als 30 Tage weg ist.
- Sonst steht da: „Nichts ist länger als 30 Tage verliehen.“
"""


def test_ein_einziges_wort_ohne_umlaut_zählt_in_einem_text_für_den_menschen():
    """Bis drei Wörter schwieg das Kit, denn eines kann ein Name sein. Das Programm hätte dem Menschen „laenger“ gezeigt."""
    assert verschreiber.ohne_umlaute(AUFTRAG) == [], "seine eigenen Worte und der Name eines Befehls bleiben"
    assert verschreiber.ohne_umlaute(AUFTRAG.replace("was länger als", "was laenger als")) == []
    falsch = AUFTRAG.replace("„Nichts ist länger", "„Nichts ist laenger")
    assert ("laenger", "länger") in verschreiber.ohne_umlaute(falsch)


def test_die_karten_kennen_den_kalender():
    """Python, JavaScript und Bash kannten ihn nicht; PHP und Flutter haben datum_gueltig und tagVon aus den Feldern."""
    for sprache, wort in (("python", "strptime"), ("js", "getDate()"), ("bash", "date -d")):
        ordner = WERKBANK / "wissen" / sprache
        karte = (ordner / "fallen.md").read_text(encoding="utf-8")
        assert wort in karte and re.search(r"31\.02\.|3\. März", karte), sprache
        zeile = next(z for z in (ordner / "index.md").read_text(encoding="utf-8").splitlines() if "`fallen.md`" in z)
        assert "Datum" in zeile, f"{sprache}: Eine Stufe mit einem Datum bekommt die Karte"
        assert bauauftrag.schaetze(karte) <= 1500
    assert "`csv`" in (WERKBANK / "wissen/python/dateien.md").read_text(encoding="utf-8")
    assert "31.02." in planer.FOKUS


def test_das_beispiel_der_karte_weist_den_tag_ab():
    karte = (WERKBANK / "wissen/python/fallen.md").read_text(encoding="utf-8")
    raum = {}
    exec(re.search(r"```python\n(.*?)```", karte, re.S).group(1), raum)
    assert raum["tag_aus"]("12.8.2026") == date(2026, 8, 12)
    for falsch in ("31.02.2026", "1.1.26", "", "abc", "12.13.2026"):
        with pytest.raises(ValueError):
            raum["tag_aus"](falsch)


@pytest.mark.skipif(not shutil.which("node"), reason="ohne Node gibt es kein JavaScript")
def test_das_beispiel_in_javascript_weist_den_tag_ab(tmp_path):
    karte = (WERKBANK / "wissen/js/fallen.md").read_text(encoding="utf-8")
    (tmp_path / "fallen.mjs").write_text(re.search(r"```javascript\n(.*?)```", karte, re.S).group(1), encoding="utf-8")
    (tmp_path / "los.mjs").write_text(
        'import { tagAus } from "./fallen.mjs";\nconst wie = (t) => { try { return tagAus(t).toDateString(); } '
        'catch (f) { return f.name; } };\nconsole.log(["12.8.2026", "31.02.2026", "abc", "", "1.13.2026"].map(wie).join("|"));\n',
        encoding="utf-8")
    lauf = subprocess.run(["node", str(tmp_path / "los.mjs")], capture_output=True, text=True, encoding="utf-8", check=False)
    assert lauf.stdout.strip() == "Wed Aug 12 2026|RangeError|RangeError|RangeError|RangeError", lauf.stderr


def test_der_rat_für_bash_stimmt():
    def scheitert(tag):
        return subprocess.run(["date", "-d", tag, "+%F"], capture_output=True, check=False).returncode != 0
    if subprocess.run(["date", "-d", "2026-12-24", "+%F"], capture_output=True, check=False).returncode:
        pytest.skip("dieses date kennt -d nicht")
    assert scheitert("2026-02-31") and scheitert("12.08.2026") and not scheitert("2026-8-2")
