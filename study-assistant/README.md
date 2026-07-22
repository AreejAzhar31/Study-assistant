# Studio — Personalized Study Assistant (Frontend)

A complete, responsive React frontend for a personalized study assistant —
now fully wired to the real backend (Module 2) and AI service (Module 3).
No mock data drives the app anymore; everything you do in the UI hits real
APIs and is persisted in PostgreSQL.

## Tech stack

React 19 · TypeScript · Vite · Tailwind CSS v4 · React Router · TanStack
React Query · Axios · Framer Motion · React Hook Form · Zod · lucide-react ·
Vitest · Testing Library

## Getting started

This app needs the backend and AI service running too — see the root
`README.md` for the full three-service setup. Once those are up:

```bash
npm install
cp .env.example .env    # defaults already point at localhost:8000 / :8001
npm run dev              # start dev server on :5173
npm run build             # production build
npm test                  # run the test suite
```

Registering an account creates a real user in the backend's database.

## Folder structure

```
src/
  components/
    ui/            Reusable primitives (Button, Card, Input, Modal, ...)
    layout/         PublicNavbar, PublicFooter, Sidebar, Topbar, AppShell
    landing/        Hero, Features, HowItWorks, CallToAction
    auth/           AuthLayout, ProtectedRoute
    create/         FileDropzone (used by the New Study Pack page)
    dashboard/      Greeting, SubjectCards, RecentStudyPacks, ProgressOverview, SideWidgets
    studypack/      NotesEditor, CheatSheetView, ResourceList
    flashcards/     FlashcardDeck (flip / next / prev / shuffle / favorite / learned)
    chat/           ChatHistorySidebar, MessageBubble, TypingIndicator, ChatComposer
  pages/            One file per route, including CreateStudyPackPage (see App.tsx)
  context/          AuthContext (session restore + real login/register), ThemeContext
  hooks/            React Query hooks (useStudyData.ts)
  services/         Real API clients — see below
  types/            Shared TypeScript interfaces
  lib/              utils.ts, validation.ts (Zod schemas)
  test/             Vitest setup
```

## Services layer

- **`apiClient.ts`** — two Axios instances: one for the backend (Module 2),
  one for the AI service (Module 3). Both attach the stored access token to
  every request and automatically refresh it once on a 401 before retrying.
- **`authService.ts`** — real register/login/logout against the backend.
- **`studyPackService.ts`** — subjects, study packs, notes, flashcards, cheat
  sheets, resources, favorites — all real backend calls.
- **`chatService.ts`** — chat sessions come from the backend; sending a
  message goes to the AI service, which persists both the user message and
  the reply back to the backend itself.
- **`aiService.ts`** — generate-notes/flashcards/cheatsheet, regenerate,
  file upload (`.txt`/`.pdf`), and search — all calling the AI service.

## New: creating a study pack

`/study-pack/new` (linked from the dashboard's **New study pack** button)
lets you build a study pack two ways:
- **From a topic** — the AI agent searches trusted educational sites and
  generates notes, flashcards, and a cheat sheet from what it finds.
- **From a document** — drag and drop a `.txt` or `.pdf` file; its text is
  extracted by the AI service's file-read plugin and used as the source
  material instead of a web search.

Both paths create a real study pack via the backend, then call the AI
service's generate-* endpoints with `persist=true`, so everything is saved
before you land on the finished study pack page.

## Running the tests

```bash
npm test
```

33 tests: utility functions, Zod validation schemas, `authService` with a
mocked API client (token storage on success, cleanup on failure), the
`Button` primitive, and an integration test rendering the real `LoginPage`
inside its providers to confirm validation errors actually appear in the DOM.

## Notes

- Dark mode is wired end-to-end via `ThemeContext` (toggle in Settings) using
  Tailwind's class-based dark variant.
- Forms use React Hook Form + Zod (`src/lib/validation.ts`) for validation.
- All pages are responsive from mobile up; the sidebar collapses to a
  slide-over menu below the `md` breakpoint.
- A page refresh doesn't log you out — `AuthContext` restores the session
  from the stored access token on load.
