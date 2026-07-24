# Personalized Study Assistant — Backend (API + Database)

A complete FastAPI + PostgreSQL backend built with clean architecture. This
module contains **no AI generation logic** — the notes "regenerate" endpoint
and the chat message endpoints are placeholders the AI module can call into
later (see "Where the AI module plugs in" below).

## Tech stack

Python · FastAPI · SQLAlchemy 2.0 · PostgreSQL · Alembic · Pydantic v2 · JWT
(python-jose) · bcrypt

## Folder structure (clean architecture)

```
app/
  main.py            FastAPI app, router wiring, CORS, error handlers
  core/               config.py (Settings), security.py (hashing + JWT)
  database/           base.py (declarative Base), session.py (engine, get_db)
  models/             SQLAlchemy ORM models, one file per table/domain
  schemas/            Pydantic request/response schemas
  repositories/       Data-access layer (BaseRepository + per-entity repos)
  services/           Business logic (ownership checks, rules, orchestration)
  controllers/        Request → service → response shaping, called by routes
  routes/             APIRouter definitions (thin, wire HTTP to controllers)
  middleware/         auth.py (JWT dependency), error_handlers.py
  utils/              exceptions.py, pagination.py
migrations/           Alembic environment + versioned migrations
```

Request flow: **route → controller → service → repository → model**

## Database schema (PostgreSQL, 15 tables)

`users`, `refresh_tokens`, `subjects`, `topics`, `study_pack_topics` (M:M),
`study_packs`, `notes`, `flashcards`, `cheat_sheets`, `resources`,
`favorites`, `progress`, `search_history`, `chat_sessions`, `chat_messages`

All tables use UUID primary keys and `created_at` / `updated_at` timestamps.
Foreign keys cascade on delete where appropriate (deleting a study pack
removes its notes, flashcards, cheat sheets, resources, etc.).

## Getting started

### 1. Prerequisites

- Python 3.11+
- PostgreSQL 14+ running locally (or update `DATABASE_URL`)

### 2. Create the database

```sql
CREATE USER study_user WITH PASSWORD 'study_pass';
CREATE DATABASE study_assistant OWNER study_user;
GRANT ALL PRIVILEGES ON DATABASE study_assistant TO study_user;
```

### 3. Install dependencies

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Configure environment

```bash
cp .env.example .env
# edit .env if your DATABASE_URL / JWT secret differ from the defaults
```

### 5. Run migrations

```bash
alembic upgrade head
```

### 6. Start the server

```bash
uvicorn app.main:app --reload --port 8000
```

- API base: `http://localhost:8000/api/v1`
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- OpenAPI JSON: `http://localhost:8000/openapi.json`
- Health check: `http://localhost:8000/health`

## Authentication

JWT access + refresh tokens, with refresh tokens tracked server-side
(`refresh_tokens` table) so they can be rotated and revoked.

- `POST /api/v1/auth/register` — create account, returns access + refresh token
- `POST /api/v1/auth/login` — returns access + refresh token
- `POST /api/v1/auth/refresh` — exchanges a valid refresh token for a new pair
  (rotation: the old refresh token is revoked immediately)
- `POST /api/v1/auth/logout` — revokes the given refresh token
- `GET /api/v1/auth/me` — current user (requires `Authorization: Bearer <access_token>`)

Access tokens expire after 30 minutes by default; refresh tokens after 30
days. Every protected route requires `Authorization: Bearer <access_token>`.

## REST API overview

All routes below are prefixed with `/api/v1` and (except auth) require a
bearer token. Full request/response schemas are in Swagger.

| Resource | Endpoints |
|---|---|
| Auth | `POST /auth/register`, `/login`, `/refresh`, `/logout`, `GET /auth/me` |
| Users | `GET /users/me`, `PUT /users/me` |
| Subjects | `GET/POST /subjects`, `GET/PUT/DELETE /subjects/{id}` |
| Topics | `GET /subjects/{id}/topics`, `POST/PUT/DELETE /topics(/{id})` |
| Study Packs | `GET/POST /study-packs`, `GET/PUT/DELETE /study-packs/{id}` |
| Notes | `GET/PUT /study-packs/{id}/notes`, `POST /study-packs/{id}/notes/regenerate` |
| Flashcards | `GET /study-packs/{id}/flashcards`, `POST/PUT/DELETE /flashcards(/{id})` |
| Cheat Sheets | `GET /study-packs/{id}/cheat-sheets`, `POST/PUT/DELETE /cheat-sheets(/{id})` |
| Resources | `GET /study-packs/{id}/resources`, `POST/PUT/DELETE /resources(/{id})` |
| Favorites | `GET/POST /favorites`, `POST /favorites/toggle/{pack_id}`, `DELETE /favorites/{id}` |
| Progress | `GET/POST /progress`, `PUT /progress/{pack_id}` (upsert), `DELETE /progress/{id}` |
| Search History | `GET/POST /search-history`, `DELETE /search-history/{id}`, `DELETE /search-history` (clear) |
| Chat History | `GET/POST /chat-sessions`, `GET/PUT/DELETE /chat-sessions/{id}`, `PATCH /chat-sessions/{id}/memory`, `POST /chat-sessions/{id}/messages`, `DELETE /chat-sessions/messages/{id}` |

Every resource enforces ownership: a user can only read/write their own
subjects, study packs, and everything nested under them (a 403 is returned
otherwise, 404 if the resource doesn't exist at all).

## Where the AI module plugs in

Two places are deliberately left as placeholders, clearly marked in code:

1. **`app/services/note_service.py` → `NoteService.regenerate()`** — called by
   `POST /study-packs/{id}/notes/regenerate`. Currently returns a static
   placeholder string. Replace the body with a real generation call and save
   the result the same way (`self.repo.update(note, content=...)`).

2. **`app/routes/chat_routes.py` → `POST /chat-sessions/{id}/messages`** —
   currently just stores whatever message (user or assistant) it's given.
   The AI module should call this endpoint twice per turn: once to persist
   the user's message, and again with `role="assistant"` once it has a reply.

No other part of the codebase needs to change to add AI generation.

## Creating new migrations

After changing a model in `app/models/`:

```bash
alembic revision --autogenerate -m "describe the change"
alembic upgrade head
```

## Running the tests

```bash
pip install -r requirements.txt   # includes pytest
pytest
```

31 tests against an isolated in-memory SQLite database (created fresh per
test, no PostgreSQL required to run the suite) — auth (register/login/
refresh rotation/logout revocation), subjects and study packs CRUD, cascading
deletes, ownership enforcement (a second user gets 403/404 on another user's
resources), and the persisted chat-session memory endpoint (including a test
that writes memory in one request and reads it back in a completely separate
one, the same way an AI service restart would).

## Notes

- Password hashing uses `bcrypt` directly (not `passlib`, which has a known
  incompatibility with bcrypt ≥ 4.1).
- `CheatSheet.content` and other flexible fields are stored as JSON columns,
  matching the shape the frontend expects (bullets / table / code / formula).
- CORS origins are configurable via `CORS_ORIGINS` in `.env` — update this to
  match wherever the frontend (Module 1) is served from.
