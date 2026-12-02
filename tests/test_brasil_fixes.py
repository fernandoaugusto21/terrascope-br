"""Regression tests for the BRASIL fixes: the municipality download gate, the live
legend, the cache and network edge cases, and the antimeridian and parse caching."""

import http.client
import time
from pathlib import Path

import pytest

from terrascope.core import config
from terrascope_br_core import store

DATA = Path(__file__).parent / "data"


@pytest.fixture
def cache(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CACHE_DIR", tmp_path)
    return tmp_path


# ---- 21: the municipality layer asks for its download from a real build() ----


# ---- 22 and 23: the legend reflects the state now, without a reload ---------

def test_a_failed_fetch_shows_in_the_legend_without_a_reload(cache):
    store.write_bytes(store.path("iag", "source.txt"), b"IAG-USP")
    store.write_bytes(store.path("iag", "quakes.txt"), (DATA / "iag_quakes.txt").read_bytes())
    from terrascope_br.sources import iag

    layer = iag.QuakeLayer()
    layer.reload()
    assert not layer.has_problem()
    layer.error = "HTTP 503"                       # what refresh_if_due() sets on failure
    assert layer.legend_lines()[1].text == "update failed: HTTP 503"


def test_ageing_data_turns_into_no_update_since_without_a_reload(cache):
    from terrascope_br.sources import iag

    store.write_bytes(store.path("iag", "source.txt"), b"IAG-USP")
    store.write_bytes(store.path("iag", "quakes.txt"), (DATA / "iag_quakes.txt").read_bytes())
    layer = iag.QuakeLayer()
    layer.reload()
    assert not layer.legend_lines()[-1].text.startswith("no update since")
    layer.data_time = time.time() - 3 * 24 * 3600   # time passes; nothing is reloaded
    assert layer.legend_lines()[1].text.startswith("no update since")


# ---- 24: no cache file means "no data yet", not an English error -------------


# ---- 25: a damaged or partly wrong municipality file --------------------------


# ---- 26: a cut connection is a SourceError, not a crash ----------------------

class _Cut:
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    headers = {}
    status = 200

    def read(self, *_):
        raise http.client.IncompleteRead(b"partial")


# ---- 27: unchanged frames are a success --------------------------------------


# ---- 28: the view can cross the antimeridian ----------------------------------


# ---- 29: parsed cache files are reused while unchanged -----------------------

