import subprocess

import frank
import lmsteuerung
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


def test_protokollzeile_bei_serverausfall(tmp_path, monkeypatch, git_repo):
    wurzel = git_repo

    plan_name = "plan-hm112.md"
    (wurzel / plan_name).write_text(
        "```fokus\nnaht: pruefe_punkt\nbewusst:\n```\n", encoding="utf-8")

    beute = wurzel / frank.BEUTEBUCH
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

    code, _ = sweep.sweep(wurzel, "harry", plan=plan_name, von=von)

    # Closeout K23: die Protokollzeile prüft HM-116 (im Protokoll des Notizordners, nicht als Datei an seinem Ort).
    assert code == 4
