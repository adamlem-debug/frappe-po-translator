import json

import pytest

from po_localizer.glossary import Glossary


def test_glossary_crud_search_import_export(tmp_path):
    path = tmp_path / "glossary.json"
    glossary = Glossary(path)
    glossary.set("Save", "Uložit")
    glossary.set("Delete", "Smazat")
    assert glossary.load() == {"Delete": "Smazat", "Save": "Uložit"}
    assert glossary.list_entries("ulo") == [("Save", "Uložit")]
    assert glossary.remove("Delete")
    assert not glossary.remove("Missing")

    import_path = tmp_path / "import.json"
    import_path.write_text(json.dumps({"Save": "Replace", "New": "Nový"}), encoding="utf-8")
    result = glossary.import_json(import_path)
    assert (result.imported, result.skipped) == (1, 1)
    assert glossary.load()["Save"] == "Uložit"

    export_path = tmp_path / "out" / "glossary.json"
    assert glossary.export_json(export_path) == 2
    assert json.loads(export_path.read_text(encoding="utf-8"))["New"] == "Nový"


def test_glossary_rejects_empty_source_and_invalid_root(tmp_path):
    glossary = Glossary(tmp_path / "glossary.json")
    with pytest.raises(ValueError, match="cannot be empty"):
        glossary.set("", "x")
    bad = tmp_path / "bad.json"
    bad.write_text("[]", encoding="utf-8")
    with pytest.raises(ValueError, match="JSON must contain an object"):
        glossary.import_json(bad)
