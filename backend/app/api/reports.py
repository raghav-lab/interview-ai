from io import BytesIO
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from xml.sax.saxutils import escape
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import User, Interview, InterviewAnswer

router = APIRouter(prefix="/api/reports", tags=["Reports"])

@router.get("/{interview_id}/pdf")
def download_report(interview_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    interview = db.query(Interview).filter(Interview.id == interview_id, Interview.user_id == user.id).first()
    if not interview: raise HTTPException(404, "Interview not found")
    answers = db.query(InterviewAnswer).filter(InterviewAnswer.interview_id == interview.id).order_by(InterviewAnswer.question_index).all()
    buffer = BytesIO(); doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=42, leftMargin=42, topMargin=42, bottomMargin=42)
    styles = getSampleStyleSheet(); story = [Paragraph("InterviewAI — Interview Report", styles["Title"]), Spacer(1, 12), Paragraph(f"Candidate: {escape(user.name)}", styles["Normal"]), Paragraph(f"Role: {escape(interview.role)} | Type: {escape(interview.interview_type)} | Difficulty: {escape(interview.difficulty)}", styles["Normal"]), Paragraph(f"Overall score: {interview.overall_score if interview.overall_score is not None else 'Not completed'}/100", styles["Heading2"]), Spacer(1, 12)]
    for idx, a in enumerate(answers, 1):
        story += [Paragraph(f"{idx}. {escape(a.question)}", styles["Heading3"]), Paragraph(f"Your answer: {escape(a.answer[:2500])}", styles["BodyText"]), Paragraph(f"Score: {a.score}/100", styles["Normal"]), Paragraph(f"Feedback: {escape(str(a.feedback.get('feedback', '')))}", styles["BodyText"]), Spacer(1, 10)]
    doc.build(story); buffer.seek(0)
    return StreamingResponse(buffer, media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=interviewai-report-{interview.id}.pdf"})
