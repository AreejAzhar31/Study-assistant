import { mockDelay } from "./apiClient";
import { studyPacks, subjects } from "@/mock/studyPacks";
import type { StudyPack, Subject } from "@/types";

/** PLACEHOLDER — replace with: return apiClient.get('/subjects') */
export async function getSubjects(): Promise<Subject[]> {
  await mockDelay(400);
  return subjects;
}

/** PLACEHOLDER — replace with: return apiClient.get('/study-packs') */
export async function getStudyPacks(): Promise<StudyPack[]> {
  await mockDelay(500);
  return studyPacks;
}

/** PLACEHOLDER — replace with: return apiClient.get(`/study-packs/${id}`) */
export async function getStudyPackById(id: string): Promise<StudyPack | undefined> {
  await mockDelay(400);
  return studyPacks.find((p) => p.id === id);
}

/** PLACEHOLDER — replace with: return apiClient.patch(`/study-packs/${id}/favorite`) */
export async function toggleFavorite(id: string): Promise<{ id: string; favorite: boolean }> {
  await mockDelay(200);
  const pack = studyPacks.find((p) => p.id === id);
  return { id, favorite: !pack?.favorite };
}

/** PLACEHOLDER — replace with: return apiClient.put(`/study-packs/${id}/notes`, { notes }) */
export async function saveNotes(id: string, notes: string): Promise<{ id: string; notes: string }> {
  await mockDelay(500);
  return { id, notes };
}

/**
 * PLACEHOLDER for AI regeneration — this module deliberately does NOT call any
 * AI model. It exists so the "Regenerate" button has something to call today;
 * the backend team will replace the body with a real request to the AI service.
 */
export async function regenerateNotes(id: string): Promise<{ id: string; notes: string }> {
  await mockDelay(1200);
  return {
    id,
    notes: "Regenerated notes will appear here once the AI backend is connected.",
  };
}

/** PLACEHOLDER — replace with: return apiClient.patch(`/flashcards/${cardId}`, { learned }) */
export async function markFlashcardLearned(cardId: string, learned: boolean): Promise<{ cardId: string; learned: boolean }> {
  await mockDelay(150);
  return { cardId, learned };
}

/** PLACEHOLDER — replace with: return apiClient.patch(`/flashcards/${cardId}/favorite`) */
export async function toggleFlashcardFavorite(cardId: string): Promise<{ cardId: string }> {
  await mockDelay(150);
  return { cardId };
}
