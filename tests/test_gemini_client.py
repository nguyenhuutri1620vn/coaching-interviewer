"""Test GeminiLLM bằng cách mock SDK: không gọi API thật."""

from types import SimpleNamespace
from typing import Any

import pytest
from google.genai import types

from app.llm.base import LLMError
from app.llm.gemini_client import GeminiLLM
from app.schemas.llm import GradeResult

GRADE = GradeResult(score=4, strengths=["a"], missing_points=["b"], model_answer="c")


def make_llm(
    monkeypatch: pytest.MonkeyPatch,
    *,
    finish_reason: types.FinishReason,
    text: str,
    block_reason: str | None = None,
) -> GeminiLLM:
    llm = GeminiLLM(model="gemini-2.5-flash", api_key="test-key")
    response = SimpleNamespace(
        text=text,
        candidates=[SimpleNamespace(finish_reason=finish_reason)],
        prompt_feedback=SimpleNamespace(block_reason=block_reason) if block_reason else None,
        usage_metadata=SimpleNamespace(
            prompt_token_count=10, candidates_token_count=20, thoughts_token_count=0
        ),
    )

    async def fake_generate(**kwargs: Any) -> SimpleNamespace:
        config = kwargs["config"]
        assert config.response_mime_type == "application/json"
        assert config.response_json_schema == GradeResult.model_json_schema()
        return response

    monkeypatch.setattr(llm._client.aio.models, "generate_content", fake_generate)
    return llm


async def test_returns_parsed_output(monkeypatch: pytest.MonkeyPatch) -> None:
    llm = make_llm(monkeypatch, finish_reason=types.FinishReason.STOP, text=GRADE.model_dump_json())
    assert await llm.generate_structured(system="s", user="u", schema=GradeResult) == GRADE


@pytest.mark.parametrize(
    ("finish_reason", "text", "block_reason"),
    [
        (types.FinishReason.SAFETY, "", None),
        (types.FinishReason.MAX_TOKENS, '{"score": 4', None),
        (types.FinishReason.STOP, '{"score": 9}', None),
        (types.FinishReason.STOP, "", "SAFETY"),
    ],
)
async def test_raises_on_bad_output(
    monkeypatch: pytest.MonkeyPatch,
    finish_reason: types.FinishReason,
    text: str,
    block_reason: str | None,
) -> None:
    llm = make_llm(monkeypatch, finish_reason=finish_reason, text=text, block_reason=block_reason)
    with pytest.raises(LLMError):
        await llm.generate_structured(system="s", user="u", schema=GradeResult)
