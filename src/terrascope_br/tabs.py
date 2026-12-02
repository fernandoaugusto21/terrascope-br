"""The BRASIL tab. Terrascope reads it through the `terrascope.tabs` entry point."""

from __future__ import annotations

from terrascope_br._i18n import _


def brasil_tabs() -> list[dict]:
    attribution = _("Data: IBGE, INPE, IAG-USP, USGS, INMET, RainViewer, Open-Meteo, OpenStreetMap")
    return [
        {
            "name": "brasil",
            "label": "BRASIL",
            "color": "#e15759",
            "blurb": _("Brazil: state and city outlines, fires, quakes, INMET warnings, and global rain and temperature cropped to Brazil"),
            "layers": [
                "basemap",
                "br_global_rain",
                "br_global_temp",
                "br_ufs",
                "br_municipios",
                "br_fires",
                "br_quakes",
                "br_inmet_alerts",
            ],
            "detailed": True,
            # The city temperature labels take the place of the basemap's city names (as on the WEATHER tab).
            "place_names": False,
            # Sources shown only now and then are named by their layers while they show
            # (Layer.credits): the weather source of the selected city (CPTEC/INPE when it
            # gave the forecast).
            "attribution": attribution,
            "view": {"lat": -14, "lon": -52, "zoom": 3},
            # The IBGE outlines stop gaining detail at 256 ("maxima", a vertex every 250 m;
            # see terrascope_br_core.sources.ibge). The closer zooms of the road network are
            # TerrascopeRmsp's GRANDE SP tab.
            "zoom_max": 256,
        }
    ]
