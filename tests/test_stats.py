from po_localizer.stats import POStatisticsAnalyzer


def test_statistics_analyzer(sample_po_path):
    stats = POStatisticsAnalyzer().analyze(sample_po_path)
    assert stats.total_entries == 6
    assert stats.active_entries == 5
    assert stats.translated_entries == 3
    assert stats.untranslated_entries == 2
    assert stats.fuzzy_entries == 1
    assert stats.obsolete_entries == 1
    assert stats.plural_entries == 1
    assert stats.placeholder_entries == 1
    assert stats.html_entries == 1
    assert stats.url_entries == 1
    assert stats.completion_percentage == 60.0
