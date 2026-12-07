import os
from pathlib import Path

import lmsteuerung
import protokoll
import sweep


class _FehlSitzung:
    def __init__(self, url=None):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def modell(self, name):
        raise lmsteuerung.LmStudioFehler("Sperre belegt")


def test_sweep_exit4_protokoll_json(tmp_path, monkeypatch, git_repo):
    import subprocess

    wurzel = git_repo
    notizen_pfad = Path(os.environ["WERKBANK_NOTIZEN"])
    notizen_pfad.mkdir(parents=True, exist_ok=True)

    plan_name = "plan-hm120.md"
    (wurzel / plan_name).write_text(
        "```fokus\nnaht: pruefe_punkt\nbewusst:\n```\n", encoding="utf-8")

    beute = wurzel / "plans" / "beutebuch.md"
    beute.parent.mkdir(parents=True, exist_ok=True)
    beute.write_text("# Beutebuch\n", encoding="utf-8")

    (wurzel / "src").mkdir(exist_ok=True)
    (wurzel / "src" / "pruefe_punkt.py").write_text("x = 1\n", encoding="utf-8")

    subprocess.run(["git", "-C", str(wurzel), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(wurzel), "commit", "-q", "-m", "setup"],
                   check=True, capture_output=True)
    von = subprocess.run(["git", "-C", str(wurzel), "rev-parse", "HEAD"],
                         check=True, capture_output=True, text=True).stdout.strip()

    (wurzel / "src" / "pruefe_punkt.py").write_text("x = 2\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(wurzel), "add", "src"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(wurzel), "commit", "-q", "-m", "change"],
                   check=True, capture_output=True)

    monkeypatch.setattr(sweep.lmsteuerung, "Sitzung", _FehlSitzung)

    code, meldung = sweep.sweep(wurzel, "harry", plan=plan_name, von=von)

    assert code == 4
    assert "Halt bei Punkt" in meldung

    eintraege = protokoll.lies(notizen_pfad)
    assert len(eintraege) == 1

    eintrag = eintraege[0]
    assert set(eintrag.keys()) == set(protokoll.FELDER)
    assert eintrag["art"] == "harry"
    assert eintrag["ergebnis"] == "fehler"
    assert eintrag["exit"] == 4
    assert "Sperre belegt" in eintrag["grund"]
