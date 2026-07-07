import pytest

from po_localizer.validators import ValidationPipeline


@pytest.mark.parametrize(
    ("source", "target", "validator"),
    [
        ("Hello {name}", "Ahoj {user}", "placeholder"),
        ("<strong>Hello</strong>", "<em>Ahoj</em>", "html"),
        ("Run `command`", "Spusťte `other`", "markdown"),
        ("Read https://example.com", "Čtěte https://wrong.example.com", "url"),
        ("Copy $SOURCE", "Zkopírujte $TARGET", "variable"),
    ],
)
def test_pipeline_identifies_failing_validator(source, target, validator):
    result = ValidationPipeline().validate(source, target)
    assert not result.ok
    assert result.validator == validator
    assert result.message.startswith(f"{validator}:")


def test_pipeline_accepts_preserved_structures():
    source = "Hello {name}. Read [docs](https://example.com) and use $HOME."
    target = "Ahoj {name}. Čtěte [dokumentaci](https://example.com) a použijte $HOME."
    assert ValidationPipeline().validate(source, target).ok
