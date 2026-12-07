import os

import pytest

import aushaertung


def test_bahn_none_nt(monkeypatch):
    monkeypatch.setattr(os, "name", "nt")
    assert aushaertung._bahn(None) == "pwsh"


def test_bahn_none_posix(monkeypatch):
    monkeypatch.setattr(os, "name", "posix")
    assert aushaertung._bahn(None) == "bash"


def test_bahn_bash():
    assert aushaertung._bahn("bash") == "bash"


def test_bahn_pwsh():
    assert aushaertung._bahn("pwsh") == "pwsh"


def test_bahn_invalid():
    with pytest.raises(ValueError, match="bahn: zsh: erlaubt sind bash, pwsh"):
        aushaertung._bahn("zsh")
