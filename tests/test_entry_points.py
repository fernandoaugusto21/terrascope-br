"""The package registers its layers and tab through the core entry points."""

import importlib.metadata

from terrascope_br.sources import iag, inpe
from terrascope_br.tabs import brasil_tabs
from terrascope_br_core.sources import ibge, inmet

LAYER_NAMES = {"br_fires", "br_quakes"}
# TerrascopeBrCore's layers, which the BRASIL tab lists too.
CORE_LAYER_NAMES = {"br_global_rain", "br_global_temp", "br_ufs", "br_municipios", "br_inmet_alerts"}


def _registered_by(package, group):
    return [
        entry_point for entry_point in importlib.metadata.entry_points(group=group)
        if entry_point.dist is not None and entry_point.dist.metadata["Name"] == package
    ]


def _ours(group):
    return _registered_by("terrascope-br", group)


def test_layer_entry_points_are_registered():
    assert {entry_point.name for entry_point in _ours("terrascope.layers")} == LAYER_NAMES
    assert _ours("terrascope.weather_providers") == []   # the city weather is TerrascopeBrCore's


def test_tab_entry_point_is_registered():
    assert [entry_point.name for entry_point in _ours("terrascope.tabs")] == ["brasil"]


def test_tab_lists_this_package_and_the_core_package_layers_only():
    tab = brasil_tabs()[0]
    assert set(tab["layers"]) - {"basemap"} == LAYER_NAMES | CORE_LAYER_NAMES
    core = {entry_point.name for entry_point in _registered_by("terrascope-br-core", "terrascope.layers")}
    assert CORE_LAYER_NAMES <= core


def test_the_brasil_tab_is_national():
    """The road network, the Chuva Online radar and the CGE are TerrascopeRmsp's GRANDE SP tab."""
    tab = brasil_tabs()[0]
    assert not {"br_viario", "br_radar", "br_inundation_cge", "br_gauges"} & set(tab["layers"])
    assert tab["zoom_max"] == 256
    assert "CGE" not in tab["attribution"] and "GeoSampa" not in tab["attribution"]


def test_tab_attribution_credits_every_source():
    attribution = brasil_tabs()[0]["attribution"]
    for layer in (ibge.StateOutlinesLayer, ibge.MunicipalityOutlinesLayer, inpe.FireLayer, iag.QuakeLayer,
                  inmet.InmetAlertsLayer):
        assert layer.credit in attribution
    assert "USGS" in attribution  # the earthquake fallback feed


def test_every_layer_key_is_accepted_by_the_core():
    """The core skips a plugin layer whose key the app reserves or another layer uses."""
    from terrascope.core import plugins

    reserved = plugins.reserved_toggle_keys()
    taken: dict[str, str] = {}
    for entry_point in _ours("terrascope.layers") + _registered_by("terrascope-br-core", "terrascope.layers"):
        layer = entry_point.load()
        problem = plugins.toggle_key_problem(layer.toggle_key, taken, reserved)
        assert problem is None, f"{entry_point.name}: {problem}"
        if layer.toggle_key:
            taken[layer.toggle_key.lower()] = entry_point.name
