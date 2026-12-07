from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import User, Interview, Resume

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

@router.get("")
def dashboard(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    interviews = db.query(Interview).filter(Interview.user_id == user.id).order_by(Interview.created_at.desc()).all()
    completed = [i for i in interviews if i.status == "completed"]
    scores = [i.overall_score for i in completed if i.overall_score is not None]
    return {"total_interviews": len(interviews), "completed_interviews": len(completed), "average_score": round(sum(scores)/len(scores), 1) if scores else 0, "best_score": max(scores) if scores else 0, "resume_count": db.query(Resume).filter(Resume.user_id == user.id).count(), "recent_interviews": [{"id": i.id, "role": i.role, "type": i.interview_type, "status": i.status, "score": i.overall_score, "date": i.created_at.isoformat()} for i in interviews[:5]], "score_history": [{"date": i.completed_at.isoformat() if i.completed_at else i.created_at.isoformat(), "score": i.overall_score, "role": i.role} for i in completed[-10:]]}
