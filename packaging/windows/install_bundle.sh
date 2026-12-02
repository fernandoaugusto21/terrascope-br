#!/usr/bin/env bash
# Install the four packages of a build, in dependency order, and run each package's own check.
#   install_bundle.sh <core commit> <TerrascopeBrCore commit> <TerrascopeRmsp commit>
# Run from a checkout of this repository (it installs "." last). The repositories can be
# overridden with CORE_REPO, BRCORE_REPO and RMSP_REPO.
set -euo pipefail
core_sha=$1 brcore_sha=$2 rmsp_sha=$3
CORE_REPO=${CORE_REPO:-fernandoaugusto21/Terrascope}
BRCORE_REPO=${BRCORE_REPO:-fernandoaugusto21/TerrascopeBrCore}
RMSP_REPO=${RMSP_REPO:-fernandoaugusto21/TerrascopeRmsp}
PYTHON=${PYTHON:-python}

"$PYTHON" -m pip install --upgrade pip
"$PYTHON" -m pip install "terrascope @ git+https://github.com/$CORE_REPO@$core_sha"
"$PYTHON" -m pip install "terrascope-br-core @ git+https://github.com/$BRCORE_REPO@$brcore_sha"
"$PYTHON" -m pip install "terrascope-rmsp @ git+https://github.com/$RMSP_REPO@$rmsp_sha"
"$PYTHON" -m pip install . pyinstaller
# Each package checks that its entry points are registered (exit 1 and a message otherwise).
"$PYTHON" -m terrascope_br_core
"$PYTHON" -m terrascope_br
"$PYTHON" -m terrascope_rmsp
