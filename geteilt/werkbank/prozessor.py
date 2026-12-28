# Bahn: beide | Gegenstueck: keines (Teil der Werkbank)
"""Was der Prozessor an Strom braucht (Welle S97, Kit-BL-695), ohne Root-Rechte und ohne ein Programm.

WARUM
    Der Owner am 2026-12-28: „Außerdem auch noch die lokale Kostenermittlung bitte auf das ganze System ausweiten, nicht
    nur die GPU.“ Die Grafikkarte zählt ihre Energie selbst (strom.py). Der Prozessor zählt auch, aber Linux zeigt den
    Zähler seit 2020 nur root, und root bekommt hier kein Programm.

WIE, der erste Weg, der geht
    1. Der Zähler (RAPL, /sys/class/powercap/intel-rapl:<n>/energy_uj), wenn der Mensch ihn für alle lesbar gemacht hat.
    2. Der Sensor in der eingebauten Grafik eines AMD-Prozessors (gpu_metrics, average_socket_power): was der ganze
       Prozessor gerade zieht, für jeden lesbar. An der Maschine des Owners gemessen: 14 bis 25 Watt ohne Arbeit, 75
       bis 113 mit allen Kernen.
    3. Gerechnet aus der Auslastung (/proc/stat, auf Windows GetSystemTimes), mit Werten eines Prozessors mit 8 Kernen.
    Solange jemand misst, liest ein Faden jede Sekunde und zählt zusammen; danach endet er.
"""

import ctypes
import glob
import os
import re
import struct
import sys
import threading
import time
from pathlib import Path

TAKT_S = 1.0
RAPL = "/sys/class/powercap/intel-rapl:*"
AMD = "/sys/class/drm/card*/device/gpu_metrics"
LAST = "/proc/stat"
LEER_W, VOLL_W, KURVE = 18.0, 100.0, 0.75  # Watt ohne Arbeit und mit allen Kernen; KURVE an 245 Proben angepasst
GRENZE_W = 400  # mehr zieht kein Prozessor: Eine größere Zahl des Sensors sind Milliwatt
GEMESSEN, GERECHNET = "gemessen", "gerechnet"


class _Rapl:
    """Der Zähler des Prozessors in Mikrojoule, je Sockel einer; er beginnt nach max_energy_range_uj von vorn."""

    art = GEMESSEN

    def __init__(self, ordner):
        self.ordner = ordner
        self.grenzen = [int((o / "max_energy_range_uj").read_text()) for o in ordner]
        self.alt = self._lesen()

    @classmethod
    def finden(cls):
        ordner = [Path(o) for o in sorted(glob.glob(RAPL)) if re.fullmatch(r"intel-rapl:\d+", Path(o).name)]
        ordner = [o for o in ordner if (o / "name").read_text().startswith("package")]
        return cls(ordner) if ordner else None

    def _lesen(self):
        return [int((o / "energy_uj").read_text()) for o in self.ordner]

    def joule(self, dauer):
        neu = self._lesen()
        summe = sum(n - a if n >= a else n - a + g for n, a, g in zip(neu, self.alt, self.grenzen))
        self.alt = neu
        return summe / 1e6


class _Sensor:
    """average_socket_power aus gpu_metrics. Der Kopf der Tabelle nennt ihre Fassung (Bytes 2 und 3); in 2.1 bis 2.4
    steht der Wert an Byte 40 (kgd_pp_interface.h im Kernel). Je Prozessor sind es Watt oder Milliwatt."""

    art = GEMESSEN

    def __init__(self, datei):
        self.datei = datei
        self.alt = self._watt()

    @classmethod
    def finden(cls):
        for datei in sorted(glob.glob(AMD)):
            roh = Path(datei).read_bytes()
            if len(roh) >= 42 and roh[2] == 2 and 1 <= roh[3] <= 4 and roh[40:42] not in (b"\xff\xff", b"\x00\x00"):
                return cls(Path(datei))
        return None

    def _watt(self):
        (wert,) = struct.unpack_from("<H", self.datei.read_bytes(), 40)
        return wert if wert <= GRENZE_W else wert / 1000

    def joule(self, dauer):
        neu = self._watt()
        mittel, self.alt = (self.alt + neu) / 2, neu
        return mittel * dauer


class _Auslastung:
    """Watt aus der Auslastung aller Kerne: ohne Arbeit LEER_W, voll VOLL_W."""

    art = GERECHNET

    def __init__(self, lesen):
        self.lesen, self.alt, self.anteil = lesen, lesen(), 0.0

    @classmethod
    def finden(cls):
        if sys.platform == "win32":
            return cls(_zeiten_windows)
        return cls(_zeiten_linux) if os.path.exists(LAST) else None

    def joule(self, dauer):
        neu = self.lesen()
        zeit = neu[1] - self.alt[1]
        if zeit > 0:  # sonst ist seit dem letzten Mal kein Takt vergangen, und der Anteil davor gilt weiter
            self.anteil, self.alt = min(1.0, max(0.0, (neu[0] - self.alt[0]) / zeit)), neu
        return (LEER_W + (VOLL_W - LEER_W) * self.anteil ** KURVE) * dauer


def _zeiten_linux():
    """(beschäftigt, zusammen) aller Kerne in Takten; Spalten 4 und 5 sind Leerlauf und Warten auf die Platte."""
    with open(LAST, encoding="ascii", errors="replace") as datei:
        werte = [int(w) for w in datei.readline().split()[1:9]]
    return sum(werte) - werte[3] - werte[4], sum(werte)


def _zeiten_windows():
    """Wie _zeiten_linux: GetSystemTimes liefert Leerlauf, Kern (mit dem Leerlauf) und Anwender in 100 ns."""
    leer, kern, anwender = ctypes.c_uint64(), ctypes.c_uint64(), ctypes.c_uint64()
    if not ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(leer), ctypes.byref(kern), ctypes.byref(anwender)):
        raise OSError("GetSystemTimes")
    zusammen = kern.value + anwender.value
    return zusammen - leer.value, zusammen


def _quelle():
    """Der erste Weg, der geht; None, wenn keiner geht."""
    for weg in (_Rapl, _Sensor, _Auslastung):
        try:
            quelle = weg.finden()
            if quelle is not None:
                quelle.joule(0.0)
                return quelle
        except (OSError, ValueError, struct.error):
            continue
    return None


class Zaehler:
    """Zählt die Energie des Prozessors, solange jemand misst (an bis aus)."""

    def __init__(self):
        self.sperre, self.nutzer, self.summe = threading.RLock(), 0, 0.0
        self.quelle, self.gesucht, self.zuletzt, self.faden = None, False, 0.0, None

    def art(self):
        """GEMESSEN, GERECHNET oder None, wenn es keinen Weg gibt."""
        with self.sperre:
            if not self.gesucht:
                self.quelle, self.gesucht = _quelle(), True
            return self.quelle.art if self.quelle is not None else None

    def an(self):
        """Joule bis jetzt; ab hier zählt er, bis aus. None, wenn es keinen Weg gibt."""
        with self.sperre:
            if self.art() is None:
                return None
            if not self.nutzer:
                self.quelle.joule(0.0)  # ab hier; was davor war, zählt nicht
                self.zuletzt = time.monotonic()
                self.faden = threading.Thread(target=self._takt, name="prozessorstrom", daemon=True)
                self.faden.start()
            else:
                self._weiter()
            self.nutzer += 1
            return self.summe

    def aus(self):
        """Joule bis jetzt; das Gegenstück zu an."""
        with self.sperre:
            if self.nutzer:
                self._weiter()
                self.nutzer -= 1
            return self.summe if self.quelle is not None else None

    def _weiter(self):
        jetzt = time.monotonic()
        try:
            self.summe += self.quelle.joule(jetzt - self.zuletzt)
        except (OSError, ValueError, struct.error):  # der Sensor schweigt gerade; das nächste Mal zählt die Zeit mit
            return
        self.zuletzt = jetzt

    def _takt(self):
        ich = threading.current_thread()
        while True:
            time.sleep(TAKT_S)
            with self.sperre:
                if not self.nutzer or self.faden is not ich:
                    return
                self._weiter()


ZAEHLER = Zaehler()
