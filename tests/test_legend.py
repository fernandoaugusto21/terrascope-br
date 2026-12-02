"""The legend of each layer stays within two lines, and says something only when the data is not fine."""

import time

import pytest

from terrascope.core.config import CFG  # noqa: F401  (settings are loaded)
from terrascope_br.sources import iag, inpe


def _layers():
    fires = inpe.FireLayer()
    fires.items = [{"lat": -23.5, "lon": -46.6, "satellite": "NOAA-21", "epoch": time.time() - 60}]
    quakes = iag.QuakeLayer()
    quakes.items = [{"id": "x", "epoch": time.time(), "lat": -23.0, "lon": -46.0, "depth": 10.0,
                     "magnitude": 2.0, "mag_type": "mb", "place": "Test", }]
    return [fires, quakes]


@pytest.mark.parametrize("layer", _layers(), ids=lambda layer: layer.name)
def test_fresh_layer_has_title_and_at_most_one_key_line(layer):
    layer.data_time = time.time()
    layer.error = ""
    lines = layer.legend_lines()
    assert len(lines) <= 2
    assert lines[0].text == layer.source_name and lines[0].bold
    assert all(line.text != "updated" for line in lines)  # "updated" is not repeated in the legend


@pytest.mark.parametrize("layer", _layers(), ids=lambda layer: layer.name)
def test_problem_replaces_the_key_with_one_message(layer):
    layer.data_time = time.time() - 365 * 24 * 3600 if layer.name == "br_ufs" else None
    layer.error = "HTTP 503"
    lines = layer.legend_lines()
    assert len(lines) == 2
    assert lines[1].text == layer.status


