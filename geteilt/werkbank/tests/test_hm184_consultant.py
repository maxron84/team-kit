import lmsteuerung
import consultant


def test_abbruch_wird_bei_normalem_ende_aufgerufen(tmp_path, monkeypatch, kaefig_attrappe):
    """HM-184: Nach normalem Ende von warten() wird sitzung.abbruch() vor __exit__ aufgerufen. alt oder neu (K42):
    ab K42 ruft lauf den Käfig; kaefig_attrappe (conftest) ersetzt ihn, vorher ersetzt sie nichts."""
    ereignisse = []

    class Fehlsitzung:
        def __init__(self, url=None):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            ereignisse.append("exit")
            return False

        def modell(self, *args):
            pass

        def abbruch(self):
            ereignisse.append("abbruch")

    monkeypatch.setattr(lmsteuerung, "Sitzung", Fehlsitzung)

    consultant.lauf(str(tmp_path), warten=lambda: None)

    assert "abbruch" in ereignisse and ereignisse.index("abbruch") < ereignisse.index("exit")
