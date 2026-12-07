#!/bin/bash
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"
open -a Terminal "$ROOT/backend" 2>/dev/null || true
printf "InterviewAI project folder: %s\n\n" "$ROOT"
printf "Backend terminal commands:\n  cd '%s/backend'\n  source .venv/bin/activate\n  uvicorn app.main:app --reload --port 8000\n\n" "$ROOT"
printf "Frontend terminal commands (new terminal):\n  cd '%s/frontend'\n  npm install\n  npm run dev\n\n" "$ROOT"
