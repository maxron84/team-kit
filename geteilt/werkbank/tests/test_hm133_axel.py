import os
import subprocess
from pathlib import Path

import axel
import frank
import lmsteuerung
import sweep
import teile


class _Antwort:
    def __init__(self, text):
        self.text = text
        self.einlesen_s = 1.0
        self.erzeugen_s = 2.0
        self.prompt_token = 100
        self.ausgabe_token = 50
        self.denk_token = 10


class _Sitzung:
    def __init__(self, url=None):
        self.url = url

    def modell(self, m):
        return 1.0

    def __enter__(self):
        return self

    def __exit__(self, *a):
        pass


def test_hm133_exit7_antwort_geschrieben(tmp_path, monkeypatch, git_repo):
    wurzel = git_repo
    hm = "HM-042"

    notizen = Path(os.environ["WERKBANK_NOTIZEN"])
    notizen.mkdir(parents=True, exist_ok=True)
    (notizen / "bau").mkdir(exist_ok=True)

    (wurzel / "plans").mkdir(parents=True, exist_ok=True)
    beutebuch = (
        "## Beutebuch\n\n"
        "### HM-042 — Antworttext bei Exit 7 ohne Teile geht verloren\n"
        "- **Angreifer**: Marv (lokal)\n"
        "- **Schweregrad**: mittel\n"
        "- **Status**: an Axel übergeben\n"
        "- **Stand**: 2026-11-05\n"
        "- **Reproducer-Test**: `tests/test_hm133_axel.py`\n"
        "- **Ort des Fixes**: `src/axel.py` (`teiltexte`, `_teile`)\n"
    )
    (wurzel / "plans" / "beutebuch.md").write_text(beutebuch, encoding="utf-8")

    (wurzel / "team" / "tools").mkdir(parents=True, exist_ok=True)
    (wurzel / "team" / "tools" / "beutebuch.py").write_text("# Werkzeug\n", encoding="utf-8")
    monkeypatch.setattr(frank, "WERKZEUG", wurzel / "team" / "tools" / "beutebuch.py")

    (wurzel / "src").mkdir(parents=True, exist_ok=True)
    (wurzel / "src" / "axel.py").write_text("# axel\n", encoding="utf-8")

    bericht = (
        "## Versuch 1\n"
        "Antwort des Modells:\n"
        "```python\n"
        "print(1)\n"
        "```\n"
        "Testausgabe:\n"
        "FAILED\n"
        "\n"
        "## Versuch 2\n"
        "Antwort des Modells:\n"
        "```python\n"
        "print(2)\n"
        "```\n"
        "Testausgabe:\n"
        "FAILED\n"
        "\n"
        "## Versuch 3\n"
        "Antwort des Modells:\n"
        "```python\n"
        "print(3)\n"
        "```\n"
        "Testausgabe:\n"
        "FAILED\n"
    )
    (notizen / "bau" / f"{hm.lower()}-stufe-1-bericht.md").write_text(bericht, encoding="utf-8")

    subprocess.run(["git", "-C", str(wurzel), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(wurzel), "commit", "-q", "-m", "setup"], check=True, capture_output=True)

    antwort_text = "abgeschnittene Antwort von LM Studio"
    erg = _Antwort(antwort_text)

    monkeypatch.setattr(sweep, "suche", lambda url, modell, text: [(erg, "abgeschnitten", 12.3)])
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(teile, "gruppen", lambda liste: [liste])

    axel.axel(wurzel, hm)

    ablage = notizen / "axel" / f"{hm.lower()}-antwort.md"
    assert ablage.is_file() and ablage.read_text(encoding="utf-8") == antwort_text
