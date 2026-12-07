"""Abnahme K16, Stufe 9 (BL-13): werkbank.py ruft um: --lokal oder --entfernt für den Architekten, --ralph für
Ralph; beide Architekten-Schalter zusammen und ein fremder Weg sind Exit 2. Die Hilfe nennt werkbank.toml."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

import abschluss
import aushaertung
import werkbank

WURZEL = Path(__file__).resolve().parent.parent
PLAN = "plans/team-kaskade-9-probe.md"


@pytest.mark.parametrize("argv", [["abschluss", PLAN, "--lokal", "--entfernt"],
                                  ["aushaertung", PLAN, "--lokal", "--entfernt"],
                                  ["aushaertung", PLAN, "--ralph", "cloud"]])
def test_falscher_aufruf_exit_2(argv):
    with pytest.raises(SystemExit) as e:
        werkbank.main(argv)
    assert e.value.code == 2
