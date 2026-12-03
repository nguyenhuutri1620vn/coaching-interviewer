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
                        text="Sự khác nhau giữa list và tuple trong Python là gì?",
                        topic="python",
                        difficulty=1,
                    ),
                    GeneratedQuestion(
                        text="Khi nào nên đánh index cho một cột trong PostgreSQL?",
                        topic="sql",
                        difficulty=2,
                    ),
                ]
            ),
            GradeResult: GradeResult(
                score=3,
                strengths=["Nêu đúng ý chính"],
                missing_points=["Chưa nói về tính bất biến (immutability)"],
                model_answer="list thay đổi được, tuple thì bất biến và hash được...",
                follow_up_topic="python",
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
