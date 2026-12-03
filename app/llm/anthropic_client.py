"""LLM client dùng Claude qua Anthropic SDK (async).

Đã làm sẵn phần gọi API cơ bản. Đọc kỹ để hiểu structured output:
`messages.parse(output_format=PydanticModel)` gửi JSON schema của model lên API,
API buộc Claude trả đúng schema, SDK validate lại và trả về `parsed_output`.
"""

import logging

from anthropic import AsyncAnthropic

from app.llm.base import LLMError, T

logger = logging.getLogger(__name__)


class AnthropicLLM:
    def __init__(self, *, model: str, api_key: str | None = None) -> None:
        # api_key=None thì SDK tự đọc ANTHROPIC_API_KEY (hoặc profile của `ant auth login`).
        self._client = AsyncAnthropic(api_key=api_key)
        self._model = model

    async def generate_structured(self, *, system: str, user: str, schema: type[T]) -> T:
        response = await self._client.beta.messages.parse(
            model=self._model,
            max_tokens=16000,
            system=system,
            messages=[{"role": "user", "content": user}],
            output_format=schema,
            # Effort "low" đủ cho sinh câu hỏi/chấm điểm và rẻ hơn. Thử "medium" khi làm eval.
            output_config={"effort": "low"},
            # Nếu bộ lọc an toàn từ chối nhầm, API tự chạy lại trên model dự phòng.
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )

        # Theo dõi chi phí token: mỗi lần gọi đều log usage.
        # TODO(Bước 7): lưu usage vào DB (bảng llm_calls) để biết mỗi buổi tốn bao nhiêu.
        logger.info(
            "llm_call model=%s input_tokens=%s output_tokens=%s",
            response.model,
            response.usage.input_tokens,
            response.usage.output_tokens,
        )

        if response.stop_reason == "refusal":
            raise LLMError("LLM từ chối trả lời yêu cầu này")
        if response.stop_reason == "max_tokens":
            raise LLMError("Output bị cắt vì chạm max_tokens")
        if response.parsed_output is None:
            # TODO(Bước 4): thử lại tối đa 2 lần, kèm thông báo lỗi validate trong prompt.
            raise LLMError("Không parse được output theo schema")
        return response.parsed_output
