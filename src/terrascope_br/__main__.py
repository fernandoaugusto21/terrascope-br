"""`python -m terrascope_br`: check that this environment can load the BRASIL tab.

Terrascope 1.0.0 on PyPI has no plugin support. This package installs on it without
an error, and its tab never appears, so nothing at runtime can warn about it: the
package is not loaded at all. This command reports what is missing instead (the plugin
API of Terrascope 1.1 included), with
TerrascopeBrCore's check(); it also checks TerrascopeBrCore, whose layers the tab lists.

`python -m terrascope_br inmet-token` is TerrascopeBrCore's INMET key check.

Exit status: 0 when the core has the plugin API and the tab and its layers are
registered; 1 otherwise, with one line per problem.
"""

from __future__ import annotations

import sys

from terrascope_br_core import __main__ as core_check

PACKAGE = "terrascope-br"
EXPECTED_TABS = ("brasil",)
EXPECTED_LAYERS = ("br_fires", "br_quakes")
EXPECTED_PROVIDERS: tuple[str, ...] = ()


def check() -> list[str]:
    """The problems found, one line each, for this package and TerrascopeBrCore."""
    problems = core_check.check(PACKAGE, EXPECTED_TABS, EXPECTED_LAYERS, EXPECTED_PROVIDERS)
    shared = core_check.check()
    return problems + [line for line in shared if line not in problems]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args[:1] == ["inmet-token"]:
        return core_check.check_inmet_token()
    layers = EXPECTED_LAYERS + core_check.EXPECTED_LAYERS
    return core_check.report(PACKAGE, check(), EXPECTED_TABS, layers)


if __name__ == "__main__":
    sys.exit(main())
