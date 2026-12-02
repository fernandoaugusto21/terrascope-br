#!/usr/bin/env bash
# The PyInstaller --onedir build of Terrascope with the three packages: dist/terrascope/.
#   build_bundle.sh [extra PyInstaller options]    (Windows adds --collect-all tzdata)
# The entry points live in the packages' metadata: without --copy-metadata the frozen app
# finds no plugin. --onedir: dist/terrascope/ holds the executable and _internal/; a onefile
# build unpacks all of it to a temporary folder on every start and deletes it on every exit.
set -euo pipefail
PYTHON=${PYTHON:-python}
entry="${RUNNER_TEMP:-${TMPDIR:-/tmp}}/terrascope_entry.py"
cat > "$entry" <<'PY'
from terrascope.core.cli import run

if __name__ == "__main__":
    run()
PY
"$PYTHON" -m PyInstaller --clean --noconfirm --onedir --console --name terrascope \
  --copy-metadata terrascope --copy-metadata terrascope-br-core \
  --copy-metadata terrascope-br --copy-metadata terrascope-rmsp \
  --collect-all terrascope --collect-all terrascope_br_core \
  --collect-all terrascope_br --collect-all terrascope_rmsp \
  --collect-all numpy --collect-all PIL --collect-all yaml \
  "$@" "$entry"
