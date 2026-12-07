"""HM-72: commits() folgt der Umbenennung des Plans und endet erst, wenn der Folgeplan ANGELEGT wird."""
import subprocess
from pathlib import Path

import abschluss


def _git(w, *a):
    subprocess.run(["git", "-C", str(w), "-c", "user.name=t", "-c", "user.email=t@t", *a],
                   check=True, capture_output=True)


def _commit(w, datei, text, msg):
    p = Path(w) / datei
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    _git(w, "add", datei)
    _git(w, "commit", "-m", msg)


def _betreffe(w, plan):
    return [c["betreff"] for c in abschluss.commits(w, plan)]


def test_umbenennung_verliert_keine_stufen(tmp_path):
    _git(tmp_path, "init", "-q")
    alt, neu = "plans/team-kaskade-3-alt.md", "plans/team-kaskade-3-neu.md"
    _commit(tmp_path, alt, "Plan der Kaskade drei, mit genug Inhalt fuer die Aehnlichkeit.\n" * 10, "docs: plan")
    _commit(tmp_path, "src/a.py", "a\n", "feat(stufe1): eins")
    _git(tmp_path, "mv", alt, neu)
    _git(tmp_path, "commit", "-m", "docs: umbenannt")
    _commit(tmp_path, "src/b.py", "b\n", "feat(stufe2): zwei")
    assert "feat(stufe1): eins" in _betreffe(tmp_path, neu)


def test_folgeplan_anfassen_beendet_den_bereich_nicht(tmp_path):
    _git(tmp_path, "init", "-q")
    plan = "plans/team-kaskade-3-x.md"
    folge = "plans/team-kaskade-4-y.md"
    _commit(tmp_path, folge, "skizze\n", "docs: folgeplan vorab")
    _commit(tmp_path, plan, "plan\n", "docs: plan")
    _commit(tmp_path, "src/a.py", "a\n", "feat(stufe1): eins")
    _commit(tmp_path, folge, "skizze, Tippfehler\n", "docs: folgeplan tippfehler")
    _commit(tmp_path, "src/b.py", "b\n", "feat(stufe2): zwei")
    assert "feat(stufe2): zwei" in _betreffe(tmp_path, plan)


def test_anlegen_des_folgeplans_beendet_den_bereich(tmp_path):
    _git(tmp_path, "init", "-q")
    plan = "plans/team-kaskade-3-x.md"
    folge = "plans/team-kaskade-4-y.md"
    _commit(tmp_path, plan, "plan\n", "docs: plan")
    _commit(tmp_path, "src/a.py", "a\n", "feat(stufe1): eins")
    _commit(tmp_path, folge, "skizze\n", "docs: folgeplan angelegt")
    _commit(tmp_path, "src/b.py", "b\n", "feat(stufe9): fremd")
    b = _betreffe(tmp_path, plan)
    assert "feat(stufe1): eins" in b and "feat(stufe9): fremd" not in b
