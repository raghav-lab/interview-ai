# InterviewAI — AI Interview Preparation Platform

A full-stack interview preparation application built with React + TypeScript, FastAPI, SQLAlchemy, PostgreSQL/SQLite, and Groq.

## Features

- Email/password registration and login with bcrypt password hashing and JWT authentication.
- Private per-user interview and resume records.
- AI-generated technical, HR, behavioral, and coding interview questions.
- One-question-at-a-time interview flow with saved answers.
- Groq-powered answer evaluation: score, correctness, relevance, communication, strengths, improvements, and ideal answer direction.
- PDF resume text extraction and AI resume analysis.
- Dashboard metrics, score history, recent sessions, interview history, and downloadable PDF reports.
- OpenAPI documentation at `/docs`.

## Requirements

- Python 3.11+ (3.12 recommended)
- Node.js 20+
- A Groq API key
- PostgreSQL 14+ for production. SQLite is configured by default for local development.

## 1. Configure the backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Open `backend/.env` and set:

```env
SECRET_KEY=replace-with-a-long-random-secret
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile
DATABASE_URL=sqlite:///./interviewai.db
FRONTEND_ORIGINS=http://localhost:5173
```

Keep the Groq key only in the backend `.env`. Never put it in a `VITE_` variable or commit `.env` to Git.

Start the API:

```bash
uvicorn app.main:app --reload --port 8000
```

Check `http://localhost:8000/health` and open `http://localhost:8000/docs`.

## 2. Configure the frontend

In a second terminal:

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Open `http://localhost:5173`.

## 3. First run

1. Register an account.
2. Open Resume Lab and upload a text-based PDF resume (up to 5 MB).
3. Choose New Interview, enter a role, type, difficulty, and question count.
4. Optionally select the analyzed resume to personalize question generation.
5. Answer each question and submit it for AI feedback.
6. Complete the interview to calculate the session score.
7. View the report and download the PDF.

## PostgreSQL configuration

Create a database named `interviewai`, then update the backend environment variable:

```env
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/interviewai
```

Restart the API. Tables are created automatically for this starter release. For a production deployment, add Alembic migrations before evolving the schema.

## Deployment notes

### Backend (Render or another Python host)
- Root directory: `backend`
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Set `DATABASE_URL`, `SECRET_KEY`, `GROQ_API_KEY`, `GROQ_MODEL`, `FRONTEND_ORIGINS`, and `ENVIRONMENT` in the host's secret environment settings.
- Use a managed PostgreSQL database. Do not rely on an ephemeral local SQLite disk for production.

### Frontend (Vercel or another static host)
- Root directory: `frontend`
- Build command: `npm run build`
- Output directory: `dist`
- Set `VITE_API_URL` to the deployed backend URL (no trailing slash).
- Add the deployed frontend origin to backend `FRONTEND_ORIGINS`.

## Important implementation notes

- This is a complete runnable portfolio MVP, not a claim of enterprise certification. Review the security checklist in `docs/SECURITY.md` before public deployment.
- The app uses Groq for generation/evaluation; a valid API key and an available model are required for AI features.
- Resume analysis currently supports text-based PDFs. Scanned image-only PDFs require OCR, which is not included.
- The coding interview category currently generates coding questions and evaluates written explanations/answers. It does not execute arbitrary submitted code. A secure sandboxed code runner is a separate feature and must not be implemented by running user code directly on the API server.
- The evaluation score is AI-generated coaching feedback, not an objective hiring decision.

### Optional: run PostgreSQL with Docker

From the project root:

```bash
docker compose up -d postgres
```

Then set this in `backend/.env`:

```env
DATABASE_URL=postgresql+psycopg://interviewai:interviewai_local_password@localhost:5432/interviewai
```

The credentials in this compose file are for local development only. Change them before using any shared or hosted environment.
