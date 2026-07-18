# Studio — Personalized Study Assistant (Frontend)

A complete, responsive React frontend for a personalized study assistant. This
module contains **UI only** — mock data and placeholder service functions
stand in for the backend/AI logic, which is out of scope for this module.

## Tech stack

React 19 · TypeScript · Vite · Tailwind CSS v4 · React Router · TanStack
React Query · Axios · Framer Motion · React Hook Form · Zod · lucide-react

## Getting started

```bash
npm install
npm run dev      # start dev server
npm run build    # production build
```

Any email/password will work on the Login and Register forms — auth is mocked
in `src/services/authService.ts`.

## Folder structure

```
src/
  components/
    ui/            Reusable primitives (Button, Card, Input, Modal, ...)
    layout/         PublicNavbar, PublicFooter, Sidebar, Topbar, AppShell
    landing/        Hero, Features, HowItWorks, CallToAction
    auth/           AuthLayout, ProtectedRoute
    dashboard/      Greeting, SubjectCards, RecentStudyPacks, ProgressOverview, SideWidgets
    studypack/      NotesEditor, CheatSheetView, ResourceList
    flashcards/     FlashcardDeck (flip / next / prev / shuffle / favorite / learned)
    chat/           ChatHistorySidebar, MessageBubble, TypingIndicator, ChatComposer
  pages/            One file per route (see App.tsx)
  context/          AuthContext, ThemeContext
  hooks/            React Query hooks (useStudyData.ts)
  services/         Placeholder API functions (auth, study packs, chat)
  mock/             Mock data (subjects, study packs, chats)
  types/            Shared TypeScript interfaces
  lib/              utils.ts, validation.ts (Zod schemas)
```

## Connecting the backend

Every service function in `src/services/` is documented with the real
endpoint it should call. The pattern throughout:

```ts
// PLACEHOLDER — replace with: return apiClient.get('/study-packs')
export async function getStudyPacks(): Promise<StudyPack[]> {
  await mockDelay(500);
  return studyPacks; // mock data
}
```

To connect a real backend:

1. Copy `.env.example` to `.env` and set `VITE_API_BASE_URL`.
2. In each `src/services/*.ts` file, replace the mock body with the
   `apiClient` call shown in the comment above it.
3. `apiClient` (`src/services/apiClient.ts`) already attaches the auth token
   from `localStorage` to every request, so no other call sites need to
   change — the React Query hooks in `src/hooks/useStudyData.ts` will pick up
   real data automatically.
4. The "Regenerate" notes button and the chat "send message" function are
   intentionally isolated (`regenerateNotes`, `sendMessage`) so the AI
   backend can be wired in without touching any UI code.

## Notes

- Dark mode is wired end-to-end via `ThemeContext` (toggle in Settings) using
  Tailwind's class-based dark variant.
- Forms use React Hook Form + Zod (`src/lib/validation.ts`) for validation.
- All pages are responsive from mobile up; the sidebar collapses to a
  slide-over menu below the `md` breakpoint.
