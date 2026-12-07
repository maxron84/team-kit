import bausteine


def test_smoke_test_stack_dart_gross(tmp_path, monkeypatch):
    """smoke_test mit Großschreibung des Stack-Werts startet den Dart-Befehl, nicht pytest."""
    wurzel = tmp_path / "repo"
    wurzel.mkdir()
    aufgerufene_befehle = []

    def fake_pruefe(wurzel, befehl, frist_s, rein=True):
        aufgerufene_befehle.append(list(befehl))
        return 0, "", 0.0

    monkeypatch.setattr(bausteine, "pruefe", fake_pruefe)
    bausteine.smoke_test(wurzel, stack="DART")
    assert aufgerufene_befehle == [["dart", "test", "--reporter", "json"]]


def test_abnahme_stack_dart_gross(git_repo, monkeypatch):
    """abnahme mit Großschreibung des Stack-Werts startet den Dart-Befehl, nicht pytest."""
    aufgerufene_befehle = []

    def fake_pruefe(wurzel, befehl, frist_s, rein=True):
        aufgerufene_befehle.append(list(befehl))
        return 0, "", 0.0

    monkeypatch.setattr(bausteine, "pruefe", fake_pruefe)
    bausteine.abnahme(git_repo, ["test_target.py"], stack="DART")
    assert aufgerufene_befehle == [["dart", "test", "--reporter", "json", "test_target.py"]]
