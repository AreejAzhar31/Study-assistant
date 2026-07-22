export interface User {
  id: string;
  name: string;
  email: string;
  avatarColor: string;
  plan: "Free" | "Pro";
  joinedAt: string;
  studyStreak: number;
}

export interface Subject {
  id: string;
  name: string;
  emoji: string;
  color: string;
  packCount: number;
  progress: number; // 0-100
}

export interface Resource {
  id: string;
  title: string;
  type: "article" | "video" | "pdf" | "site";
  url: string;
}

export interface CheatSheetSection {
  id: string;
  heading: string;
  kind: "bullets" | "table" | "code" | "formula";
  bullets?: string[];
  table?: { headers: string[]; rows: string[][] };
  code?: { language: string; snippet: string };
  formula?: { label: string; expression: string; note?: string }[];
}

export interface Flashcard {
  id: string;
  front: string;
  back: string;
  learned: boolean;
  favorite: boolean;
}

export interface StudyPack {
  id: string;
  subjectId: string;
  title: string;
  topics: string[];
  notes: string;
  cheatSheet: CheatSheetSection[];
  flashcards: Flashcard[];
  resources: Resource[];
  favorite: boolean;
  updatedAt: string;
  progress: number;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  createdAt: string;
}

export interface ChatSession {
  id: string;
  title: string;
  studyPackId?: string;
  messages: ChatMessage[];
  updatedAt: string;
}

export interface ApiStatus {
  service: string;
  status: "operational" | "degraded" | "down";
  latencyMs: number;
}
