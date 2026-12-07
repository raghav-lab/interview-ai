# Security and production checklist

- [ ] Replace `SECRET_KEY` with a cryptographically random secret (32+ random bytes).
- [ ] Store `GROQ_API_KEY` and database credentials only in the backend hosting provider's secret store.
- [ ] Use managed PostgreSQL with TLS, backups, restricted credentials, and least-privilege access.
- [ ] Set `FRONTEND_ORIGINS` to the exact deployed frontend origin(s), not `*`.
- [ ] Add rate limiting to authentication, resume upload, interview generation, and answer evaluation endpoints.
- [ ] Add email verification, password reset, account deletion, and refresh-token/session revocation before a public launch.
- [ ] Add Alembic migrations; do not rely on `create_all` for schema evolution.
- [ ] Add request-size limits at the reverse proxy and malware scanning for uploads if accepting public uploads.
- [ ] Define retention and deletion policies for resume text and interview answers; disclose Groq processing in the privacy notice.
- [ ] Add structured logs and error monitoring without logging passwords, tokens, API keys, or full resume/answer contents.
- [ ] Consider Redis-backed job processing for long AI operations and rate-limit Groq usage per account.
- [ ] Add automated backend and frontend tests, dependency scanning, and CI before production.

The current app checks PDF MIME/extension and a 5 MB upload limit, uses per-user ownership checks, hashes passwords, and keeps the AI key server-side. These are useful baseline controls, not a substitute for the checklist above.
