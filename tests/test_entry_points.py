"""The package registers its layers and tab through the core entry points."""

from terrascope import testing

from terrascope_br.sources import iag, inpe
from terrascope_br.tabs import brasil_tabs
from terrascope_br_core.sources import ibge, inmet

LAYER_NAMES = {"br_fires", "br_quakes"}
# TerrascopeBrCore's layers, which the BRASIL tab lists too.
CORE_LAYER_NAMES = {"br_global_rain", "br_global_temp", "br_ufs", "br_municipios", "br_inmet_alerts"}


def test_the_entry_points_are_registered():
    # No weather provider: the city weather is TerrascopeBrCore's.
    testing.check_entry_points("terrascope-br", layers=LAYER_NAMES, tabs=["brasil"])


def test_tab_lists_this_package_and_the_core_package_layers_only():
    tab = brasil_tabs()[0]
    assert set(tab["layers"]) - {"basemap"} == LAYER_NAMES | CORE_LAYER_NAMES
    assert CORE_LAYER_NAMES <= set(testing.layer_order())


def test_the_brasil_tab_is_national():
    """The road network, the Chuva Online radar and the CGE are TerrascopeRmsp's GRANDE SP tab."""
    tab = brasil_tabs()[0]
    assert not {"br_viario", "br_radar", "br_pmsp_cge", "br_gauges"} & set(tab["layers"])
    assert tab["zoom_max"] == 256


def test_the_core_accepts_the_tab():
    testing.check_tab(brasil_tabs()[0])
    assert "attribution" not in brasil_tabs()[0]   # the core derives the line from the layers


def test_every_source_has_a_credit():
    for layer in (ibge.StateOutlinesLayer, ibge.MunicipalityOutlinesLayer, inpe.FireLayer, iag.QuakeLayer,
                  inmet.InmetAlertsLayer):
        assert layer.credit, layer.__name__
    assert "USGS" in iag.QuakeLayer.credit  # the earthquake fallback feed


def test_the_tab_line_names_every_source_once():
    # The derived line is the core's (terrascope.core.tabs.tab_attribution); no kit helper for it yet.
    from terrascope.core import tabs as core_tabs
    from terrascope.core.registry import build_layers

    tab = next(tab for tab in core_tabs.TABS if tab.name == "brasil")
    line = core_tabs.tab_attribution(tab, build_layers())
    sources = line.split(", ")
    assert len(sources) == len(set(sources))
    for credit in ("IBGE", "INPE", "IAG-USP", "USGS", "INMET", "RainViewer", "Open-Meteo"):
        assert credit in sources, line
    assert "CGE" not in sources and "GeoSampa" not in line


def test_every_layer_key_is_accepted_by_the_core():
    """The core skips a plugin layer whose key the app reserves or another layer uses."""
    testing.check_toggle_keys("terrascope-br-core", "terrascope-br")
