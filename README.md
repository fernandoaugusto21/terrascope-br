English | [Português (Brasil)](README.pt-BR.md)

# TerrascopeBr

The **BRASIL** tab for [Terrascope](https://github.com/a-shygun/Terrascope), as a plugin, with national Brazilian
sources: IBGE outlines, INPE fire hotspots, IAG-USP earthquakes, INMET warnings, and global rain and city temperatures
cropped to Brazil. Terrascope itself does not need to change for it to load.

It is one of three packages:

| Package | What |
|---|---|
| [TerrascopeBrCore](https://github.com/fernandoaugusto21/TerrascopeBrCore) (`terrascope-br-core`) | Shared code and the layers both tabs use: IBGE outlines, INMET warnings, global rain and temperature, and the city weather of every municipality (INMET, CPTEC/INPE). No tab. |
| **TerrascopeBr** (this one, distribution `terrascope-br`) | The BRASIL tab, INPE fire hotspots and IAG-USP earthquakes; the bundled Windows and Linux builds. |
| [TerrascopeRmsp](https://github.com/fernandoaugusto21/TerrascopeRmsp) (`terrascope-rmsp`) | The GRANDE SP tab: Greater São Paulo and state of São Paulo sources (road network, Chuva Online radar, CGE flood risk and city weather of the capital). |

Requires Terrascope 1.1, the first core with the plugin API (`terrascope.api`, with the entry points `terrascope.layers`
and `terrascope.tabs`). It is on the `main` branch of the fork.

## Install

### Windows and Linux: standalone build

Each build bundles the Terrascope core and the three packages. Windows (Scoop):

    scoop install https://github.com/fernandoaugusto21/TerrascopeBr/releases/latest/download/terrascope-br.json
    scoop update terrascope-br    # to move to a newer build

The Scoop app is `terrascope-br` (it installs `terrascope.exe`), so it does not clash with the core's own `terrascope`
app; do not install both. The repository was called `terrascope-br` until 23/12/2026, and GitHub
redirects the old address, so a build installed from it keeps updating. Linux (x86_64 and arm64, glibc 2.35 or newer): download
`terrascope-br_<version>_linux_<arch>.tar.gz` from the
[newest release](https://github.com/fernandoaugusto21/TerrascopeBr/releases/latest), then:

    tar -xzf terrascope-br_<version>_linux_x86_64.tar.gz    # creates the folder terrascope/
    ./terrascope/terrascope -t brasil

Keep `terrascope` next to its `_internal` folder; to update, extract a newer file over the folder. The release's
`checksums.txt` lists the SHA-256 of every file.

How the builds are made, named and published (`.github/workflows/build-windows.yml`, which builds both systems) is in
[`docs/RELEASING.md`](docs/RELEASING.md). The build runs on each merge into `main` here, and when the core,
TerrascopeBrCore or TerrascopeRmsp signal a change of their `main`.

### From source

Terrascope 1.0.0 on PyPI has no plugin support, so install the fork's `main` first, then TerrascopeBrCore, then this
package (and TerrascopeRmsp for the GRANDE SP tab), in the same environment:

    pip install "terrascope @ git+https://github.com/fernandoaugusto21/Terrascope@main"
    pip install "terrascope-br-core @ git+https://github.com/fernandoaugusto21/TerrascopeBrCore@main"
    pip install -e .                 # from a checkout of this repository
    python -m terrascope_br          # checks the core, the tab and the layers of both packages
    terrascope --list-tabs           # BRASIL appears with origin plugin:terrascope-br
    terrascope -t brasil             # open the tab (it starts on Brazil)

`python -m terrascope_br` exits with 1 and says what is missing when a line of the check fails.
`pip uninstall terrascope-br` removes the tab and its layers; TerrascopeBrCore's layers stay registered for the other
plugins.

## Layers

| Layer (`--disable-layer`) | Key | Source | Refresh | Notes |
|---|---|---|---|---|
| `br_fires` | F | INPE Queimadas | 10 min | hotspots of the last 3 h |
| `br_quakes` | B | IAG-USP catalogue, or USGS if IAG-USP fails | 30 min | last 30 days, Brazil and neighbours |

The tab also lists TerrascopeBrCore's layers: `br_ufs` and `br_municipios` (IBGE outlines), `br_inmet_alerts` (INMET
warnings), `br_global_rain` and `br_global_temp` (rain and city temperatures cropped to Brazil). Their documentation,
and the city weather of Brazilian municipalities, are in TerrascopeBrCore's README.

### Earthquakes: two sources

The IAG-USP catalogue is the main source. It has small events that the USGS feed does not show. When the IAG-USP
query fails (network error, HTTP error, empty or unreadable answer), the layer uses the USGS `all_month` feed for the
same box and window. The legend title and the info box of each quake say which source is in use
(`IAG-USP` or `USGS (fallback)`). If both fail, the layer keeps its last good data, or stays empty with the reason in
the legend when there is none.
After a failed IAG-USP query, the catalogue is not asked again before the next 30-minute cycle, as the IAG-USP
Seismology Centre asked; the retries in between go to the USGS feed alone.

## Legend

Each layer uses at most two legend lines: its title, then either its colour key or one message when the data needs
attention (no data yet, last update failed, or no update since a time). Credits are not repeated in the legend; they
are in the BRASIL tab's attribution line.

## Home view and zoom

The BRASIL tab sets `view: {lat: -14, lon: -52, zoom: 3}`, so the map opens over Brazil, and `zoom_max: 256`: the IBGE
outlines stop gaining detail there (`maxima`, a vertex every 250 m). The closer zooms of the road network are on
TerrascopeRmsp's GRANDE SP tab. The view is applied each time the tab is opened; see the plugin section of the
Terrascope README.

## Behaviour

- Data is cached under `<cache-dir>/br`, the folder TerrascopeBrCore uses too. `terrascope --offline` shows the cached
  data without any request.
- A failed download keeps the last good data, shows the reason in the legend, and backs off before retrying. It
  never raises on screen.
- Requests use the Terrascope User-Agent, gzip, a 40 MB size cap and at least 1 s between requests to the same host.
- The INPE CSV time column is read as UTC. The file does not say which time zone it uses; the local time shown is
  UTC-3.

## Language

All texts are written in English in the source and marked with `_()`. The Portuguese catalogue is
`src/terrascope_br/locale/pt_BR/LC_MESSAGES/terrascope_br.po` (domain `terrascope_br`), read through
TerrascopeBrCore's `translator()`. The language is the one the Terrascope core uses (`--lang`, `app.language`). The
build compiles the catalogues with Babel, as the core does.

To update the catalogue after changing texts:

    pybabel extract -F babel.cfg -k _ -k N_ -k ngettext:1,2 --no-wrap -o src/terrascope_br/locale/terrascope_br.pot .
    pybabel update -i src/terrascope_br/locale/terrascope_br.pot -d src/terrascope_br/locale -D terrascope_br --no-wrap --ignore-obsolete --no-fuzzy-matching
    # fill in the new msgstr entries in the .po, then reinstall (the build hook compiles the .mo)

## Tests

    pip install -e ".[dev]"
    pytest tests

The tests read trimmed samples from `tests/data` (see the README there) and do not use the network. They run on every
pull request and on `main` (Ubuntu and Windows, `.github/workflows/ci.yml`), against the core's and TerrascopeBrCore's
`main`.

## Development and releases

How a change reaches a release, and why `main` merges wait for the checks, is in [`docs/RELEASING.md`](docs/RELEASING.md).

## Sources and terms

Each source keeps its own terms. [`docs/data-terms.md`](docs/data-terms.md) lists, for each endpoint the three packages
read, what the source publishes about reuse, attribution, request limits, commercial use and caching, with the URL and
access date of every statement. Where a source publishes no terms, the document says so. The credits are shown in the
BRASIL tab attribution; the selected city's weather source is named on its own map line while it shows (CPTEC/INPE
whenever its forecast is on screen, as its terms ask).

## License

MIT. Each data source keeps its own terms; see [`docs/data-terms.md`](docs/data-terms.md) and the credits shown in the app.
