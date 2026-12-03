"""Schema cho request/response của API phỏng vấn."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.llm import GradeResult

Role = Literal["backend", "ai_engineer", "data_engineer", "frontend"]
Level = Literal["intern", "junior", "mid", "senior"]
Topic = Literal[
    "golang", "microservices", "docker", "aws", "database", "system_design", "behavioral"
]


class SessionCreate(BaseModel):
    role: Role
    level: Level
    topics: list[Topic] = Field(min_length=1)
    num_questions: int = Field(default=5, ge=1, le=15)


class QuestionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    position: int
    text: str
    topic: str
    difficulty: int


class SessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: str
    level: str
    topics: list[str]
    status: str
    questions: list[QuestionOut]


class AnswerCreate(BaseModel):
    question_id: int
    content: str = Field(min_length=1, max_length=5000)


class AnswerOut(BaseModel):
    question_id: int
    grade: GradeResult


class TopicScore(BaseModel):
    topic: str
    average_score: float
    num_answered: int


class SessionReport(BaseModel):
    session_id: int
    overall_score: float = Field(description="Điểm trung bình các câu đã trả lời, thang 1-5.")
    num_answered: int
    num_questions: int
    by_topic: list[TopicScore]
    weakest_points: list[str] = Field(description="Top 3 điểm yếu (missing_points hay gặp).")
    suggestions: list[str]
