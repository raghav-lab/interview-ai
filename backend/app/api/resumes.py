import os
from pathlib import Path
import fitz
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.core.config import settings
from app.core.database import get_db
from app.models import User, Resume
from app.services.ai_service import ai_service, AIServiceError

router = APIRouter(prefix="/api/resumes", tags=["Resumes"])

@router.post("")
async def upload_resume(file: UploadFile = File(...), user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if file.content_type != "application/pdf" or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Upload a PDF resume")
    content = await file.read()
    if len(content) > 5 * 1024 * 1024: raise HTTPException(status_code=413, detail="Maximum resume size is 5 MB")
    try:
        doc = fitz.open(stream=content, filetype="pdf")
        extracted = "\n".join(page.get_text() for page in doc).strip()
        doc.close()
    except Exception:
        raise HTTPException(status_code=400, detail="Could not read this PDF")
    if len(extracted) < 80: raise HTTPException(status_code=400, detail="No readable text found. Please upload a text-based PDF.")
    try: analysis = ai_service.analyze_resume(extracted)
    except AIServiceError as exc: raise HTTPException(status_code=503, detail=str(exc))
    resume = Resume(user_id=user.id, filename=Path(file.filename).name, extracted_text=extracted, analysis=analysis)
    db.add(resume); db.commit(); db.refresh(resume)
    return {"id": resume.id, "filename": resume.filename, "analysis": resume.analysis, "created_at": resume.created_at.isoformat()}

@router.get("")
def list_resumes(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(Resume).filter(Resume.user_id == user.id).order_by(Resume.created_at.desc()).all()
    return [{"id": r.id, "filename": r.filename, "analysis": r.analysis, "created_at": r.created_at.isoformat()} for r in rows]
