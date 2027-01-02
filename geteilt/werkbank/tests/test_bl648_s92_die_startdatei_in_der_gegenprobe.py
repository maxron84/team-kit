"""Kit-BL-648 (Welle S92): Die Gegenprobe las „Niemand im Programm benutzt diese Dateien“ als Beweis, dass niemand den
Fund auslösen kann. Den Start eines Programms, eine Seite oder einen Befehl ruft aber der Mensch selbst auf."""
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sweep  # noqa: E402

PLAN = "plans/team-kaskade-1-a.md"
PHP = pytest.mark.skipif(shutil.which("php") is None, reason="PHP fehlt")
FAELLE = [
    ("flutter", "src/main.dart", "import 'logik/a.dart';\nvoid main() => print(f(0));\n", "src/logik/a.dart",
     "int f(int x) => 10 ~/ x;\n"),
    pytest.param("php", "src/index.php", "<?php\nrequire __DIR__ . '/logik/a.php';\n?>\n<p><?= f(0) ?></p>\n",
                 "src/logik/a.php", "<?php\nfunction f(int $x): int { return intdiv(10, $x); }\n", marks=PHP),
    ("js", "src/start.js", 'import { f } from "./a.js";\ndocument.title = f(0);\n', "src/a.js",
     "export function f(x) { return [10 / x][0]; }\n"),
    ("python", "src/start.py", "from a import f\n\nif __name__ == \"__main__\":\n    print(f(0))\n", "src/a.py",
     "def f(x):\n    return 10 // x\n"),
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


@pytest.mark.parametrize("stack, start, code, regel, rechnet", FAELLE, ids=["flutter", "php", "js", "python"])
def test_den_start_ruft_der_mensch_auf(projekt, stack, start, code, regel, rechnet):
    wurzel = projekt(stack, {start: code, regel: rechnet})
    text = sweep.anfrage_gegenprobe(wurzel, PLAN, "### f: teilt durch 0", {start: code})
    assert text.count("=== WER DIESE DATEIEN BENUTZT ===") == 1 and sweep.OHNE_RUFER in text
    assert "Niemand" not in text, "das Modell liest es als Beweis gegen den Fund"
    # Wen das Programm selbst benutzt, dessen Aufrufer steht da, wie seit Welle S88
    text = sweep.anfrage_gegenprobe(wurzel, PLAN, "### f: teilt durch 0", {regel: rechnet})
    assert sweep.OHNE_RUFER not in text and f"--- {start} ---" in text and sweep.RUFER.strip("\n") in text


def test_der_satz_sagt_beides():
    """Eine Datei, die noch niemand nennt, ist nicht dasselbe wie der Start: Nur ihn ruft der Mensch auf."""
    kopf, satz = sweep.OHNE_RUFER.split("\n")
    assert kopf == "=== WER DIESE DATEIEN BENUTZT ==="
    assert satz.startswith("Keine andere Datei des Programms nennt sie. ")
    assert "Ist darunter der Start des Programms, eine Seite oder ein Befehl, ruft der Mensch sie selbst auf" in satz


def test_auch_wenn_der_plan_die_startdatei_nicht_nennt(projekt):
    """Welle S134 (Kit-BL-822): Harry verlangte, dass eine Funktion der Startdatei auch ohne ihren Knopf läuft. So ruft
    sie niemand, aber die Gegenprobe blieb aus: Keine andere Datei nennt den Start, und der Plan nannte ihn auch nicht."""
    code = 'export function menue(knopf) {\n  knopf.hidden = true;\n}\nmenue(document.querySelector("#menue"));\n'
    wurzel = projekt("js", {"src/main.js": code})
    (wurzel / PLAN).write_text("# Kaskade 1 — A\n\n**Auftrag:** Eine Seite mit Menü.\n\n## Schnittstelle\n\n- Ein Knopf.\n",
                               encoding="utf-8")
    text = sweep.anfrage_gegenprobe(wurzel, PLAN, "### menue: wirft ohne Knopf", {"src/main.js": code})
    assert sweep.OHNE_RUFER in text and f"Im Ganzen: Eine Seite mit Menü.\n\n{sweep.SCHWEIGT}" in text
    assert "Das spricht nicht gegen den Fund" in sweep.SCHWEIGT, "sonst verwarf sie ein Menü, das nie wieder zugeht"
    assert "Dass sich eine Funktion für sich allein anders verhalten könnte, reicht nicht." in text
    # Ohne Plan sah die Rolle schon alles, was es gibt: Dann fragt niemand noch einmal
    assert sweep.anfrage_gegenprobe(wurzel, "plans/fehlt.md", "### menue: wirft ohne Knopf", {"src/main.js": code}) == ""
