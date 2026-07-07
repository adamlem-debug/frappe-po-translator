from pathlib import Path

import polib

from po_localizer.review import ReviewSession


class FakeTerminal:
    def __init__(self, actions, replacements=None):
        self.actions = iter(actions)
        self.replacements = iter(replacements or [])
        self.items = []
        self.failures = []

    def print_review_item(self, **kwargs):
        self.items.append(kwargs)

    def prompt_review_action(self):
        return next(self.actions)

    def prompt_review_translation(self, current):
        return next(self.replacements)

    def print_validation_failure(self, **kwargs):
        self.failures.append(kwargs)


def make_po(path: Path):
    po = polib.POFile()
    po.append(polib.POEntry(msgid="Save {name}", msgstr="Uložit {name}", flags=["fuzzy"]))
    po.append(polib.POEntry(msgid="Delete", msgstr="Smazat"))
    po.save(str(path))


def test_review_accept_and_edit(tmp_path):
    source = tmp_path / "source.po"
    output = tmp_path / "reviewed.po"
    make_po(source)
    terminal = FakeTerminal(["accept", "edit"], ["Odstranit"])
    result = ReviewSession(terminal).run(source, output)
    assert (result.reviewed, result.accepted, result.edited, result.skipped) == (2, 1, 1, 0)
    reviewed = polib.pofile(str(output))
    assert "fuzzy" not in reviewed[0].flags
    assert reviewed[1].msgstr == "Odstranit"


def test_review_rejects_invalid_edit_then_accepts_valid(tmp_path):
    source = tmp_path / "source.po"
    make_po(source)
    terminal = FakeTerminal(["edit", "edit", "quit"], ["Uložit {user}", "Uložit {name}"])
    result = ReviewSession(terminal).run(source, limit=1)
    assert result.edited == 1
    assert len(terminal.failures) == 1
