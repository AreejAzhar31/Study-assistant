# Personalized Study Assistant — AI Agent & Search Engine

A standalone FastAPI microservice that turns a topic into study notes,
flashcards, cheat sheets, and MCQs by searching trusted educational sites,
extracting and cleaning their content, and generating structured output with
Groq — plus a chatbot grounded in each study pack's content. This module
never touches the database directly; it writes results back to the Module 2
backend over HTTP, using whatever JWT the calling user already has.

## Tech stack

Python · FastAPI · LangChain · LangGraph · Groq (`langchain-groq`, Llama models) ·
Tavily · BeautifulSoup · Trafilatura · Pydantic · MCP (`mcp` Python SDK)

## Pipeline

```
User topic
  → Tavily Search (restricted to trusted educational domains)
  → Content Extraction (Trafilatura, BeautifulSoup fallback)
  → Cleaning (whitespace/boilerplate normalization)
  → Chunking (LangChain RecursiveCharacterTextSplitter)
  → Groq (via LangChain, custom prompt templates per artifact)
  → Structured JSON output (parsed + validated with Pydantic)
```

Every generation prompt includes an explicit grounding instruction telling
Groq to answer only from the retrieved source content and to say so rather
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
    chunking_service.py     LangChain text splitting into Groq-ready context
    generation_service.py   Groq calls + JSON parsing for each artifact
    pipeline_service.py     Orchestrates search -> extract -> clean -> chunk
    backend_client.py       HTTP client for the Module 2 backend (forwards JWT)
    content_service.py      Wires pipeline + generation + backend persistence
    chat_service.py         Study-pack-grounded chatbot with conversation history
  agents/graph.py           Supervisor + worker LangGraph agent (see below)
  mcp_server/server.py      MCP server: one resource + one tool (see below)
  routes/ai_routes.py       All 9 endpoints
```

## Getting started

### 1. Get your API keys
- **Groq**: [console.groq.com/keys](https://console.groq.com/keys) (free tier works)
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
Edit `.env` and paste in your real `GROQ_API_KEY` and `TAVILY_API_KEY`.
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
| `POST /ai/upload` | File-read plugin — extracts text from an uploaded `.txt`/`.pdf` file, returned as `source_text` for the generate-* endpoints |
| `POST /ai/agent/run` | Supervisor + worker agent graph — routes to research/notes/flashcards sub-agents based on free-text `instructions` |
| `GET /ai/tool-logs` | Recent tool calls (search, extraction, Groq calls, backend writes, file reads, agent graph steps) with timestamps and durations |

## Persisted session memory

The chatbot doesn't just replay transcript — after each turn, a small Groq
call extracts durable facts worth remembering (skill level, topics already
covered, stated preferences) and merges them into the chat session's
`memory` field, **persisted in Postgres via the backend** (`PATCH
/chat-sessions/{id}/memory`), not just held in this service's RAM. That means
memory survives an AI service restart. Extraction is best-effort: if it fails
or returns nothing new, the chat reply itself is unaffected.

## Tool-call logging

Every tool the agent uses — web search, page extraction, each Groq
generation call, file reads, and backend writes — is wrapped with a logging
decorator (`app/core/tool_logging.py`) that records the tool name, arguments
(with secrets like tokens/passwords redacted), start/end timestamps, and
duration. Entries are written as JSON lines to `logs/tool_calls.log` (so they
survive a restart) and are also queryable live via `GET /api/v1/ai/tool-logs`.

## File-read plugin

`app/services/file_reader_service.py` reads `.txt` (with encoding fallback)
and `.pdf` (via `pypdf`, with a clear error if a PDF has no extractable text,
e.g. a scanned document) files into plain text. `POST /api/v1/ai/upload`
exposes this over the API; the frontend's **New study pack** page uses it to
let a user build a study pack from an uploaded document instead of a topic
search.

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
asks Groq to answer only from that material. Both the user's message and
the assistant's reply are written back to the backend's chat endpoints, so
chat history stays authoritative there — this service holds no state of its
own between requests.

## Supervisor + worker agent graph

`app/agents/graph.py` builds a small [LangGraph](https://langchain-ai.github.io/langgraph/)
`StateGraph` with a supervisor node and three worker nodes:

```
        START
          |
          v
   +-------------+
   | supervisor  |<-------------------+
   +-------------+                    |
     |     |     |                    |
     v     v     v                    |
research  notes  flashcards ----------+
   |
   v (if "finish")
  END
```

The supervisor is itself an LLM call (Groq) that reads the student's free
text `instructions` plus which workers have already run, and returns which
worker should act next — `research`, `notes`, `flashcards`, or `finish`. It
never repeats a worker, and a hard step cap (`MAX_STEPS = 6`) plus a
deterministic heuristic fallback (used if the LLM call errors or returns an
unusable decision) guarantee the graph always terminates. Try it:

```bash
curl -X POST http://localhost:8001/api/v1/ai/agent/run \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <access_token>" \
  -d '{"topic": "Binary Search Trees", "instructions": "give me flashcards on this", "persist": false}'
```

The response includes `route_log` — the step-by-step routing decisions —
so you can see exactly which sub-agents ran and why. Every supervisor
decision and every worker's execution is also wrapped with the same
`@log_tool_call` decorator used everywhere else (tags
`agent_supervisor_route`, `agent_worker_research`, `agent_worker_notes`,
`agent_worker_flashcards`), so a full run shows up step-by-step in
`GET /api/v1/ai/tool-logs`.

## MCP server

`app/mcp_server/server.py` exposes this service over the
[Model Context Protocol](https://modelcontextprotocol.io) so any MCP client
(Claude Desktop, Cline, Continue, MCP Inspector, ...) can use it directly —
no REST calls needed:

- **Resource** — `study-pack://{pack_id}/notes`: read-only, returns a study
  pack's current notes content.
- **Tool** — `generate_flashcards(topic, count=10, study_pack_id=None)`:
  runs the same search → extract → chunk → Groq pipeline used by
  `POST /ai/generate-flashcards`, optionally persisting the result if
  `study_pack_id` is given.

Because the MCP server is launched as its own long-lived process by the
client rather than by a browser session, it has no per-request bearer token
to forward. Instead it uses one fixed service-account token —
set `MCP_BACKEND_TOKEN` in `.env` to a real access token from
`POST /api/v1/auth/login` on the backend.

### Test it with MCP Inspector (no client setup required)

```bash
npx @modelcontextprotocol/inspector python -m app.mcp_server.server
```

This opens a local web UI where you can call `generate_flashcards` and read
the `study-pack://…/notes` resource directly and see the raw MCP traffic.

### Connect it to Claude Desktop

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "study-assistant": {
      "command": "/absolute/path/to/ai/venv/bin/python",
      "args": ["-m", "app.mcp_server.server"],
      "cwd": "/absolute/path/to/ai"
    }
  }
}
```

Restart Claude Desktop; the tool and resource will appear in the 🔌 menu.
The same shape works for Cline/Continue's `mcpServers` config in VS Code.

## Anti-hallucination approach

1. Every generation prompt template includes an explicit `GROUNDING_RULE`
   (`app/prompts/templates.py`) telling Groq to use only the retrieved
   source content and to say when something isn't covered rather than invent
   it.
2. The chatbot's system prompt applies the same rule and is handed the
   study pack's actual generated content as context — if there's no study
   pack attached, it's told to say so explicitly rather than answer freely
   (`ChatResponse.grounded` reflects this).
3. Search itself is restricted to a curated allowlist of educational domains,
   so the source material feeding generation is already higher-quality than
   an open web search.

## Running the tests

```bash
pip install -r requirements.txt   # includes pytest
pytest
```

46 tests, all Groq/Tavily/backend calls mocked — no API keys or running
backend required. Covers: trusted-domain search filtering, the file-read
plugin (`.txt`/`.pdf`, including a real generated blank PDF to test the
no-extractable-text error path), Groq JSON response parsing (including
markdown-fence stripping and malformed-output handling), the tool-call
logging hook (success/error/secret-redaction), full route-level integration
tests for every endpoint including `generate-notes` end-to-end and
`generate-flashcards` with `persist=true` actually writing through the
backend client, the chatbot's grounding + persisted-memory behavior
(including that memory extraction failures never break the chat reply), the
supervisor/worker agent graph (routes to ≥2 distinct workers, never repeats
a worker, falls back to a deterministic heuristic if the LLM routing call
fails), and the MCP server's resource/tool registration and behavior.

This sandbox's network egress doesn't reach `api.groq.com`
or `api.tavily.com`, so the automated suite mocks those calls rather than
hitting them live. Run the service against your own real keys (see Getting
Started above) to exercise the exact same code paths end-to-end with real
responses — the mocked tests exist to keep this fast and reproducible
without needing live keys just to run `pytest`.

## Design choice: pipeline vs. shared DB models

This module writes to the backend over HTTP rather than sharing SQLAlchemy
models with Module 2. That keeps the two services fully decoupled (this one
can be redeployed, scaled, or replaced independently) and means every write
still goes through Module 2's existing ownership checks and validation —
this service never talks to PostgreSQL directly.
