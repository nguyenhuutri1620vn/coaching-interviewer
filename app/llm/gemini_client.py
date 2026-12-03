"""LLM client dùng Gemini qua Google Gen AI SDK (async).

Cùng interface với AnthropicLLM: gửi JSON schema của Pydantic model lên API
(`response_json_schema`), API buộc Gemini trả JSON đúng schema, rồi ta validate lại
bằng Pydantic trước khi trả về.
"""

import logging

from google import genai
from google.genai import errors, types
from pydantic import ValidationError

from app.llm.base import LLMError, T

logger = logging.getLogger(__name__)

# Các lý do dừng nghĩa là Gemini chặn/từ chối nội dung.
_BLOCKED = {
    types.FinishReason.SAFETY,
    types.FinishReason.RECITATION,
    types.FinishReason.BLOCKLIST,
    types.FinishReason.PROHIBITED_CONTENT,
    types.FinishReason.SPII,
}


class GeminiLLM:
    def __init__(self, *, model: str, api_key: str | None = None) -> None:
        # api_key=None thì SDK tự đọc GEMINI_API_KEY (hoặc GOOGLE_API_KEY).
        self._client = genai.Client(api_key=api_key)
        self._model = model

    async def generate_structured(self, *, system: str, user: str, schema: type[T]) -> T:
        try:
            response = await self._client.aio.models.generate_content(
                model=self._model,
                contents=user,
                config=types.GenerateContentConfig(
                    system_instruction=system,
                    max_output_tokens=16000,
                    response_mime_type="application/json",
                    response_json_schema=schema.model_json_schema(),
                ),
            )
        except errors.APIError as e:
            raise LLMError(f"Gọi Gemini thất bại: {e}") from e

        # Theo dõi chi phí token: mỗi lần gọi đều log usage.
        usage = response.usage_metadata
        logger.info(
            "llm_call model=%s input_tokens=%s output_tokens=%s thinking_tokens=%s",
            self._model,
            usage.prompt_token_count if usage else None,
            usage.candidates_token_count if usage else None,
            usage.thoughts_token_count if usage else None,
        )

        if response.prompt_feedback and response.prompt_feedback.block_reason:
            raise LLMError("LLM từ chối trả lời yêu cầu này")
        finish = response.candidates[0].finish_reason if response.candidates else None
        if finish in _BLOCKED:
            raise LLMError("LLM từ chối trả lời yêu cầu này")
        if finish == types.FinishReason.MAX_TOKENS:
            raise LLMError("Output bị cắt vì chạm max_tokens")

        try:
            return schema.model_validate_json(response.text or "")
        except ValidationError as e:
            # TODO(Bước 4): thử lại tối đa 2 lần, kèm thông báo lỗi validate trong prompt.
            raise LLMError("Không parse được output theo schema") from e
