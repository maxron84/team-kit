"""Kit-BL-649 (Welle S92): Die Gegenprobe sah, wer die Dateien eines Funds benutzt, aber nicht, was sie selbst rufen.
So ging eine Behauptung über eine Funktion durch, die in einer anderen Datei stand und den Fall längst abfing."""
import re
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sweep  # noqa: E402

PLAN = "plans/team-kaskade-1-a.md"
KOPF = "=== WAS DIESE DATEIEN SELBST RUFEN ==="
PHP = pytest.mark.skipif(shutil.which("php") is None, reason="PHP fehlt")
SPRACHEN = ["flutter", "php", "js", "python", "bash"]
# Sprache, der Start mit seinem Text, die Datei mit der gerufenen Funktion laden, eine Datei, die der Start nicht nennt
FAELLE = [
    ("flutter", "src/main.dart", "import 'daten/a.dart';\nvoid main() => print(laden(''));\n", "src/daten/a.dart",
     "int laden(String x) => int.tryParse(x) ?? 0;\n", "src/daten/b.dart", "int fremd() => 1;\n"),
    pytest.param("php", "src/index.php", "<?php\nrequire __DIR__ . '/daten/a.php';\n?>\n<p><?= laden('') ?></p>\n",
                 "src/daten/a.php", "<?php\nfunction laden(string $x): int { return (int) $x; }\n", "src/daten/b.php",
                 "<?php\nfunction fremd(): int { return 1; }\n", marks=PHP),
    ("js", "src/start.js", 'import { laden } from "./a.js";\ndocument.title = laden("");\n', "src/a.js",
     "export function laden(x) {\n  return Number(x) || 0;\n}\n", "src/b.js",
     "export function fremd() {\n  return 1;\n}\n"),
    ("python", "src/start.py", 'from a import laden\n\nif __name__ == "__main__":\n    print(laden(""))\n', "src/a.py",
     "def laden(x):\n    return int(x or 0)\n", "src/b.py", "def fremd():\n    return 1\n"),
    ("bash", "src/start.sh", '#!/usr/bin/env bash\nsource "${BASH_SOURCE[0]%/*}/a.sh"\nladen ""\n', "src/a.sh",
     'laden() {\n    printf "%s\\n" "${1:-0}"\n}\n', "src/b.sh", 'fremd() {\n    printf "1\\n"\n}\n'),
]


@pytest.fixture
def projekt(git_repo):
    def bauen(stack, dateien):
        (git_repo / "werkbank.toml").write_text(f'[techstack]\nstack = "{stack}"\n', encoding="utf-8")
        for name, inhalt in dateien.items():
            (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
            (git_repo / name).write_text(inhalt, encoding="utf-8")
        (git_repo / "plans").mkdir(exist_ok=True)
        zeilen = "".join(f"- `{name}`: rechnet.\n" for name in dateien)
        (git_repo / PLAN).write_text(f"# Kaskade 1 — A\n\n## Schnittstelle\n\n{zeilen}", encoding="utf-8")
        return git_repo
    return bauen


def _abschnitt(text, kopf):
    """Der Abschnitt unter kopf bis zum nächsten === …; leer, wenn es ihn nicht gibt."""
    return re.split(r"^=== ", text.split(kopf)[1], flags=re.MULTILINE)[0] if kopf in text else ""


@pytest.mark.parametrize("stack, start, code, ort, laden, daneben, fremd", FAELLE, ids=SPRACHEN)
def test_die_gerufene_funktion_steht_dabei(projekt, stack, start, code, ort, laden, daneben, fremd):
    wurzel = projekt(stack, {start: code, ort: laden, daneben: fremd})
    text = sweep.anfrage_gegenprobe(wurzel, PLAN, "### laden lässt einen leeren Text durch", {start: code})
    assert text.count(KOPF) == 1 and sweep.GERUFEN.strip("\n") in text
    gerufen = _abschnitt(text, KOPF)
    assert f"--- {ort} ---" in gerufen and laden.rstrip("\n") in gerufen
    assert start not in gerufen, "die Datei der Naht steht schon oben"
    assert daneben not in gerufen, "was niemand ruft, hilft niemandem"
    koepfe = re.findall(r"^=== (.*) ===$", text, re.MULTILINE)
    assert koepfe[-3:] == ["WER DIESE DATEIEN BENUTZT", "WAS DIESE DATEIEN SELBST RUFEN", "WAS DER AUFTRAG DAZU SAGT"]


@pytest.mark.parametrize("stack, start, code, ort, laden, daneben, fremd", FAELLE, ids=SPRACHEN)
def test_wer_nichts_ruft_hat_keinen_abschnitt(projekt, stack, start, code, ort, laden, daneben, fremd):
    wurzel = projekt(stack, {start: code, ort: laden, daneben: fremd})
    text = sweep.anfrage_gegenprobe(wurzel, PLAN, "### laden lässt einen leeren Text durch", {ort: laden})
    assert KOPF not in text and f"--- {start} ---" in _abschnitt(text, "=== WER DIESE DATEIEN BENUTZT ===")


def test_keine_datei_steht_doppelt_da(projekt):
    """Zwei Dateien, die einander rufen: Die andere steht schon unter den Aufrufern."""
    a, b = "import b\n\n\ndef vor():\n    return b.nach(1)\n", "import a\n\n\ndef nach(x):\n    return x or a.vor()\n"
    wurzel = projekt("python", {"src/a.py": a, "src/b.py": b})
    text = sweep.anfrage_gegenprobe(wurzel, PLAN, "### vor: dreht sich im Kreis", {"src/a.py": a})
    assert text.count("--- src/b.py ---") == 1 and KOPF not in text


def test_wovon_der_fund_spricht_kommt_zuerst(projekt):
    """Reicht der Platz nicht für alles, geht das Wichtige vor: die Funktion, über die der Fund etwas behauptet."""
    start = "from a import viel\nfrom b import laden\n\nprint(viel(), laden(''))\n"
    wurzel = projekt("python", {
        "src/start.py": start, "src/a.py": "def viel():\n    return [\n" + "        1,\n" * 20 + "    ]\n",
        "src/b.py": "import os\n\n\ndef laden(x):\n    return int(x or 0)\n\n\ndef anderes():\n    return os.name\n"})

    def reihe(meldung, platz):
        text = sweep.gerufen(wurzel, {"src/start.py": start}, (), meldung, platz)
        return re.findall(r"^--- src/(\w)\.py ---\n(```|\()", text, re.MULTILINE), text
    assert reihe("", 2000)[0] == [("a", "```"), ("b", "```")]
    assert reihe("`laden` wirft", 2000)[0] == [("b", "```"), ("a", "```")]
    folge, text = reihe("`laden` wirft", 100)
    assert folge == [("b", "```"), ("a", "(")] and "def laden(x):" in text and "def anderes" not in text
    folge, text = reihe("", 260)
    assert folge == [("a", "```"), ("b", "(")], "ohne Hinweis im Fund der Reihe nach"
    folge, text = reihe("", 300)
    assert folge == [("a", "```"), ("b", "```")] and "def anderes" not in text, "von jeder das Genannte"
    text = sweep.anfrage_gegenprobe(wurzel, PLAN, "### `laden` wirft", {"src/start.py": start})
    assert text.index("--- src/b.py ---") < text.index("--- src/a.py ---")


GROSS = ("import os\n\n\ndef laden(x):\n    return int(x or 0)\n\n\ndef anderes():\n    return os.name\n"
         + "# viel\n" * 200)


@pytest.mark.parametrize("platz, da", [(2000, "alles"), (400, "die Funktion"), (20, "der Name")])
def test_eine_grosse_datei(projekt, platz, da):
    start = "from a import laden\n\nprint(laden(''))\n"
    wurzel = projekt("python", {"src/start.py": start, "src/a.py": GROSS})
    text = sweep.gerufen(wurzel, {"src/start.py": start}, hoechstens=platz)
    assert ("def laden(x):\n    return int(x or 0)\n" in text) is (da != "der Name")
    assert ("def anderes" in text) is (da == "alles")
    assert ("(rufen sie auch, hier zu lang: laden)" in text) is (da == "der Name") and "--- src/a.py ---" in text


def test_nur_ganze_namen_und_ein_leerer_ordner(projekt, tmp_path):
    start = "def zeige():\n    return laden_alt()\n"
    wurzel = projekt("python", {"src/start.py": start, "src/a.py": "def laden():\n    return 1\n"})
    assert sweep.gerufen(wurzel, {"src/start.py": start}) == ""
    assert sweep.gerufen(tmp_path / "leer", {"src/start.py": start}) == ""


def test_was_schon_gezeigt_ist_bleibt_weg(projekt):
    start = "from a import laden\n\nprint(laden(''))\n"
    wurzel = projekt("python", {"src/start.py": start, "src/a.py": "def laden(x):\n    return x\n"})
    assert "--- src/a.py ---" in sweep.gerufen(wurzel, {"src/start.py": start})
    assert sweep.gerufen(wurzel, {"src/start.py": start}, ["src/a.py"]) == ""
