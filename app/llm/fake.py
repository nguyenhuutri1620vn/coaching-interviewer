"""LLM giả: trả về dữ liệu cố định, không gọi mạng, không tốn tiền.

Dùng cho test và khi dev offline (LLM_PROVIDER=fake).
"""

from pydantic import BaseModel

from app.llm.base import LLMError, T
from app.schemas.llm import GeneratedQuestion, GradeResult, QuestionSet


class FakeLLM:
    def __init__(self, responses: dict[type[BaseModel], BaseModel] | None = None) -> None:
        self.responses: dict[type[BaseModel], BaseModel] = responses or {
            QuestionSet: QuestionSet(
                questions=[
                    GeneratedQuestion(
                        text="Sự khác nhau giữa slice và array trong Go là gì?",
                        topic="golang",
                        difficulty=1,
                    ),
                    GeneratedQuestion(
                        text="Khi nào nên đánh index cho một cột trong PostgreSQL?",
                        topic="database",
                        difficulty=2,
                    ),
                ]
            ),
            GradeResult: GradeResult(
                score=3,
                strengths=["Nêu đúng ý chính"],
                missing_points=["Chưa nói slice trỏ tới underlying array"],
                model_answer="array có độ dài cố định; slice là view (ptr, len, cap) lên array...",
                follow_up_topic="golang",
            ),
        }
        # Lưu lại các lần gọi để test kiểm tra prompt đã gửi đi.
        self.calls: list[dict[str, str]] = []

    async def generate_structured(self, *, system: str, user: str, schema: type[T]) -> T:
        self.calls.append({"system": system, "user": user, "schema": schema.__name__})
        result = self.responses.get(schema)
        if result is None:
            raise LLMError(f"FakeLLM chưa có response cho {schema.__name__}")
        assert isinstance(result, schema)
        return result
