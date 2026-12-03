"""Logic nghiệp vụ của buổi phỏng vấn. Đây là phần CỐT LÕI bạn sẽ tự code.

Quy tắc: service không biết gì về HTTP (không import FastAPI), chỉ nhận dữ liệu
và LLMClient, trả về dữ liệu. Nhờ vậy test service rất dễ.
"""

from app.db.models import InterviewSession
from app.llm.base import LLMClient
from app.schemas.interview import SessionCreate, SessionReport
from app.schemas.llm import GeneratedQuestion, GradeResult


async def generate_questions(llm: LLMClient, config: SessionCreate) -> list[GeneratedQuestion]:
    """Sinh danh sách câu hỏi cho buổi phỏng vấn.

    TODO(Bước 3):
    1. Tạo prompt bằng `prompts.build_question_prompt(...)`.
    2. Gọi `await llm.generate_structured(system=INTERVIEWER_SYSTEM, user=..., schema=QuestionSet)`.
    3. Kiểm tra kết quả: đủ `config.num_questions` câu? topic nằm trong `config.topics`?
       Nếu thiếu thì cắt/bỏ câu lỗi, hoặc raise LLMError.
    4. Trả về list câu hỏi.

    Nâng cao (sau MVP): sinh từng topic song song bằng asyncio.gather + Semaphore.
    """
    raise NotImplementedError("Bước 3: sinh câu hỏi")


async def grade_answer(llm: LLMClient, *, question: str, answer: str, level: str) -> GradeResult:
    """Chấm một câu trả lời theo rubric.

    TODO(Bước 4):
    1. Tạo prompt bằng `prompts.build_grading_prompt(...)`.
    2. Gọi LLM với `schema=GradeResult` và `system=GRADER_SYSTEM`.
    3. Trả về GradeResult.
    """
    raise NotImplementedError("Bước 4: chấm điểm")


def build_report(session: InterviewSession) -> SessionReport:
    """Tổng hợp báo cáo cuối buổi. Hàm thuần Python, không cần LLM.

    TODO(Bước 5):
    - overall_score: trung bình `answer.score` của các câu đã trả lời (0.0 nếu chưa có câu nào).
    - by_topic: nhóm theo `question.topic`, tính điểm trung bình mỗi topic.
    - weakest_points: 3 `missing_points` xuất hiện nhiều nhất (gợi ý: collections.Counter).
      `answer.feedback` chính là GradeResult dạng dict.
    - suggestions: gợi ý ôn tập, ví dụ "Ôn lại sql (điểm TB 2.0)" cho topic điểm thấp nhất.
    """
    raise NotImplementedError("Bước 5: báo cáo")
