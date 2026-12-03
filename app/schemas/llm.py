"""Schema cho OUTPUT của LLM. LLM bắt buộc trả JSON đúng các schema này (structured output).

Mẹo: `description` của mỗi Field được gửi kèm cho LLM như một phần của JSON schema,
nên viết description rõ ràng chính là một phần của prompt.
"""

from pydantic import BaseModel, Field


class GeneratedQuestion(BaseModel):
    text: str = Field(description="Nội dung câu hỏi phỏng vấn, rõ ràng, một ý chính.")
    topic: str = Field(description="Chủ đề, phải là một trong các chủ đề được yêu cầu.")
    difficulty: int = Field(ge=1, le=5, description="Độ khó từ 1 (dễ) đến 5 (rất khó).")


class QuestionSet(BaseModel):
    questions: list[GeneratedQuestion]


class GradeResult(BaseModel):
    score: int = Field(ge=1, le=5, description="Điểm theo rubric, 1 đến 5.")
    strengths: list[str] = Field(description="Những điểm ứng viên trả lời tốt.")
    missing_points: list[str] = Field(description="Những ý quan trọng còn thiếu hoặc sai.")
    model_answer: str = Field(description="Câu trả lời mẫu ngắn gọn, đủ ý.")
    follow_up_topic: str | None = Field(default=None, description="Chủ đề nên ôn tiếp, nếu có.")
