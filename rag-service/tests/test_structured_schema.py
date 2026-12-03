from app.schemas.hybrid import GroundedQuizOutput
from app.services.structured_schema import provider_json_schema


def test_quiz_literal_type_uses_single_value_enum_for_gemini_rest() -> None:
    schema = provider_json_schema(GroundedQuizOutput)
    question_type = schema["properties"]["questions"]["items"]["properties"]["type"]

    assert "const" not in question_type
    assert question_type["enum"] == ["SINGLE_CHOICE"]
    assert question_type["type"] == "string"
