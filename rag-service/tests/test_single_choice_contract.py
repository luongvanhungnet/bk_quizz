import pytest
from pydantic import ValidationError

from app.schemas.hybrid import GroundedQuizQuestionOutput
from app.schemas.user_document import QuizQuestionCounts


def question(**overrides):
    return dict(type="SINGLE_CHOICE", prompt="Question?", explanation="Explanation",
                options=[dict(text=str(i), correct=i == 0) for i in range(4)], **overrides)


def test_accepts_four_options_with_one_correct_answer():
    assert len(GroundedQuizQuestionOutput(**question()).options) == 4


@pytest.mark.parametrize("kind", ["MULTIPLE_SELECT", "FILL_BLANK"])
def test_rejects_unsupported_types(kind):
    payload = question()
    payload["type"] = kind
    with pytest.raises(ValidationError):
        GroundedQuizQuestionOutput(**payload)


@pytest.mark.parametrize("correct_count", [0, 2, 3, 4])
def test_rejects_invalid_correct_answer_count(correct_count):
    payload = question()
    for i, option in enumerate(payload["options"]):
        option["correct"] = i < correct_count
    with pytest.raises(ValidationError):
        GroundedQuizQuestionOutput(**payload)


@pytest.mark.parametrize("count", [0, 3, 5])
def test_rejects_invalid_option_count(count):
    payload = question()
    payload["options"] = [dict(text=str(i), correct=i == 0) for i in range(count)]
    with pytest.raises(ValidationError):
        GroundedQuizQuestionOutput(**payload)


@pytest.mark.parametrize("field", ["multipleSelect", "fillBlank"])
def test_rejects_generation_of_unsupported_question_types(field):
    with pytest.raises(ValidationError):
        QuizQuestionCounts(singleChoice=1, **{field: 1})
