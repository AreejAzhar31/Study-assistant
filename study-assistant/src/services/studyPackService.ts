import { apiClient, extractErrorMessage } from "./apiClient";
import type { CheatSheetSection, StudyPack, Subject } from "@/types";

// --- Backend response shapes (snake_case) -----------------------------

interface BackendSubject {
  id: string;
  name: string;
  emoji: string;
  color: string;
  topic_count: number;
  pack_count: number;
}

interface BackendStudyPack {
  id: string;
  subject_id: string;
  title: string;
  progress: number;
  topics: string[];
  is_favorite: boolean;
  updated_at: string;
}

interface BackendFlashcard {
  id: string;
  front: string;
  back: string;
  learned: boolean;
  favorite: boolean;
}

interface BackendCheatSheet {
  id: string;
  heading: string;
  kind: "bullets" | "table" | "code" | "formula";
  content: Record<string, unknown>;
}

interface BackendResource {
  id: string;
  title: string;
  type: "article" | "video" | "pdf" | "site";
  url: string;
}

function mapCheatSheet(c: BackendCheatSheet): CheatSheetSection {
  return {
    id: c.id,
    heading: c.heading,
    kind: c.kind,
    bullets: c.kind === "bullets" ? (c.content.bullets as string[]) : undefined,
    table: c.kind === "table" ? (c.content as CheatSheetSection["table"]) : undefined,
    code: c.kind === "code" ? (c.content as CheatSheetSection["code"]) : undefined,
    formula: c.kind === "formula" ? (c.content.formula as CheatSheetSection["formula"]) : undefined,
  };
}

// --- Subjects -----------------------------------------------------------

export async function getSubjects(): Promise<Subject[]> {
  const [{ data: subjects }, { data: packs }] = await Promise.all([
    apiClient.get<BackendSubject[]>("/subjects"),
    apiClient.get<BackendStudyPack[]>("/study-packs", { params: { limit: 200 } }),
  ]);

  return subjects.map((s) => {
    const subjectPacks = packs.filter((p) => p.subject_id === s.id);
    const avgProgress = subjectPacks.length
      ? Math.round(subjectPacks.reduce((sum, p) => sum + p.progress, 0) / subjectPacks.length)
      : 0;
    return {
      id: s.id,
      name: s.name,
      emoji: s.emoji,
      color: s.color,
      packCount: s.pack_count,
      progress: avgProgress,
    };
  });
}

export async function createSubject(input: { name: string; emoji?: string; color?: string }): Promise<Subject> {
  const { data } = await apiClient.post<BackendSubject>("/subjects", input);
  return { id: data.id, name: data.name, emoji: data.emoji, color: data.color, packCount: 0, progress: 0 };
}

// --- Study packs ----------------------------------------------------------

function mapPackSummary(p: BackendStudyPack): Omit<StudyPack, "notes" | "cheatSheet" | "flashcards" | "resources"> {
  return {
    id: p.id,
    subjectId: p.subject_id,
    title: p.title,
    topics: p.topics,
    favorite: p.is_favorite,
    updatedAt: p.updated_at,
    progress: p.progress,
  };
}

export async function getStudyPacks(): Promise<StudyPack[]> {
  const { data } = await apiClient.get<BackendStudyPack[]>("/study-packs", { params: { limit: 200 } });
  // List views only need the summary fields — notes/cards/sheets/resources
  // are loaded lazily by getStudyPackById when a specific pack is opened.
  return data.map((p) => ({ ...mapPackSummary(p), notes: "", cheatSheet: [], flashcards: [], resources: [] }));
}

export async function getStudyPackById(id: string): Promise<StudyPack | undefined> {
  try {
    const [{ data: pack }, { data: note }, { data: flashcards }, { data: cheatSheets }, { data: resources }] =
      await Promise.all([
        apiClient.get<BackendStudyPack>(`/study-packs/${id}`),
        apiClient.get<{ content: string }>(`/study-packs/${id}/notes`),
        apiClient.get<BackendFlashcard[]>(`/study-packs/${id}/flashcards`, { params: { limit: 200 } }),
        apiClient.get<BackendCheatSheet[]>(`/study-packs/${id}/cheat-sheets`, { params: { limit: 50 } }),
        apiClient.get<BackendResource[]>(`/study-packs/${id}/resources`, { params: { limit: 50 } }),
      ]);

    return {
      ...mapPackSummary(pack),
      notes: note.content,
      cheatSheet: cheatSheets.map(mapCheatSheet),
      flashcards: flashcards.map((f) => ({ id: f.id, front: f.front, back: f.back, learned: f.learned, favorite: f.favorite })),
      resources: resources.map((r) => ({ id: r.id, title: r.title, type: r.type, url: r.url })),
    };
  } catch (error) {
    console.error(extractErrorMessage(error));
    return undefined;
  }
}

export async function createStudyPack(input: { title: string; subjectId: string; topicIds?: string[] }): Promise<StudyPack> {
  const { data } = await apiClient.post<BackendStudyPack>("/study-packs", {
    title: input.title,
    subject_id: input.subjectId,
    topic_ids: input.topicIds ?? [],
  });
  return { ...mapPackSummary(data), notes: "", cheatSheet: [], flashcards: [], resources: [] };
}

export async function toggleFavorite(id: string): Promise<{ id: string; favorite: boolean }> {
  const { data } = await apiClient.post<{ detail: string }>(`/favorites/toggle/${id}`);
  return { id, favorite: data.detail === "favorited" };
}

export async function getNote(id: string): Promise<string> {
  const { data } = await apiClient.get<{ content: string }>(`/study-packs/${id}/notes`);
  return data.content;
}

export async function saveNotes(id: string, notes: string): Promise<{ id: string; notes: string }> {
  const { data } = await apiClient.put<{ content: string }>(`/study-packs/${id}/notes`, { content: notes });
  return { id, notes: data.content };
}

export async function markFlashcardLearned(cardId: string, learned: boolean): Promise<{ cardId: string; learned: boolean }> {
  await apiClient.put(`/flashcards/${cardId}`, { learned });
  return { cardId, learned };
}

export async function toggleFlashcardFavorite(cardId: string, favorite: boolean): Promise<{ cardId: string }> {
  await apiClient.put(`/flashcards/${cardId}`, { favorite });
  return { cardId };
}
