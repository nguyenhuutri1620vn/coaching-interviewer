"""Logic nghiệp vụ của buổi phỏng vấn. Đây là phần CỐT LÕI bạn sẽ tự code.

Quy tắc: service không biết gì về HTTP (không import FastAPI), chỉ nhận dữ liệu
và LLMClient, trả về dữ liệu. Nhờ vậy test service rất dễ.
"""

import logging

from app.db.models import InterviewSession
from app.llm import prompts
from app.llm.base import LLMClient, LLMError
from app.schemas.interview import SessionCreate, SessionReport
from app.schemas.llm import GeneratedQuestion, GradeResult, QuestionSet

logger = logging.getLogger(__name__)


async def generate_questions(llm: LLMClient, config: SessionCreate) -> list[GeneratedQuestion]:
    """Sinh danh sách câu hỏi cho buổi phỏng vấn.

    Nâng cao (sau MVP): sinh từng topic song song bằng asyncio.gather + Semaphore.
    """
    # Bỏ topic trùng nhưng giữ thứ tự (dict giữ thứ tự chèn).
    topics: list[str] = list(dict.fromkeys(config.topics))
    user_prompt = prompts.build_question_prompt(
        role=config.role, level=config.level, topics=topics, num_questions=config.num_questions
    )
    result = await llm.generate_structured(
        system=prompts.INTERVIEWER_SYSTEM, user=user_prompt, schema=QuestionSet
    )

    # Không tin output LLM 100%: structured output đảm bảo ĐÚNG KIỂU,
    # nhưng không đảm bảo ĐÚNG NGHĨA (topic lạ, câu trùng, thừa câu...).
    seen: set[str] = set()
    questions: list[GeneratedQuestion] = []
    for q in result.questions:
        key = q.text.strip().lower()
        if q.topic not in topics or not key or key in seen:
            logger.warning("bỏ câu hỏi không hợp lệ: topic=%s text=%r", q.topic, q.text)
            continue
        seen.add(key)
        questions.append(q)

    if not questions:
        raise LLMError("LLM không sinh được câu hỏi hợp lệ nào")
    if len(questions) < config.num_questions:
        # Thiếu vài câu vẫn cho làm bài, chỉ ghi log để theo dõi chất lượng prompt.
        logger.warning("chỉ có %d/%d câu hợp lệ", len(questions), config.num_questions)
    return questions[: config.num_questions]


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
