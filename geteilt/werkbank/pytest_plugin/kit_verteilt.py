"""Ein Plugin von pytest für den Selbsttest des local kit (Welle S89, Kit-BL-623): Die Suite läuft auf mehrere Prozesse
verteilt (pytest-xdist, --dist loadfile: jede Testdatei bleibt in einem Prozess), und die Zusammenfassung zählt richtig.

Der Installer lädt es mit -p kit_verteilt und legt seinen Ordner in PYTHONPATH, nur in einem Projekt mit --lokal und nur
mit xdist; ohne läuft der Selbsttest wie bisher einer nach dem anderen. Es liegt allein in seinem Ordner, damit in
PYTHONPATH kein Modul der Werkbank eines der Kit-Tests verdeckt.

- Was ein Test selbst startet, sieht von all dem nichts: Der Ordner geht wieder aus PYTHONPATH heraus.
- Die Testdateien mit einer echten App in Flutter laufen zuerst (Welle S99, Kit-BL-685): Eine davon braucht länger als
  hundert andere, und pytest-xdist reiht Dateien nur nach der Zahl ihrer Tests. Käme sie zuletzt dran, warteten am Ende
  alle Prozesse auf einen.
- Die Zähler der Doppelbahn (_QUOTE in team/tests/conftest.py) führt jeder Prozess für sich. Am Ende reicht jeder seine
  an den ersten weiter, der die Zusammenfassung schreibt; sonst fehlten dort Zeilen, etwa „einbahnige Ablage“.
"""
import os
from pathlib import Path

import pytest

HIER = str(Path(__file__).resolve().parent)


def _verbergen():
    rest = [p for p in os.environ.get("PYTHONPATH", "").split(os.pathsep) if p and str(Path(p).resolve()) != HIER]
    if rest:
        os.environ["PYTHONPATH"] = os.pathsep.join(rest)
    else:
        os.environ.pop("PYTHONPATH", None)


_verbergen()


def _quote(config):
    """Die Zähler aus der conftest.py, die pytest geladen hat, oder None."""
    for plugin in config.pluginmanager.get_plugins():
        zaehler = getattr(plugin, "_QUOTE", None)
        if isinstance(zaehler, dict):
            return zaehler
    return None


def _flach(wert):
    """Ein Wert der Zähler (Menge, dict oder einfach) in einer Form, die xdist überträgt."""
    if isinstance(wert, set):
        return ["menge", sorted(str(w) for w in wert)]
    if isinstance(wert, dict):
        return ["dict", {str(k): _flach(v) for k, v in wert.items()}]
    return ["wert", wert]


def _dazu(ziel, name, flach):
    art, wert = flach
    if art == "menge":
        ziel.setdefault(name, set()).update(wert)
    elif art == "dict":
        for k, v in wert.items():
            _dazu(ziel.setdefault(name, {}), k, v)
    else:
        ziel[name] = wert


LANGE = "\n@MIT_FLUTTER\n"  # so markieren die Tests der Werkbank, was eine echte App startet


def _lang(datei):
    """Wie oft eine Testdatei eine echte App startet; 0 auch, wenn sie nicht zu lesen ist."""
    try:
        return Path(datei).read_text(encoding="utf-8").count(LANGE)
    except (OSError, ValueError):
        return 0


@pytest.hookimpl(optionalhook=True)
def pytest_xdist_make_scheduler(config, log):
    if config.getvalue("dist") != "loadfile":
        return None
    from xdist.scheduler import LoadFileScheduling

    class LangeZuerst(LoadFileScheduling):
        """Verteilt wie loadfile, nur die langen Dateien vorweg."""
        lange = None

        def _assign_work_unit(self, node):
            if self.lange is None:
                zahl = {d: _lang(config.rootpath / d) for d in self.workqueue}
                self.lange = sorted((d for d in zahl if zahl[d]), key=zahl.get)
            while self.lange:
                datei = self.lange.pop()
                if datei in self.workqueue:
                    self.workqueue.move_to_end(datei, last=False)
                    break
            super()._assign_work_unit(node)
    return LangeZuerst(config, log)


@pytest.hookimpl(tryfirst=True)
def pytest_sessionfinish(session):
    """In einem der Prozesse: seine Zähler mitgeben."""
    ausgang, quote = getattr(session.config, "workeroutput", None), _quote(session.config)
    if ausgang is not None and quote is not None:
        ausgang["kit_quote"] = {k: _flach(v) for k, v in quote.items()}


@pytest.hookimpl(optionalhook=True)
def pytest_testnodedown(node, error):
    """Im ersten Prozess, je Prozess, der fertig ist: seine Zähler dazu."""
    quote = _quote(node.config)
    if quote is not None:
        for k, v in (getattr(node, "workeroutput", None) or {}).get("kit_quote", {}).items():
            _dazu(quote, k, v)
