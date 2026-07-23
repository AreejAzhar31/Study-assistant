import { aiClient, extractErrorMessage } from "./apiClient";
import type { CheatSheetSection, Flashcard } from "@/types";

export interface SourceOut {
  title: string;
  url: string;
  domain: string;
  snippet: string;
  score: number;
}

export interface GenerateNotesResult {
  easyVersion: string;
  detailedVersion: string;
  revisionSummary: string;
  sources: SourceOut[];
  persisted: boolean;
}

export interface GenerateFlashcardsResult {
  flashcards: Pick<Flashcard, "front" | "back">[];
  sources: SourceOut[];
  persistedCount: number;
}

export interface GenerateCheatSheetResult {
  sections: CheatSheetSection[];
  sources: SourceOut[];
  persistedCount: number;
}

interface GenerationInput {
  topic?: string;
  sourceText?: string;
  studyPackId?: string;
  persist?: boolean;
}

function toPayload(input: GenerationInput) {
  return {
    topic: input.topic,
    source_text: input.sourceText,
    study_pack_id: input.studyPackId,
    persist: input.persist ?? Boolean(input.studyPackId),
  };
}

function mapCheatSheetSections(sections: Array<{ heading: string; kind: CheatSheetSection["kind"]; content: Record<string, unknown> }>): CheatSheetSection[] {
  return sections.map((s, i) => ({
    id: `generated-${i}`,
    heading: s.heading,
    kind: s.kind,
    bullets: s.kind === "bullets" ? (s.content.bullets as string[]) : undefined,
    table: s.kind === "table" ? (s.content as CheatSheetSection["table"]) : undefined,
    code: s.kind === "code" ? (s.content as CheatSheetSection["code"]) : undefined,
    formula: s.kind === "formula" ? (s.content.formula as CheatSheetSection["formula"]) : undefined,
  }));
}

export async function searchSources(topic: string, maxResults = 8): Promise<SourceOut[]> {
  const { data } = await aiClient.post("/ai/search", { topic, max_results: maxResults });
  return data.sources;
}

export async function generateNotes(input: GenerationInput): Promise<GenerateNotesResult> {
  try {
    const { data } = await aiClient.post("/ai/generate-notes", toPayload(input));
    return {
      easyVersion: data.easy_version,
      detailedVersion: data.detailed_version,
      revisionSummary: data.revision_summary,
      sources: data.sources,
      persisted: data.persisted,
    };
  } catch (error) {
    throw new Error(extractErrorMessage(error, "Couldn't generate notes right now."));
  }
}

export async function generateFlashcards(input: GenerationInput, count = 10): Promise<GenerateFlashcardsResult> {
  try {
    const { data } = await aiClient.post(`/ai/generate-flashcards?count=${count}`, toPayload(input));
    return { flashcards: data.flashcards, sources: data.sources, persistedCount: data.persisted_count };
  } catch (error) {
    throw new Error(extractErrorMessage(error, "Couldn't generate flashcards right now."));
  }
}

export async function generateCheatSheet(input: GenerationInput): Promise<GenerateCheatSheetResult> {
  try {
    const { data } = await aiClient.post("/ai/generate-cheatsheet", toPayload(input));
    return { sections: mapCheatSheetSections(data.sections), sources: data.sources, persistedCount: data.persisted_count };
  } catch (error) {
    throw new Error(extractErrorMessage(error, "Couldn't generate the cheat sheet right now."));
  }
}

export async function regenerate(
  studyPackId: string,
  target: "notes" | "flashcards" | "cheatsheet",
  instructions?: string
): Promise<unknown> {
  try {
    const { data } = await aiClient.post("/ai/regenerate", { study_pack_id: studyPackId, target, instructions });
    return data;
  } catch (error) {
    throw new Error(extractErrorMessage(error, "Couldn't regenerate that right now."));
  }
}

export async function uploadFile(file: File): Promise<{ filename: string; charCount: number; text: string }> {
  try {
    const form = new FormData();
    form.append("file", file);
    const { data } = await aiClient.post("/ai/upload", form, { headers: { "Content-Type": "multipart/form-data" } });
    return { filename: data.filename, charCount: data.char_count, text: data.text };
  } catch (error) {
    throw new Error(extractErrorMessage(error, "Couldn't read that file. Only .txt and .pdf are supported."));
  }
}
