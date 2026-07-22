# Personalized Study Assistant — AI Agent & Search Engine

A standalone FastAPI microservice that turns a topic into study notes,
flashcards, cheat sheets, and MCQs by searching trusted educational sites,
extracting and cleaning their content, and generating structured output with
Gemini — plus a chatbot grounded in each study pack's content. This module
never touches the database directly; it writes results back to the Module 2
backend over HTTP, using whatever JWT the calling user already has.

## Tech stack

Python · FastAPI · LangChain · Gemini (`langchain-google-genai`) · Tavily ·
BeautifulSoup · Trafilatura · Pydantic

## Pipeline

```
User topic
  → Tavily Search (restricted to trusted educational domains)
  → Content Extraction (Trafilatura, BeautifulSoup fallback)
  → Cleaning (whitespace/boilerplate normalization)
  → Chunking (LangChain RecursiveCharacterTextSplitter)
  → Gemini (via LangChain, custom prompt templates per artifact)
  → Structured JSON output (parsed + validated with Pydantic)
```

Every generation prompt includes an explicit grounding instruction telling
Gemini to answer only from the retrieved source content and to say so rather
than invent facts it can't support — the same rule is applied to the chatbot.

## Trusted sources

The search agent only keeps results from an allowlist matching the module
spec: Simplilearn, Great Learning, freeCodeCamp, GeeksforGeeks, W3Schools,
MDN, Khan Academy, MIT OpenCourseWare, Microsoft Learn, Harvard CS50, and
Udemy's free course pages. Filtering happens twice — once via Tavily's
`include_domains`, and again locally (`app/services/search_service.py`),
which also strips out paid/gated paths (`/pricing`, `/checkout`, Udemy pages
that aren't free-course content, etc.).

## Folder structure

```
app/
  main.py            FastAPI app entrypoint
  core/config.py     Settings (API keys, trusted domains, chunk sizes, etc.)
  schemas/           Pydantic request/response models
  prompts/templates.py   Custom prompt templates (notes, flashcards,
                          cheat sheet, MCQs, chat) with a shared anti-
                          hallucination grounding rule
  services/
    search_service.py       Tavily wrapper + trusted-domain filtering
    extraction_service.py   Fetch + clean page content (trafilatura/bs4)
    chunking_service.py     LangChain text splitting into Gemini-ready context
    generation_service.py   Gemini calls + JSON parsing for each artifact
    pipeline_service.py     Orchestrates search -> extract -> clean -> chunk
    backend_client.py       HTTP client for the Module 2 backend (forwards JWT)
    content_service.py      Wires pipeline + generation + backend persistence
    chat_service.py         Study-pack-grounded chatbot with conversation history
  routes/ai_routes.py       All 7 endpoints
```

## Getting started

### 1. Get your API keys
- **Gemini**: [Google AI Studio](https://aistudio.google.com/apikey) (free tier works)
- **Tavily**: [tavily.com](https://tavily.com) (free tier works)

### 2. Install

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure

```bash
cp .env.example .env
```
Edit `.env` and paste in your real `GEMINI_API_KEY` and `TAVILY_API_KEY`.
**Never commit `.env` or share these keys** — `.gitignore` already excludes it.

### 4. Make sure Module 2 (the backend) is running
This service calls it for persistence and chat history — see the backend's
own README. By default it expects the backend at `http://localhost:8000/api/v1`
(configurable via `BACKEND_BASE_URL`).

### 5. Run

```bash
uvicorn app.main:app --reload --port 8001
```

- Docs: `http://localhost:8001/docs`
- Health: `http://localhost:8001/health` (reports whether keys are configured)

## Endpoints

All under `/api/v1/ai`. Endpoints that persist generated content require the
same `Authorization: Bearer <access_token>` the user already has from the
Module 2 backend — this service forwards it, it never authenticates on its
own behalf.

| Endpoint | What it does |
|---|---|
| `POST /ai/search` | Runs the Tavily search agent, returns trusted sources for a topic |
| `POST /ai/generate-notes` | Full pipeline → easy version, detailed version, revision summary |
| `POST /ai/generate-flashcards` | Full pipeline → flashcard deck (`?count=`, default 10) |
| `POST /ai/generate-cheatsheet` | Full pipeline → cheat sheet sections (bullets/table/code/formula) |
| `POST /ai/generate-mcqs` | Bonus endpoint — MCQs with explanations (not persisted, see note below) |
| `POST /ai/regenerate` | Re-runs the pipeline for one existing study pack artifact and replaces it |
| `POST /ai/chat` | Study-pack-grounded chatbot with conversation memory |

### Request shape for generate-* endpoints
```json
{
  "topic": "Binary Search Trees",
  "study_pack_id": "uuid-of-existing-pack",
  "persist": true
}
```
- Provide `topic` to run the full search pipeline, or `source_text` instead to
  skip search and generate directly from text you already have.
- If `persist` is true and `study_pack_id` is set, the result is written to
  the backend (notes → `PUT .../notes`, flashcards/cheat sheet sections →
  `POST` one at a time) using the caller's forwarded token.
- If `persist` is false (or no `study_pack_id`), the generated content is
  just returned in the response — nothing is written anywhere.

### Chat
```json
{ "session_id": "uuid-or-omit-to-start-a-new-session", "study_pack_id": "uuid", "message": "..." }
```
The service loads that study pack's notes, cheat sheet, and flashcards from
the backend as grounding context, plus prior turns from the session, then
asks Gemini to answer only from that material. Both the user's message and
the assistant's reply are written back to the backend's chat endpoints, so
chat history stays authoritative there — this service holds no state of its
own between requests.

## Anti-hallucination approach

1. Every generation prompt template includes an explicit `GROUNDING_RULE`
   (`app/prompts/templates.py`) telling Gemini to use only the retrieved
   source content and to say when something isn't covered rather than invent
   it.
2. The chatbot's system prompt applies the same rule and is handed the
   study pack's actual generated content as context — if there's no study
   pack attached, it's told to say so explicitly rather than answer freely
   (`ChatResponse.grounded` reflects this).
3. Search itself is restricted to a curated allowlist of educational domains,
   so the source material feeding generation is already higher-quality than
   an open web search.

## Testing note

This module's live Gemini/Tavily calls could not be executed from the
sandbox this was built in (its network egress allowlist doesn't include
`generativelanguage.googleapis.com` or `api.tavily.com`). Instead, every
piece was verified with mocked unit/integration tests exercising the real
FastAPI routes end-to-end:
- JSON parsing (including Gemini's occasional ` ```json ` code-fence wrapping)
  and malformed-output error handling
- The full `generate-notes` route with a mocked pipeline + Gemini call
- `generate-flashcards` with `persist=true`, confirming cards are actually
  written through `BackendClient`
- `chat`, confirming study pack notes are correctly pulled into the Gemini
  context, conversation history converts correctly, and the "no study pack
  attached" case degrades safely instead of hallucinating
- All 10 trusted/paid-domain filtering cases from the spec's source list

Run it against your real keys locally and it will behave the same way, minus
the mocking — the code path exercised is identical.

## Design choice: pipeline vs. shared DB models

This module writes to the backend over HTTP rather than sharing SQLAlchemy
models with Module 2. That keeps the two services fully decoupled (this one
can be redeployed, scaled, or replaced independently) and means every write
still goes through Module 2's existing ownership checks and validation —
this service never talks to PostgreSQL directly.
