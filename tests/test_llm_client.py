"""Test AnthropicLLM bằng cách mock SDK: không gọi API thật."""

from types import SimpleNamespace
from typing import Any

import pytest

from app.llm.anthropic_client import AnthropicLLM
from app.llm.base import LLMError
from app.schemas.llm import GradeResult

GRADE = GradeResult(score=4, strengths=["a"], missing_points=["b"], model_answer="c")


def make_llm(monkeypatch: pytest.MonkeyPatch, *, stop_reason: str, parsed: Any) -> AnthropicLLM:
    llm = AnthropicLLM(model="claude-opus-5-5", api_key="test-key")
    response = SimpleNamespace(
        model="claude-opus-5-5",
        stop_reason=stop_reason,
        parsed_output=parsed,
        usage=SimpleNamespace(input_tokens=10, output_tokens=20),
    )

    async def fake_parse(**kwargs: Any) -> SimpleNamespace:
        assert kwargs["output_format"] is GradeResult
        return response

    monkeypatch.setattr(llm._client.beta.messages, "parse", fake_parse)
    return llm


async def test_returns_parsed_output(monkeypatch: pytest.MonkeyPatch) -> None:
    llm = make_llm(monkeypatch, stop_reason="end_turn", parsed=GRADE)
    assert await llm.generate_structured(system="s", user="u", schema=GradeResult) == GRADE


@pytest.mark.parametrize(
    ("stop_reason", "parsed"), [("refusal", None), ("max_tokens", None), ("end_turn", None)]
)
async def test_raises_on_bad_output(
    monkeypatch: pytest.MonkeyPatch, stop_reason: str, parsed: Any
) -> None:
    llm = make_llm(monkeypatch, stop_reason=stop_reason, parsed=parsed)
    with pytest.raises(LLMError):
        await llm.generate_structured(system="s", user="u", schema=GradeResult)
