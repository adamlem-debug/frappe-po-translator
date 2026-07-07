import polib

from po_localizer.check import POChecker


def test_checker_reports_issues_and_skips_untranslated(tmp_path):
    path = tmp_path / "check.po"
    po = polib.POFile()
    po.append(polib.POEntry(msgid="Hello {name}", msgstr="Ahoj {user}"))
    po.append(polib.POEntry(msgid="Read https://example.com", msgstr="Čtěte https://example.com"))
    po.append(polib.POEntry(msgid="Empty", msgstr=""))
    po.save(str(path))

    result = POChecker().check(path)
    assert not result.is_valid
    assert result.checked_translations == 2
    assert result.skipped_untranslated == 1
    assert len(result.issues) == 1
    assert result.issues[0].validator == "placeholder"
