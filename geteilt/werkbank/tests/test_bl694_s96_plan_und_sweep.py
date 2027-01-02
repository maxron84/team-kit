"""Welle S96 (Kit-BL-694, Kit-BL-693): plan und die Prüfrollen kommen mit Anfragen im Voraus zu demselben Ergebnis wie
ohne, mit denselben Fragen und Zeilen im Protokoll, nur schneller; und den Fokus fragt plan erst, wenn der Plan hält.
Das Modell ist eine Attrappe, die je Frage gleich antwortet."""
import json
import re
import shutil
import subprocess
import threading
import time
from pathlib import Path

import pytest

import abnahmetest
import frank
import lmrest
import lmsteuerung
import planer
import sweep
import zugleich

S = chr(0x2014)
Z = "`" * 3
ORT = "plans/team-kaskade-20-x/auftrag.md"
PLAN = "plans/team-kaskade-20-x.md"
AUFTRAG = ("# Auftrag\n\n**Plan:** Kaskade 20 " + S + " X\n**Typ:** Bau\n**Auftrag:** BL-9\n**Vorbild:** keins\n\n"
           "---\n\n## Lage\n\nDrei neue Dateien.\n")
SCHNITT = "".join(f"## Stufe {n} {S} Teil {n}\nneu: src/teil{n}.py\ninhalt: f{n} liefert {n}.\n" for n in (1, 2, 3))


class Modell:
    """Antwortet je Frage gleich, jede nach dauer Sekunden; fragen sind die Texte, zugleich die meisten auf einmal."""

    def __init__(self, dauer=0.0):
        self.fragen, self.zugleich, self.offen, self.dauer, self.treffen = [], 0, 0, dauer, 0
        self.sperre, self.anders, self.fokus_da = threading.Lock(), {}, threading.Event()
        self.gewichen = 0

    def haelt(self, frage):
        """Ob diese Frage noch nicht antworten soll, höchstens 20 Sekunden lang (Voll)."""
        return False

    def geduld(self, frage):
        """Höchstens so viele Sekunden wartet eine Frage auf die anderen (Kit-BL-745): In plan kommen die drei Tests
        zugleich, der Schnitt und die Vorlagen nacheinander."""
        return 20 if frage.startswith(abnahmetest.AUFTRAG_TEST) else 0

    def text(self, frage):
        for teil, antwort in self.anders.items():
            if teil in frage:
                return antwort
        if frage.startswith(planer.SCHNITT):
            return SCHNITT
        if frage.startswith(planer.FOKUS):
            return f"{Z}fokus\nnaht: teil1.f1: liefert 1.\n{Z}\n"
        if frage.startswith(planer.VORLAGE):
            stufe = frage.split("=== DIESE STUFE ===")[1]
            n = next(n for n in (1, 2, 3) if stufe.lstrip().startswith(f"## Stufe {n} "))
            return f"**Umsetzung:** so.\n\n{Z}python\ndef f{n}():\n    return {n}\n{Z}\n"
        if frage.startswith(abnahmetest.AUFTRAG_TEST):
            n = next(n for n in (1, 2, 3) if f"tests/test_k20_stufe{n}.py" in frage)
            return f"{Z}python\nfrom teil{n} import f{n}\n\n\ndef test_f{n}():\n    assert f{n}() == {n}\n{Z}\n"
        if frage.startswith(abnahmetest.AUFTRAG_GEGENLESER):
            return "OK"
        raise AssertionError(frage[:200])

    def __call__(self, url, modell, text, begleiter=None, **werte):
        with self.sperre:
            self.fragen.append(text)
            self.offen += 1
            self.zugleich = max(self.zugleich, self.offen)
        try:
            # Auf einem vollen Rechner kommen die anderen Fragen später: auf sie warten, bis einmal alle da waren
            beginn, geduld = time.monotonic(), self.geduld(text)
            while (time.monotonic() < beginn + self.dauer
                   or self.zugleich < self.treffen and time.monotonic() < beginn + geduld
                   or self.haelt(text) and time.monotonic() < beginn + 20):
                if begleiter is not None and begleiter.abgebrochen:  # sie weicht und zählt erst, wenn sie wieder dran ist
                    with self.sperre:
                        self.fragen.remove(text)
                        self.gewichen += 1
                    raise lmrest.Abgebrochen("")
                time.sleep(0.005)
            if text.startswith(planer.RUNDE[:200]) and self.dauer:
                self.fokus_da.wait(20)  # eine Runde darf nur einen fertigen Fokus nicht wegwerfen
            if text.startswith(planer.FOKUS):
                self.fokus_da.set()
            antwort = self.text(text)
            return lmrest.Ergebnis(text=antwort, prompt_token=len(text), ausgabe_token=len(antwort), denk_token=0,
                                   einlesen_s=0.0, erzeugen_s=0.0, stopgrund="stop", modell=modell)
        finally:
            with self.sperre:
                self.offen -= 1


class Sitzung:
    offen = 0

    def __init__(self, url=None):
        pass

    def __enter__(self):
        Sitzung.offen += 1
        assert Sitzung.offen == 1, "die Sperre hält immer nur eine Sitzung"
        return self

    def __exit__(self, *a):
        Sitzung.offen -= 1
        return False

    def modell(self, name):
        return 0.0

    def plaetze(self, name):
        return 3

    def abgestuerzt(self, name):
        return False

    def abbruch(self):
        pass


@pytest.fixture(autouse=True)
def _lm_studio(monkeypatch):
    Sitzung.offen = 0
    monkeypatch.setattr(lmsteuerung, "Sitzung", Sitzung)


def protokoll(notizen):
    """Die Zeilen im Protokoll ohne das, was von der Uhr abhängt."""
    zeilen = [json.loads(z) for z in (Path(notizen) / "protokoll.jsonl").read_text(encoding="utf-8").splitlines()]
    weg = {"zeit", "sekunden", "einlesen_s", "erzeugen_s", "laden_s", "modell", "karte_wh", "karte_s"}
    return [{k: w for k, w in z.items() if k not in weg} for z in zeilen]


def dateien(wurzel):
    """Je Datei ihr Text, der Name des Modells im Plan ohne Belang: Er nennt seit Welle S105 das geladene."""
    return {p.relative_to(wurzel).as_posix(): re.sub(r"(werkbank\.py plan mit )\S+", r"\1…", p.read_text(encoding="utf-8"))
            for p in sorted(wurzel.rglob("*"))
            if p.is_file() and ".git/" not in p.as_posix() and "__pycache__" not in p.as_posix()}


# --- plan ------------------------------------------------------------------------------------------------------------

@pytest.fixture
def plan(tmp_path, monkeypatch):
    """Fährt plan in einem frischen Projekt; liefert (Code, Meldung, Dateien, Protokoll, Modell)."""
    def fahre(plaetze, dauer=0.0, **anders):
        wurzel, notizen = tmp_path / str(plaetze) / "projekt", tmp_path / str(plaetze) / "notizen"
        for ort in (wurzel, notizen):
            shutil.rmtree(ort, ignore_errors=True)
        (wurzel / ORT).parent.mkdir(parents=True)
        (wurzel / ORT).write_text(AUFTRAG, encoding="utf-8")
        (wurzel / "src").mkdir()
        (wurzel / "src" / "a.py").write_text("def g():\n    pass\n", encoding="utf-8")
        (wurzel / "pyproject.toml").write_text('[tool.pytest.ini_options]\npythonpath = ["src"]\n', encoding="utf-8")
        modell = anders.get("art", Modell)(dauer)
        modell.anders, modell.treffen = anders.get("anders", {}), plaetze if dauer else 0
        monkeypatch.setattr(lmrest, "auftrag", modell)
        monkeypatch.setenv("WERKBANK_ZUGLEICH", str(plaetze))
        monkeypatch.setenv("WERKBANK_NOTIZEN", str(notizen))
        code, meldung = planer.lauf(wurzel, ORT)
        return code, meldung, dateien(wurzel), protokoll(notizen), modell
    return fahre


def test_plan_schreibt_dasselbe_wie_ohne(plan):
    ohne, mit = plan(1), plan(3, dauer=0.03)
    assert ohne[0] == mit[0] == 0, mit[1]
    assert mit[1] == ohne[1] and mit[2] == ohne[2]
    assert sorted(mit[4].fragen) == sorted(ohne[4].fragen) and len(set(mit[4].fragen)) == 11  # jede Frage einmal
    assert ohne[4].zugleich == 1 and mit[4].zugleich == 3
    fokus = [z for z in ohne[3] if z["quelle"].endswith("#fokus")]
    ohne_fokus = [z for z in ohne[3] if z not in fokus]
    assert mit[3] == ohne_fokus[:-1] + fokus + ohne_fokus[-1:]  # nur der Fokus steht später, vor der Zeile des Laufs


class Voll(Modell):
    """Der Fokus und die Gegenleser antworten erst, wenn eine Anfrage gewichen ist. Bis Welle S134 dauerten sie dafür
    0,9 Sekunden; auf einem vollen Rechner war der Lauf dann manchmal noch nicht so weit, und niemand wich (Kit-BL-819).
    halten: die Fragen, die so einen Platz besetzen."""
    halten = frozenset()

    def haelt(self, frage):
        if self.gewichen or not frage.startswith((planer.FOKUS, abnahmetest.AUFTRAG_GEGENLESER)):
            return False
        self.halten |= {frage}
        return True


def test_wer_weicht_kommt_noch_einmal_dran(plan, monkeypatch):
    """Sind alle Plätze besetzt, wenn der Lauf den Gegenleser der ersten Stufe braucht, weicht die jüngste Anfrage im
    Voraus. Auf einem vollen Rechner geschah das von selbst, und der Vergleich oben zählte sie doppelt."""
    ohne, echt = plan(1), zugleich.Betrieb.auftrag

    def erst_wenn_voll(betrieb, modell, text, **werte):
        """Den Gegenleser der ersten Stufe fragt erst jemand, wenn der Fokus und die zwei anderen die Plätze halten."""
        ende = time.monotonic() + 20
        while (text.startswith(abnahmetest.AUFTRAG_GEGENLESER) and "def test_f1" in text and time.monotonic() < ende
               and len(lmrest.auftrag.halten) < 3 and not lmrest.auftrag.gewichen):
            time.sleep(0.005)
        return echt(betrieb, modell, text, **werte)
    monkeypatch.setattr(zugleich.Betrieb, "auftrag", erst_wenn_voll)
    mit = plan(3, dauer=0.03, art=Voll)
    assert mit[4].gewichen >= 1 and ohne[4].gewichen == 0
    assert mit[0] == 0 and mit[2] == ohne[2] and sorted(mit[4].fragen) == sorted(ohne[4].fragen)


def test_ein_roter_plan_wartet_nicht_auf_den_fokus(plan):
    """Kit-BL-693: Im Feld schrieb das Modell zwei Minuten lang den Fokus eines Plans, der danach nicht hielt."""
    rot = {"tests/test_k20_stufe2.py":
           f"{Z}python\nfrom teil2 import f2\n\n\ndef test_f2():\n    assert f2() == 7\n{Z}\n"}
    code, meldung, texte, zeilen, modell = plan(3, anders=rot)
    assert code != 0 and "Stufe 2" in meldung
    assert not [z for z in zeilen if z["quelle"].endswith("#fokus")]
    assert "Der Fokus kommt aus dem Schnitt" not in texte[PLAN] and f"{Z}fokus\n" in texte[PLAN]


def test_eine_runde_wirft_den_fertigen_fokus_nicht_weg(plan):
    """Welle S105 (Kit-BL-714): In der Probe änderte eine Runde zwei Anführungszeichen in einer Vorlage, und der Plan
    wartete am Ende 95 Sekunden, bis das Modell den Fokus noch einmal geschrieben hatte. Kommt ein Name dazu, fragt er neu."""
    def fahre(name):
        def vorlage(wert, dazu=""):
            return f"**Umsetzung:** so.\n\n{Z}python\ndef f3():\n    return {wert}\n{dazu}{Z}\n"
        neu = vorlage(3, f"\n\ndef {name}():\n    return 4\n" if name else "")
        return plan(3, dauer=0.03, anders={planer.RUNDE[:200]: f"Urteil: Vorlage\nGrund: f3 liefert 3.\n{neu}",
                                           f"=== DIESE STUFE ===\n## Stufe 3 {S}": vorlage(7)})
    for name in ("", "g3"):
        code, meldung, texte, _, modell = fahre(name)
        assert code == 0 and "return 7" not in texte[PLAN], meldung
        # Je Text einmal: Macht der Fokus einer dringenderen Frage Platz, kommt er mit demselben Text noch einmal dran.
        # Auf einem vollen Rechner geschah das manchmal, und der Test wurde ohne Grund rot (Welle S123)
        fokus = {f for f in modell.fragen if f.startswith(planer.FOKUS)}
        assert len(fokus) == (2 if name else 1), (name, len(fokus))


def test_nach_dem_lauf_laeuft_nichts_mehr(plan):
    vorher = threading.active_count()
    plan(3)
    assert threading.active_count() == vorher and Sitzung.offen == 0 and zugleich.laeuft() is None


# --- Harry und Marv --------------------------------------------------------------------------------------------------

FUND = ("### f{n} rechnet falsch\n- **Schweregrad**: mittel\n- **Reproschritte**: f{n}() aufrufen\n"
        "- **Erwartung**: {n}\n- **Realität**: 1\n")


@pytest.fixture
def pruefen(tmp_path, monkeypatch):
    """Fährt Harry über drei Punkte; befunde sagt je Punkt, ob das Modell etwas meldet."""
    def git(repo, *a):
        return subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True, text=True).stdout.strip()

    class Pruefer(Modell):
        befunde = ()

        def geduld(self, frage):
            return 20  # alle drei Punkte fragen gleich zu Beginn

        def text(self, frage):
            if frage.startswith(sweep.GEGENPROBE):
                return "GILT: so ist es"
            n = next(n for n in (1, 2, 3) if f"Punkt {n}: teil{n}.py" in frage)
            return FUND.format(n=n) if n in self.befunde else "KEIN FUND"

    def fahre(plaetze, befunde=(), dauer=0.0):
        wurzel, notizen = tmp_path / str(plaetze) / "projekt", tmp_path / str(plaetze) / "notizen"
        for ort in (wurzel, notizen):
            shutil.rmtree(ort, ignore_errors=True)
        (wurzel / "src").mkdir(parents=True)
        (wurzel / "plans").mkdir()
        (wurzel / "plans" / "beutebuch.md").write_text("# Beutebuch\n\n## Funde\n", encoding="utf-8")
        naht = "".join(f"naht: Punkt {n}: teil{n}.py\n" for n in (1, 2, 3))
        (wurzel / PLAN).write_text(f"# Kaskade 20 {S} X\n\n{Z}fokus\n{naht}{Z}\n", encoding="utf-8")
        git(wurzel, "init", "-q")
        for name, wert in (("user.name", "t"), ("user.email", "t@example.com")):
            git(wurzel, "config", name, wert)
        for wert in (0, 1):
            for n in (1, 2, 3):
                (wurzel / "src" / f"teil{n}.py").write_text(f"def f{n}():\n    return {wert}\n", encoding="utf-8")
            git(wurzel, "add", "-A")
            git(wurzel, "commit", "-q", "-m", "x")
        modell = Pruefer(dauer)
        modell.befunde, modell.treffen = befunde, plaetze if dauer else 0
        monkeypatch.setattr(lmrest, "auftrag", modell)
        monkeypatch.setattr(frank, "pruefe", lambda f, w: ())
        monkeypatch.setattr(frank, "auftrag_anlegen", lambda w, f: (0, "ok"))
        monkeypatch.setenv("WERKBANK_ZUGLEICH", str(plaetze))
        monkeypatch.setenv("WERKBANK_NOTIZEN", str(notizen))
        code, bilanz = sweep.sweep(wurzel, "harry", PLAN, "HEAD~1")
        return code, bilanz.split(": ", 1)[1], dateien(wurzel)["plans/beutebuch.md"], protokoll(notizen), modell
    return fahre


@pytest.mark.parametrize("befunde,funde", [((), 0), ((1,), 1), ((3,), 1), ((1, 3), 2)])
def test_harry_findet_dasselbe_wie_ohne(pruefen, befunde, funde, capsys):
    ohne = pruefen(1, befunde)
    zeilen = capsys.readouterr().out
    mit = pruefen(3, befunde, dauer=0.03)
    assert mit[:3] == ohne[:3] and f"Funde {funde}" in mit[1]
    assert capsys.readouterr().out == zeilen  # Punkt 1, 2, 3 in ihrer Folge
    assert [(z["quelle"], z["ergebnis"]) for z in mit[3]] == [(z["quelle"], z["ergebnis"]) for z in ohne[3]]
    assert mit[4].zugleich == 3 and ohne[4].zugleich == 1


def test_ein_spaeterer_punkt_ohne_fund_fragt_nicht_noch_einmal(pruefen):
    """Punkt 1 meldet einen Fund; Punkt 2 und 3 fragten vorher ohne ihn und hatten nichts zu melden."""
    _, _, _, _, modell = pruefen(3, (1,))
    assert len([f for f in modell.fragen if not f.startswith(sweep.GEGENPROBE)]) == 3
    _, _, _, _, modell = pruefen(3, (1, 3))  # Punkt 3 meldet etwas: noch einmal, jetzt mit dem Fund aus Punkt 1
    zweite = [f for f in modell.fragen if "Punkt 3: teil3.py" in f and not f.startswith(sweep.GEGENPROBE)]
    assert len(zweite) == 2 and "HM-1" not in zweite[0] and "HM-1" in zweite[1]
