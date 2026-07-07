import json

import pytest

from po_localizer.memory import TranslationMemory


def make_memory(tmp_path):
    return TranslationMemory(tmp_path / "memory.db", legacy_json_path=None)


def test_set_get_search_stats_and_clear(tmp_path):
    memory = make_memory(tmp_path)
    assert memory.get("Save") is None
    memory.set("Save", "Uložit")
    memory.set("Delete", "Smazat")
    assert memory.get("Save") == "Uložit"
    assert [entry.source for entry in memory.search("ulo")] == ["Save"]
    stats = memory.statistics()
    assert stats.entries == 2
    assert stats.database_size_bytes > 0
    assert memory.clear() == 2
    assert memory.statistics().entries == 0


def test_import_export_preserves_existing_by_default(tmp_path):
    memory = make_memory(tmp_path)
    memory.set("Save", "Uložit")
    source = tmp_path / "import.json"
    source.write_text(json.dumps({"Save": "Replace", "New": "Nový"}), encoding="utf-8")
    result = memory.import_json(source)
    assert result.imported == 1
    assert result.skipped == 1
    assert memory.get("Save") == "Uložit"
    export = tmp_path / "nested" / "export.json"
    assert memory.export_json(export) == 2
    assert json.loads(export.read_text(encoding="utf-8")) == {"New": "Nový", "Save": "Uložit"}


def test_import_overwrite_and_invalid_root(tmp_path):
    memory = make_memory(tmp_path)
    memory.set("Save", "Uložit")
    source = tmp_path / "import.json"
    source.write_text(json.dumps({"Save": "Uložit změny"}), encoding="utf-8")
    memory.import_json(source, overwrite=True)
    assert memory.get("Save") == "Uložit změny"
    bad = tmp_path / "bad.json"
    bad.write_text("[]", encoding="utf-8")
    with pytest.raises(ValueError, match="JSON must contain an object"):
        memory.import_json(bad)


def test_search_limit_validation(tmp_path):
    memory = make_memory(tmp_path)
    with pytest.raises(ValueError, match="limit"):
        memory.search("x", limit=0)
