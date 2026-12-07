import subprocess

import pytest

import frank
import sweep


def test_sweep_rejects_root_beutebuch(tmp_path, monkeypatch, git_repo):
    wurzel = git_repo

    plan_name = "plan-hm126.md"
    (wurzel / plan_name).write_text(
        "```fokus\nnaht: pruefe_punkt\nbewusst:\n```\n", encoding="utf-8"
    )

    (wurzel / "beutebuch.md").write_text("# Beutebuch\n", encoding="utf-8")

    subprocess.run(["git", "-C", str(wurzel), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(wurzel), "commit", "-q", "-m", "setup"],
                   check=True, capture_output=True)

    werkzeug = tmp_path / "werkzeug.py"
    werkzeug.write_text("# Werkzeug\n", encoding="utf-8")
    monkeypatch.setattr(frank, "WERKZEUG", werkzeug)

    von = subprocess.run(
        ["git", "-C", str(wurzel), "rev-parse", "HEAD~1"],
        check=True, capture_output=True, text=True
    ).stdout.strip()

    with pytest.raises(sweep.SweepFalsch, match="es fehlt"):
        sweep.sweep(wurzel, "harry", plan=plan_name, von=von)
