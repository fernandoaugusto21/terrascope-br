"""Translation of this package's texts: its own catalogue, domain "terrascope_br",
under locale/<lang>/LC_MESSAGES/terrascope_br.mo, read through TerrascopeBrCore's
translator() (the core supplies the active language and the catalogue loader)."""

from __future__ import annotations

from pathlib import Path

from terrascope_br_core._i18n import N_, translator

DOMAIN = "terrascope_br"
LOCALE_DIR = Path(__file__).resolve().parent / "locale"

_, ngettext = translator(DOMAIN, LOCALE_DIR)

__all__ = ["DOMAIN", "LOCALE_DIR", "N_", "_", "ngettext"]
