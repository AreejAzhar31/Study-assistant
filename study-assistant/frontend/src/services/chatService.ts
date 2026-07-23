import { aiClient, apiClient, extractErrorMessage } from "./apiClient";
import type { ApiStatus, ChatMessage, ChatSession } from "@/types";

interface BackendChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  created_at: string;
}

interface BackendChatSession {
  id: string;
  study_pack_id: string | null;
  title: string;
  memory: Record<string, unknown>;
  updated_at: string;
  messages: BackendChatMessage[];
}

function mapMessage(m: BackendChatMessage): ChatMessage {
  return { id: m.id, role: m.role, content: m.content, createdAt: m.created_at };
}

function mapSession(s: BackendChatSession): ChatSession {
  return {
    id: s.id,
    title: s.title,
    studyPackId: s.study_pack_id ?? undefined,
    messages: s.messages.map(mapMessage),
    updatedAt: s.updated_at,
  };
}

export async function getChatSessions(): Promise<ChatSession[]> {
  const { data } = await apiClient.get<BackendChatSession[]>("/chat-sessions", { params: { limit: 100 } });
  return data.map(mapSession);
}

export async function getChatSessionById(id: string): Promise<ChatSession | undefined> {
  try {
    const { data } = await apiClient.get<BackendChatSession>(`/chat-sessions/${id}`);
    return mapSession(data);
  } catch {
    return undefined;
  }
}

/**
 * Sends a message to the AI service's grounded chatbot. The AI service
 * persists both the user message and the assistant reply back to the
 * backend itself, so no separate save call is needed here.
 */
export async function sendMessage(
  sessionId: string | undefined,
  content: string,
  studyPackId?: string
): Promise<{ id: string; content: string; sessionId: string }> {
  try {
    const { data } = await aiClient.post("/ai/chat", {
      session_id: sessionId,
      study_pack_id: studyPackId,
      message: content,
    });
    return { id: `msg-${Date.now()}`, content: data.reply, sessionId: data.session_id };
  } catch (error) {
    throw new Error(extractErrorMessage(error, "The chatbot couldn't respond right now."));
  }
}

export async function getApiStatus(): Promise<ApiStatus[]> {
  const checks: Array<{ service: string; url: string }> = [
    { service: "Backend API", url: `${apiClient.defaults.baseURL}/../health` },
    { service: "AI Agent Service", url: `${aiClient.defaults.baseURL}/../health` },
  ];

  const results = await Promise.all(
    checks.map(async ({ service, url }) => {
      const start = performance.now();
      try {
        await fetch(url);
        return { service, status: "operational" as const, latencyMs: Math.round(performance.now() - start) };
      } catch {
        return { service, status: "down" as const, latencyMs: 0 };
      }
    })
  );
  return results;
}
