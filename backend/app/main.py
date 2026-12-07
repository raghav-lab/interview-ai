from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import Base, engine
from app import models  # noqa
from app.api import auth, resumes, interviews, dashboard, reports

Base.metadata.create_all(bind=engine)
Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
app = FastAPI(title=settings.app_name, version="1.0.0", description="AI-powered interview preparation platform")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(auth.router); app.include_router(resumes.router); app.include_router(interviews.router); app.include_router(dashboard.router); app.include_router(reports.router)

@app.get("/")
def root(): return {"status": "ok", "service": "InterviewAI API", "docs": "/docs"}

@app.get("/health")
def health(): return {"status": "healthy", "ai_configured": bool(settings.groq_api_key), "database": "connected"}
