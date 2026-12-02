"""The `python -m terrascope_br` check: this package's tab and layers, and TerrascopeBrCore's."""

from __future__ import annotations

import importlib.metadata

from terrascope_br import __main__ as check_command
from terrascope_br_core import __main__ as core_check


class _Dist:
    def __init__(self, name: str) -> None:
        self.metadata = {"Name": name}


class _EntryPoint:
    def __init__(self, name: str, dist: str) -> None:
        self.name = name
        self.dist = _Dist(dist)


def _tables(monkeypatch, layers=check_command.EXPECTED_LAYERS, core_layers=core_check.EXPECTED_LAYERS):
    table = {
        core_check.TAB_GROUP: [_EntryPoint("brasil", "terrascope-br")],
        core_check.LAYER_GROUP: [_EntryPoint(name, "terrascope-br") for name in layers]
        + [_EntryPoint(name, "terrascope-br-core") for name in core_layers],
        core_check.PROVIDER_GROUP: [_EntryPoint("br", "terrascope-br-core")],
    }
    monkeypatch.setattr(importlib.metadata, "entry_points", lambda group=None, **_: list(table.get(group, [])))
    monkeypatch.setattr(importlib.metadata, "version", lambda name: "1.1.0")


def test_check_passes_when_both_packages_are_registered(monkeypatch, capsys):
    _tables(monkeypatch)
    assert check_command.check() == []
    assert check_command.main([]) == 0
    assert "terrascope-br: OK with terrascope 1.1.0: tab brasil and 7 layers are registered." in capsys.readouterr().out


def test_a_missing_layer_of_this_package_is_reported(monkeypatch):
    _tables(monkeypatch, layers=("br_fires",))
    assert check_command.check() == ["entry point terrascope.layers / br_quakes is not registered"]


def test_a_missing_core_package_layer_is_reported(monkeypatch, capsys):
    _tables(monkeypatch, core_layers=("br_ufs",))
    problems = check_command.check()
    assert any("br_inmet_alerts" in line for line in problems)
    assert check_command.main([]) == 1 and "terrascope-br: entry point" in capsys.readouterr().out


def test_the_inmet_key_check_is_the_core_package_one(monkeypatch):
    monkeypatch.setattr(core_check, "check_inmet_token", lambda: 7)
    assert check_command.main(["inmet-token"]) == 7
