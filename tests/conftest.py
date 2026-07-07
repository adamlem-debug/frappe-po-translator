import polib
import pytest


@pytest.fixture
def sample_po_path(tmp_path):
    path = tmp_path / "sample.po"
    po = polib.POFile()
    po.metadata = {"Language": "cs"}
    po.append(polib.POEntry(msgid="Save {name}", msgstr="Uložit {name}"))
    po.append(polib.POEntry(msgid="Open <strong>settings</strong>", msgstr=""))
    po.append(polib.POEntry(msgid="Read https://example.com/docs", msgstr="Čtěte https://example.com/docs"))
    fuzzy = polib.POEntry(msgid="Delete", msgstr="Smazat", flags=["fuzzy"])
    po.append(fuzzy)
    plural = polib.POEntry(
        msgid="One file",
        msgid_plural="Many files",
        msgstr_plural={0: "Jeden soubor", 1: "Více souborů"},
    )
    po.append(plural)
    obsolete = polib.POEntry(msgid="Old", msgstr="Staré")
    obsolete.obsolete = True
    po.append(obsolete)
    po.save(str(path))
    return path
