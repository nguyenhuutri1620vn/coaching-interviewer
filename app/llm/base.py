"""Interface chung cho mọi LLM client.

Code nghiệp vụ (services/) chỉ phụ thuộc vào `LLMClient` này, không import thẳng SDK.
Nhờ vậy test chạy được với `FakeLLM` và sau này đổi nhà cung cấp chỉ cần thêm một class.
"""

from typing import Protocol, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


class LLMError(Exception):
    """LLM trả về kết quả không dùng được (từ chối, bị cắt, sai schema...)."""


class LLMClient(Protocol):
    async def generate_structured(self, *, system: str, user: str, schema: type[T]) -> T:
        """Gọi LLM và trả về object đã validate theo `schema`. Lỗi thì raise LLMError."""
        ...
