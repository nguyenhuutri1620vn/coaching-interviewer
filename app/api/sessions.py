"""Router buổi phỏng vấn. Phần HTTP + DB đã nối sẵn; logic nằm ở services/interview.py."""

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import LLM, CurrentUser, DbSession
from app.db.models import Answer, InterviewSession, Question, SessionStatus
from app.llm.base import LLMError
from app.schemas.interview import AnswerCreate, AnswerOut, SessionCreate, SessionOut, SessionReport
from app.services import interview

router = APIRouter(prefix="/sessions", tags=["sessions"])


async def _load_session(db: DbSession, session_id: int, user_id: int) -> InterviewSession:
    session = await db.scalar(
        select(InterviewSession)
        .where(InterviewSession.id == session_id, InterviewSession.user_id == user_id)
        .options(selectinload(InterviewSession.questions).selectinload(Question.answer))
    )
    if session is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Không tìm thấy buổi phỏng vấn")
    return session


@router.post("", response_model=SessionOut, status_code=status.HTTP_201_CREATED)
async def create_session(
    body: SessionCreate, db: DbSession, user: CurrentUser, llm: LLM
) -> InterviewSession:
    # TODO(Bước 6): giới hạn MAX_SESSIONS_PER_DAY buổi mỗi ngày cho mỗi user (trả 429).
    try:
        generated = await interview.generate_questions(llm, body)
    except LLMError as exc:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, f"LLM lỗi: {exc}") from exc

    session = InterviewSession(
        user_id=user.id, role=body.role, level=body.level, topics=list(body.topics)
    )
    session.questions = [
        Question(position=i, text=q.text, topic=q.topic, difficulty=q.difficulty)
        for i, q in enumerate(generated, start=1)
    ]
    db.add(session)
    await db.commit()
    return await _load_session(db, session.id, user.id)


@router.get("/{session_id}", response_model=SessionOut)
async def get_session(session_id: int, db: DbSession, user: CurrentUser) -> InterviewSession:
    return await _load_session(db, session_id, user.id)


@router.post("/{session_id}/answers", response_model=AnswerOut)
async def submit_answer(
    session_id: int, body: AnswerCreate, db: DbSession, user: CurrentUser, llm: LLM
) -> AnswerOut:
    session = await _load_session(db, session_id, user.id)
    question = next((q for q in session.questions if q.id == body.question_id), None)
    if question is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Câu hỏi không thuộc buổi này")
    if question.answer is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "Câu này đã được trả lời")

    try:
        grade = await interview.grade_answer(
            llm, question=question.text, answer=body.content, level=session.level
        )
    except LLMError as exc:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, f"LLM lỗi: {exc}") from exc

    question.answer = Answer(content=body.content, score=grade.score, feedback=grade.model_dump())
    if all(q.answer is not None for q in session.questions):
        session.status = SessionStatus.COMPLETED
    await db.commit()
    return AnswerOut(question_id=question.id, grade=grade)


@router.get("/{session_id}/report", response_model=SessionReport)
async def get_report(session_id: int, db: DbSession, user: CurrentUser) -> SessionReport:
    session = await _load_session(db, session_id, user.id)
    return interview.build_report(session)
