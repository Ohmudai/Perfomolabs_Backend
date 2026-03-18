from apps.voice_assistant.parser import VoiceCommandParser


def test_parse_putaway_success() -> None:
    parser = VoiceCommandParser()
    result = parser.parse("Put the material from GR 50006789 into bin A12")
    assert result.ok is True
    assert result.intent == "putaway"
    assert result.entities["gr_number"] == "50006789"
    assert result.entities["bin"] == "A12"


def test_parse_create_user_requires_non_guess_fields() -> None:
    parser = VoiceCommandParser()
    result = parser.parse("Create entry for user John with role admin")
    assert result.ok is False
    assert result.intent == "create_user"
    assert result.errors
    assert result.errors[0]["code"] == "missing_required_entities"


def test_parse_unknown_command_returns_error() -> None:
    parser = VoiceCommandParser()
    result = parser.parse("Tell me a joke")
    assert result.ok is False
    assert result.intent is None
    assert result.errors
