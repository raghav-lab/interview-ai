from pydantic import BaseModel, Field

class InterviewCreate(BaseModel):
    role: str = Field(min_length=2, max_length=160)
    interview_type: str = "technical"
    difficulty: str = "intermediate"
    question_count: int = Field(default=8, ge=3, le=15)
    resume_id: int | None = None

class AnswerCreate(BaseModel):
    question_index: int = Field(ge=0)
    answer: str = Field(min_length=2, max_length=12000)

class InterviewOut(BaseModel):
    id: int
    role: str
    interview_type: str
    difficulty: str
    status: str
    questions: list
    overall_score: float | None
    summary: str | None
    created_at: str
