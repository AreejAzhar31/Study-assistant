import { mockDelay } from "./apiClient";
import { chatSessions } from "@/mock/chats";
import type { ApiStatus, ChatSession } from "@/types";

/** PLACEHOLDER — replace with: return apiClient.get('/chats') */
export async function getChatSessions(): Promise<ChatSession[]> {
  await mockDelay(400);
  return chatSessions;
}

/** PLACEHOLDER — replace with: return apiClient.get(`/chats/${id}`) */
export async function getChatSessionById(id: string): Promise<ChatSession | undefined> {
  await mockDelay(300);
  return chatSessions.find((c) => c.id === id);
}

/**
 * PLACEHOLDER — this UI-only module never calls an AI model. It exists purely
 * so the chat interface has a function to call while the backend/AI service
 * is being built. Replace with a streaming request to the AI backend.
 */
export async function sendMessage(sessionId: string, content: string): Promise<{ id: string; content: string }> {
  await mockDelay(900);
  return {
    id: `msg-${Date.now()}`,
    content: `This is a placeholder reply. Once connected, your message — "${content.slice(0, 40)}${content.length > 40 ? "…" : ""}" — will be answered by the AI backend for chat "${sessionId}".`,
  };
}

const MOCK_STATUS: ApiStatus[] = [
  { service: "Auth API", status: "operational", latencyMs: 84 },
  { service: "Study Pack API", status: "operational", latencyMs: 121 },
  { service: "AI Chat Service", status: "operational", latencyMs: 340 },
  { service: "Flashcard Sync", status: "degraded", latencyMs: 610 },
];

/** PLACEHOLDER — replace with: return apiClient.get('/status') */
export async function getApiStatus(): Promise<ApiStatus[]> {
  await mockDelay(400);
  return MOCK_STATUS;
}
