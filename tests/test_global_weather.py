"""The global rain and city temperature layers of the BRASIL tab: the crop to
Brazil, the colour scale and legend, the draw order and the switches. The
network is never used: the fetch functions are replaced where a refresh runs."""

import time

import numpy as np
import pytest

from terrascope import testing
from terrascope.api import View
# The core's weather layer is internal: the global rain and temperature layers build on it (the
# exception of the plugin API, see terrascope_br_core.sources.global_weather).
from terrascope.layers.weather import layer as weather_layer
from terrascope_br_core.geo import Ring
from terrascope_br_core.sources import global_weather as gw
from terrascope_br.tabs import brasil_tabs


@pytest.fixture
def offline(monkeypatch):
    """No live requests: the refresh and the city weather stay off."""
    testing.patch_core(monkeypatch, fetching=False)
    monkeypatch.setattr(weather_layer, "FETCH_NEW_DATA_FROM_API", False)


# A square standing in for the IBGE state map: centre of Brazil, Paraguay outside it.
SQUARE = [[-55.0, -20.0], [-45.0, -20.0], [-45.0, -10.0], [-55.0, -10.0], [-55.0, -20.0]]


@pytest.fixture
def brazil_outline(monkeypatch):
    rings = [Ring(SQUARE)]  # the same list object every call, as the cache gives it
    monkeypatch.setattr(gw, "state_rings", lambda: rings)
    yield rings


def _cell_centre(view, x, y):
    return (view.origin_lon + (x + 0.5) * view.lon_span / view.width,
            view.origin_lat - (y + 0.5) * view.lat_span / view.height)


def _brazil_view(zoom=3.0, width=120, height=40):
    return View(-52.0, -14.0, zoom, width, height)


def _world_view(width=160, height=60):
    return View(0.0, 0.0, 1.0, width, height)


def _raster(value, size=512):
    return np.full((size, size), value, dtype=np.float32)


def _frame(age_seconds=0):
    return {"time": int(time.time()) - age_seconds, "host": "h", "path": "p", "nowcast": False}


# -- the tab and the draw order ------------------------------------------------------

def test_brasil_tab_lists_the_global_layers_and_hides_the_basemap_city_names():
    tab = brasil_tabs()[0]
    assert {"br_global_rain", "br_global_temp"} <= set(tab["layers"])
    assert tab["place_names"] is False
    testing.check_tab(tab)  # the core accepts the tab with its keys


# -- rain: crop, colours, legend ------------------------------------------------------


# -- temperature: Brazil only, no radar, no earthquakes -------------------------------

PLACES = [
    (-47.9, -15.8, "Brasilia", True, 4_800_000, "Brazil"),
    (-46.6, -23.5, "Sao Paulo", False, 22_000_000, "Brazil"),
    (-57.6, -25.3, "Asuncion", True, 3_000_000, "Paraguay"),
    (-74.1, 4.6, "Bogota", True, 10_000_000, "Colombia"),
]


def _temp_layer_with(monkeypatch, places=PLACES):
    monkeypatch.setattr(gw, "load_places", lambda: list(places))
    layer = gw.GlobalTempLayer()
    layer._load_places()
    layer._capitals, layer._cities = layer._places_pending
    layer._places_state = "ready"
    return layer


