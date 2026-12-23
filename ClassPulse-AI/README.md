# ClassPulse AI — Phase 1

A privacy-conscious classroom workspace with React/TypeScript/Vite, FastAPI, SQLAlchemy and PostgreSQL. The supplied Drive folder had 24 source files, including the original README, app router, stylesheet, migration configuration and dependency manifests. The referenced page/auth/component and backend source directories were empty; those components were reconstructed using the documented architecture. The Drive originals were not modified.

## Features
- Student/teacher signup, email OTP confirmation and password + OTP sign-in
- Passwordless email OTP for the single explicitly configured administrator; admins cannot self-register
- Password reset with OTP; secure HTTP-only signed sessions, role authorization and server-side session revocation
- Role-specific dashboards, verified account counts, profile, department creation, admin user activation/deactivation
- PostgreSQL persistence; local SQLite for isolated testing
- Phase 1 only: no attendance, emotion inference, live monitoring or fabricated classroom statistics. Use fictional demonstration data. Real student deployments require institution authorization, consent and security assessment.

## Local run
Create a Python 3.12 virtual environment, install backend/requirements-dev.txt and configure environment values from backend/.env.example in your shell (do not commit real values). With PostgreSQL, point DATABASE_URL to a dedicated database/schema. Set a random JWT_SECRET_KEY of 32+ characters, CLASS_PULSE_ADMIN_EMAIL, SMTP_USER, SMTP_APP_PASSWORD and FRONTEND_ORIGINS. From backend run `alembic upgrade head` and `uvicorn app.main:app --reload`. From frontend run `npm ci` and `npm run dev`. Vite proxies /api to localhost:8000.
For test-only use DEMO_MODE=true and SQLite; the test harness captures generated codes privately rather than sending mail. Do not use demonstration mode in production.

## Deployment
Vercel FastAPI entrypoint main.py serves the built React app and /api. Build frontend with `npm ci && npm run build` in frontend/. The root requirements.txt declares backend dependencies. Set all secrets through the host's protected environment, never in the repository. A real PostgreSQL connection is required on Vercel. The supplied host must support the database network and SMTP. Configure a database-specific role and schema; don't reuse another application's admin/service credential.

## Tests
From backend: `DEMO_MODE=true CLASS_PULSE_ADMIN_EMAIL=owner@example.com DATABASE_URL=sqlite+pysqlite:///:memory: python -m pytest -q`. Local browser-tested registration, OTP, role checks, admin user disable/restore, department creation, sign-out, mobile login. Email transport only simulated in local test; hosted delivery must be verified separately.

## Verified deployment (2026-12-23)
Production: https://classpulse-ai-naveen.vercel.app/
- Homepage and login HTTP 200.
- /api/health returned connected PostgreSQL and configured OTP.
- /api/departments returned persisted General department.
- Unauthenticated /api/admin/users correctly returned 401.
- Administrator OTP request to the designated owner address returned 200 after SMTP accepted the message. Recipient inbox/OTP entry was not independently verified.
- Full role/authentication workflow and browser interactions tested with separate local SQLite and fictional data, including OTP failure/replay, logout, reset, and admin access controls.
- Production PostgreSQL uses the verified transaction pooler and a dedicated runtime role restricted to a private classpulse schema. No credentials are included in this source archive.

## Classroom workspace upgrade
- The primary owner keeps email OTP; a separate explicit password-only administrator is seeded through NAVEEN_ADMIN_EMAIL and NAVEEN_ADMIN_PASSWORD_HASH. Provide a strong Argon2id hash via the hosting environment. No real passwords or password hashes are included.
- User search/filter/export, active/disabled status, role and department editing, department add/rename/delete when empty (default protected).
- Administrator creates/edits/archives/restores classrooms and assigns verified teachers, enrolls verified students, configures schedules, and sees an audit history.
- Teachers can see only assigned classrooms/rosters and record, update and export manual attendance. Students can see their own classroom schedules and attendance only. Unassigned accounts cannot access records.
- Attendance accepts present, absent, late and excused statuses; duplicate entries update rather than creating duplicates. Enrollment removal is blocked when it would hide attendance history. No camera monitoring or fabricated AI metrics.
- Run both test modules in isolated SQLite separately, or with pytest; tests contain only synthetic accounts. Actual SMTP still uses the configured sender.

### Upgrade verification (2026-12-23)
- Both backend test suites passed in isolated SQLite; verified account and role isolation, direct password-only secondary admin, owner OTP, class creation, enrollment, teacher attendance, student-only access and audit history.
- Desktop browser tested password-only sign-in, filtered CSV export, classroom creation, enrollment, attendance marking, audit log, sign-out and responsive mobile login.
- Production same URL: health database connected; password-only admin successfully signed in without OTP; admin dashboard/users/audit/classes/departments/profile returned 200; logout succeeded and protected route returned 401 afterward. No synthetic classroom/student records were added to production.

## Student workspace (six modules)
1. My Attendance: subject-wise percentages (present + late / recorded non-excused days), history, low-attendance notices, month/subject filters and PDF/XLSX downloads.
2. Timetable: actual enrolled, active classroom schedules.
3. Lecture Notes: teacher-published notes only for enrolled subjects; teacher local extractive and optional Gemini draft, review before publishing.
4. AI Chatbot: server-side Gemini 3.5 Flash-Lite general educational tutor or answers with teacher-approved retrieved lecture evidence. It signals when no course evidence is available. The configured API key remains server-side. Clicking Ask Gemini sends the question and opted-in excerpts to Google; no attendance/profile data is sent. Per-user/global usage caps and local retrieval fallback prevent quota abuse. Teacher selects whether a note's contents may be sent to Gemini. Do not enter private details.
5. Notifications: low attendance (<75%), newly published lecture notes, active check-ins; mark read persists.
6. QR Check-in: teacher starts a short-lived unpredictable QR token; authenticated enrolled student scans locally with jsQR or enters code manually. Duplicate attendance prevented, manual alternative remains. No photos, recordings or face/emotion inference.
Faculty/Admin: start/close QR sessions, publish/remove notes, review drafts; teachers only access their assigned classrooms. 
The three backend test suites cover access restrictions, duplicate check-in prevention, note consent gating, report formats, notifications, and previous auth/classroom workflows. The Gemini provider was separately tested on a fictional Python question; no real student records were sent.

### Verified release
Production same URL: https://classpulse-ai-naveen.vercel.app/. Database health and configured Gemini verified; the live administrator login and fictional Gemini lecture-summary generation both succeeded. Separate local browser tests exercised teacher note publishing and QR creation, all six student sections, Gemini UI using a test fixture, authenticated check-in, notification read state, real PDF/XLSX downloads and mobile layout. Actual Gemini API reply verified locally on fictional material. No test student or lecture material was persisted to production.
