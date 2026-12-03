import pytest
from app.services.compact_quiz import expand_compact_question


def test_server_builds_one_correct_answer_and_copies_exact_evidence():
    question = expand_compact_question({
        "stem": "Học có giám sát dùng dữ liệu nào?",
        "options": ["Có nhãn", "Không nhãn", "Không dữ liệu", "Ngẫu nhiên"],
        "answer_index": 0, "explanation": "Dữ liệu có nhãn.",
        "evidence_ids": ["E1"],
    }, {"E1": ("S1", "Dữ liệu học\n  được gắn nhãn.")})
    assert question.type == "SINGLE_CHOICE"
    assert question.acceptedAnswers == []
    assert [o.correct for o in question.options] == [True, False, False, False]
    assert question.answerCitations[0].sourceId == "S1"
    assert question.answerCitations[0].evidenceQuote == "Dữ liệu học\n  được gắn nhãn."
    assert question.questionCitations == question.explanationCitations


@pytest.mark.parametrize("change", [
    {"answer_index": True}, {"answer_index": -1}, {"answer_index": 4},
    {"options": ["A", " a ", "C", "D"]},
    {"options": ["A", "B", "C"]}, {"evidence_ids": ["NOT_SENT"]},
])
def test_rejects_invalid_answers_duplicates_and_unsent_evidence(change):
    payload = {"stem": "Question?", "options": ["A", "B", "C", "D"],
               "answer_index": 0, "explanation": "Explanation", "evidence_ids": ["E1"]}
    payload.update(change)
    with pytest.raises(ValueError):
        expand_compact_question(payload, {"E1": ("S1", "Exact source text")})


@pytest.mark.asyncio
async def test_ollama_uses_compact_grammar_and_server_owned_citations(settings):
    import json
    import httpx
    from app.schemas.hybrid import GroundedQuizOutput
    from app.services.ollama_qwen_provider import OllamaQwenProvider
    from app.services.quiz_llm_provider import QuizLLMCommand, QuizLLMPart
    source = "Học có giám sát sử dụng dữ liệu học có nhãn.\n  Mỗi quan sát đi kèm giá trị đầu ra mong muốn. Các quan sát mới được dự đoán bằng hàm đã học."
    async def handler(request):
        payload = json.loads(request.content)
        schema = payload["format"]["properties"]["questions"]["items"]["properties"]
        assert schema["answer_index"]["minimum"] == 0
        assert schema["answer_index"]["maximum"] == 3
        assert schema["options"]["minItems"] == schema["options"]["maxItems"] == 4
        assert schema["evidence_ids"]["items"]["enum"] == ["E1"]
        assert "questionCitations" not in schema
        assert "Không được gửi nguồn ngoài phần" not in payload["messages"][1]["content"]
        return httpx.Response(200, json={"message": {"content": json.dumps({
            "status": "OK", "questions": [{"stem": "Dữ liệu học có giám sát có gì?",
            "options": ["Có nhãn", "Không nhãn", "Không dữ liệu", "Ngẫu nhiên"],
            "answer_index": 0, "explanation": "Mỗi quan sát có đầu ra mong muốn.",
            "evidence_ids": ["E1"]}]})}})
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler), base_url="http://test") as client:
        provider = OllamaQwenProvider(settings, client=client)
        result = await provider.generate_quiz(QuizLLMCommand(
            message="Generate", system_instruction="Legacy canonical instructions",
            response_schema=GroundedQuizOutput, question_count=1, batch_index=0, trace_id="compact",
            source_texts={"S1": "Không được gửi nguồn ngoài phần. " * 10, "S2": source},
            allowed_source_ids=frozenset({"S1", "S2"}),
            ollama_parts=(QuizLLMPart('focusSourceIds=["S2"]\n<context>old text</context>', 1),),
        ))
    output = GroundedQuizOutput.model_validate_json(result.answer)
    assert output.questions[0].answerCitations[0].sourceId == "S2"
    assert output.questions[0].answerCitations[0].evidenceQuote == source
    assert output.questions[0].acceptedAnswers == []


@pytest.mark.asyncio
async def test_insufficient_evidence_does_not_retry_or_invent_quiz(settings):
    import json
    import httpx
    from app.schemas.hybrid import GroundedQuizOutput
    from app.services.ollama_qwen_provider import OllamaQwenProvider
    from app.services.quiz_llm_provider import QuizLLMCommand, LLMProviderError
    from app.services.grounded_quiz_service import GroundedQuizService
    calls = []
    async def handler(request):
        calls.append(request)
        return httpx.Response(200, json={"message": {"content": json.dumps({
            "status": "INSUFFICIENT_EVIDENCE", "questions": [], "reason": "Thiếu thông tin."})}})
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler), base_url="http://test") as client:
        provider = OllamaQwenProvider(settings, client=client)
        with pytest.raises(LLMProviderError) as captured:
            await provider.generate_quiz(QuizLLMCommand(
                message="Generate", system_instruction="", response_schema=GroundedQuizOutput,
                question_count=1, batch_index=0, trace_id="insufficient",
                source_texts={"S1": "Mỗi quan sát trong dữ liệu học có giám sát được gắn kèm với một giá trị đầu ra mong muốn. " * 2},
            ))
    assert len(calls) == 1
    assert captured.value.fallback_eligible is False
    mapped = GroundedQuizService._provider_service_error(captured.value)
    assert mapped.status_code == 422
    assert mapped.code == "RAG_DOCUMENT_TEXT_INSUFFICIENT"
    assert mapped.retryable is False


def test_partial_batch_keeps_valid_question_when_another_has_duplicate_options():
    import json
    from app.services.ollama_qwen_provider import OllamaQwenProvider
    valid = {"stem": "Question?", "options": ["A", "B", "C", "D"],
             "answer_index": 0, "explanation": "Explanation", "evidence_ids": ["E1"]}
    invalid = {**valid, "options": ["A", "A", "C", "D"]}
    body = {"message": {"content": json.dumps({"status": "OK", "questions": [valid, invalid]})}}
    result = OllamaQwenProvider._extract_compact_candidates(body, {"E1": ("S1", "Exact source")})
    assert len(result) == 1
    assert result[0].prompt == "Question?"
