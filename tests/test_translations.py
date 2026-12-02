"""The package's catalogue: every message translated, and the texts switch with the language."""


import pytest

from terrascope.core import i18n
from terrascope_br._i18n import LOCALE_DIR, _

POT = LOCALE_DIR / "terrascope_br.pot"


@pytest.fixture
def language():
    yield
    i18n.activate("en")


def _pot_messages():
    from babel.messages.pofile import read_po

    with open(POT, "rb") as source:
        catalog = read_po(source)
    return [message.id for message in catalog if message.id]


def test_every_marked_message_has_a_portuguese_translation():
    from babel.messages.pofile import read_po

    po = LOCALE_DIR / "pt_BR" / "LC_MESSAGES" / "terrascope_br.po"
    with open(po, "rb") as source:
        catalog = read_po(source)
    empty = [message.id for message in catalog if message.id and not message.string]
    assert empty == []
    assert set(_pot_messages()) == {message.id for message in catalog if message.id}


def test_texts_follow_the_active_language(language):
    attribution = "Data: IBGE, INPE, IAG-USP, USGS, INMET, RainViewer, Open-Meteo, OpenStreetMap"
    i18n.activate("pt_BR")
    assert _(attribution).startswith("Dados: ")
    i18n.activate("en")
    assert _(attribution) == attribution


def test_the_shared_status_texts_come_from_the_core_package():
    """"no data yet" lives in TerrascopeBrCore's base.SourceLayer and its catalogue."""
    from terrascope_br_core._i18n import _ as core_
    i18n.activate("pt_BR")
    assert core_("no data yet") == "sem dados ainda"
    i18n.activate("en")
    assert core_("no update since %s") % "07/11" == "no update since 07/11"
