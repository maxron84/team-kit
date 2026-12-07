# Benchmarks für die Werkbank (BL-15)

Geladen mit `werkbank.py benchmark laden` (oder `python -I team/werkbank/messstand/benchmarks_laden.py`)
je Maschine nach `~/.werkbank/benchmarks/` (`WERKBANK_HEIM`), nie ins Repo.
Fester Stand je Quelle, geprüft gegen Git-Commit, SHA-256 (Hugging Face) oder Git-Blob (GitHub). Nur
Aufgabendaten, keine Umgebungen; ausgeführt ist davon bisher nichts. Stand 2026-10-28, 56 MB samt
Git-Historie. Planung: Skizze 5 in `Feld H`.

**A — hier lauffähig** (nur Python, ohne Docker):

| Name | Art · Reichweite | Aufgaben | Lizenz | Quelle | Hinweis |
|---|---|---|---|---|---|
| aider-polyglot | Code nach Vorgabe · Datei | 34 Python (225 in 6 Sprachen) | Repo ohne Lizenzdatei; Übungen von Exercism (MIT) | github.com/Aider-AI/polyglot-benchmark | die anderen Sprachen brauchen ihre Toolchain |
| quixbugs | Fehler in einer Zeile · Funktion | 40 | MIT | github.com/jkoppel/QuixBugs | pytest; manche Tests brauchen eine Frist |
| humanevalfix | Fehler mit Symptom · Funktion | 164 | MIT | HF `bigcode/humanevalpack`, Python | Parquet; Asserts in `check()`, Testdatei bauen |
| canitedit | Anweisungs-Edit · Datei | 105, je zwei Anweisungen | MIT | HF `nuprl/CanItEdit` | Parquet; teils numpy, pandas, torch, z3 |
| classeval | Code nach Vorgabe · Klasse | 100 | Code MIT, Daten CC BY-NC 4.0 (nicht kommerziell) | github.com/FudanSELab/ClassEval, `data/ClassEval_data.json` | |
| aider-refactor | Refactoring · große Datei | 89 | Apache-2.0 | github.com/Aider-AI/refactor-benchmark | Test prüft nur die Struktur (AST); Quelldatei im Median 27 KB, 59 unter 50 KB |

**B — Repo-Ebene, Referenz** (je Aufgabe ein Repo-Klon und eine Umgebung; hier heute nicht lauffähig):

| Name | Art · Sprache | Aufgaben | Lizenz | Quelle | Hinweis |
|---|---|---|---|---|---|
| swe-rebench-leaderboard | Fehler, Feature · Python | 860, Monate 2025-01 bis 2026-03 | CC-BY-4.0 und Lizenz des Repos | HF `nebius/SWE-rebench-leaderboard` | je Aufgabe ein pip- und pytest-Rezept; die aus 2026 wollen Python 3.13 |
| swe-bench-pro | Fehler, Feature · Go, Python, JS, TS | 642, davon Python 237 | Werkzeug MIT, Aufgaben unter Lizenz des Repos | HF `ScaleAI/SWE-bench_Pro`, V2 | frischester Satz (2026-09); Docker |
| swe-bench-verified | Fehler · Python | 500 | Datenkarte ohne Lizenz | HF `princeton-nlp/SWE-bench_Verified` | nur zum Vergleich: kontaminiert, Docker, Python 3.6–3.11 |
| swe-bench-multilingual | Fehler · 9 Sprachen | 300 | MIT | HF `SWE-bench/SWE-bench_Multilingual` | Docker und Toolchains |

- **Frische:** Qwen3.8 erschien im August 2026. Nur `swe-bench-pro` ist jünger; alle anderen Aufgaben
  waren vorher öffentlich. Sie messen Fähigkeiten, nicht den Umgang mit Neuem.
- **Parquet lesen:** `pyarrow` fehlt im System-Python. HumanEvalFix und CanItEdit liegen deshalb
  zusätzlich als JSONL daneben, einmalig umgesetzt mit `pyarrow` in einer eigenen Umgebung (Weg im
  Kopf von `benchmarks_laden.py`), Prüfsumme im Lader; der Messstand (Kaskade 5) liest nur JSONL.
- **Herkunft der Zahlen:** Recherche vom 2026-10-28 (APIs von Hugging Face und GitHub, Datenkarten,
  READMEs); die Aufgabenzahlen der Git-Quellen und von ClassEval sind nachgezählt.
