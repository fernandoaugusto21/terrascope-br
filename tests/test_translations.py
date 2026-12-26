"""The package's catalogue: every message translated, and the texts switch with the language."""

from terrascope import testing
from terrascope_br._i18n import LOCALE_DIR, _


def test_every_marked_message_has_a_portuguese_translation():
    testing.check_catalogue(LOCALE_DIR, "terrascope_br")


def test_texts_follow_the_active_language():
    testing.check_translation_switches(_, "Quakes: IAG-USP Seismology Center", "Sismos: ")


def test_the_shared_status_texts_come_from_the_core_package():
    """"no data yet" lives in TerrascopeBrCore's base.SourceLayer and its catalogue."""
    from terrascope_br_core._i18n import _ as core_

    testing.check_translation_switches(core_, "no data yet", "sem dados ainda")
    assert core_("no update since %s") % "07/11" == "no update since 07/11"
