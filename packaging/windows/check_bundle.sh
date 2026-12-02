#!/usr/bin/env bash
# Check a built executable: its version, both tabs and every layer with the package that
# registers it, and the inactive SP Águas gauges not registered.
#   check_bundle.sh <path to the terrascope executable>
set -euo pipefail
exe=$1

# "<tab> <origin>" and "<layer> <origin>": the origin column of --list-tabs / --list-layers.
TABS="brasil plugin:terrascope-br
grande_sp plugin:terrascope-rmsp"
LAYERS="br_global_rain plugin:terrascope-br-core
br_global_temp plugin:terrascope-br-core
br_ufs plugin:terrascope-br-core
br_municipios plugin:terrascope-br-core
br_inmet_alerts plugin:terrascope-br-core
br_fires plugin:terrascope-br
br_quakes plugin:terrascope-br
br_viario plugin:terrascope-rmsp
br_radar plugin:terrascope-rmsp
br_inundation_cge plugin:terrascope-rmsp"

"$exe" --version
"$exe" --list-tabs | tr -d '\r' | tee tabs.txt
"$exe" --list-layers | tr -d '\r' | tee layers.txt
failed=0
# --list-tabs: "<marker><number>\t<name>\t<layers>\t<blurb>\t<origin>"; --list-layers: "<name>\t...\t<origin>".
while read -r name origin; do
  awk -F'\t' -v n="$name" -v o="$origin" '$2 == n && $NF == o { found = 1 } END { exit !found }' tabs.txt \
    || { echo "::error::tab $name from $origin is missing"; failed=1; }
done <<< "$TABS"
while read -r name origin; do
  awk -F'\t' -v n="$name" -v o="$origin" '$1 == n && $NF == o { found = 1 } END { exit !found }' layers.txt \
    || { echo "::error::layer $name from $origin is missing"; failed=1; }
done <<< "$LAYERS"
if awk -F'\t' '$1 == "br_gauges" { found = 1 } END { exit !found }' layers.txt; then
  echo "::error::br_gauges is registered (the SP Águas gauges are inactive)"; failed=1
fi
exit $failed
