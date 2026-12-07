from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import User, Interview, InterviewAnswer, Resume
from app.schemas.interview import InterviewCreate, AnswerCreate
from app.services.ai_service import ai_service, AIServiceError

router = APIRouter(prefix="/api/interviews", tags=["Interviews"])

@router.post("")
def create_interview(payload: InterviewCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if payload.interview_type not in {"technical", "hr", "behavioral", "coding", "mixed"}: raise HTTPException(400, "Unsupported interview type")
    if payload.difficulty not in {"beginner", "intermediate", "advanced"}: raise HTTPException(400, "Unsupported difficulty")
    resume_text = ""
    if payload.resume_id:
        resume = db.query(Resume).filter(Resume.id == payload.resume_id, Resume.user_id == user.id).first()
        if not resume: raise HTTPException(404, "Resume not found")
        resume_text = resume.extracted_text
    try: questions = ai_service.generate_questions(payload.role, payload.interview_type, payload.difficulty, payload.question_count, resume_text)
    except AIServiceError as exc: raise HTTPException(503, detail=str(exc))
    interview = Interview(user_id=user.id, role=payload.role, interview_type=payload.interview_type, difficulty=payload.difficulty, questions=questions)
    db.add(interview); db.commit(); db.refresh(interview)
    return serialize(interview)

def serialize(i):
    return {"id": i.id, "role": i.role, "interview_type": i.interview_type, "difficulty": i.difficulty, "status": i.status, "questions": i.questions, "overall_score": i.overall_score, "summary": i.summary, "created_at": i.created_at.isoformat(), "completed_at": i.completed_at.isoformat() if i.completed_at else None}

@router.get("")
def list_interviews(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(Interview).filter(Interview.user_id == user.id).order_by(Interview.created_at.desc()).all()
    return [serialize(i) for i in rows]

@router.get("/{interview_id}")
def get_interview(interview_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.query(Interview).filter(Interview.id == interview_id, Interview.user_id == user.id).first()
    if not item: raise HTTPException(404, "Interview not found")
    result = serialize(item)
    result["answers"] = [{"question_index": a.question_index, "question": a.question, "answer": a.answer, "score": a.score, "feedback": a.feedback} for a in item.answers]
    return result

@router.post("/{interview_id}/answer")
def submit_answer(interview_id: int, payload: AnswerCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    interview = db.query(Interview).filter(Interview.id == interview_id, Interview.user_id == user.id).first()
    if not interview: raise HTTPException(404, "Interview not found")
    if interview.status == "completed": raise HTTPException(409, "Interview is already completed")
    if payload.question_index >= len(interview.questions): raise HTTPException(400, "Invalid question index")
    existing = db.query(InterviewAnswer).filter(InterviewAnswer.interview_id == interview.id, InterviewAnswer.question_index == payload.question_index).first()
    if existing: raise HTTPException(409, "This question has already been answered")
    q = interview.questions[payload.question_index]
    try: feedback = ai_service.evaluate_answer(interview.role, q["question"], payload.answer, q.get("expected_points", []))
    except AIServiceError as exc: raise HTTPException(503, detail=str(exc))
    answer = InterviewAnswer(interview_id=interview.id, question_index=payload.question_index, question=q["question"], answer=payload.answer, score=feedback["score"], feedback=feedback)
    db.add(answer); db.commit(); db.refresh(answer)
    return {"id": answer.id, "score": answer.score, "feedback": answer.feedback}

@router.post("/{interview_id}/complete")
def complete_interview(interview_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    interview = db.query(Interview).filter(Interview.id == interview_id, Interview.user_id == user.id).first()
    if not interview: raise HTTPException(404, "Interview not found")
    answers = db.query(InterviewAnswer).filter(InterviewAnswer.interview_id == interview.id).all()
    if not answers: raise HTTPException(400, "Answer at least one question before completing")
    interview.overall_score = round(sum(a.score for a in answers) / len(answers), 1)
    interview.summary = f"You answered {len(answers)} of {len(interview.questions)} questions. Average score: {interview.overall_score}/100. Review the individual feedback to identify improvement areas."
    interview.status = "completed"; interview.completed_at = datetime.now(timezone.utc)
    db.commit(); db.refresh(interview)
    return serialize(interview)
