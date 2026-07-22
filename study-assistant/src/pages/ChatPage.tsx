import { useState, useEffect, useRef } from "react";
import { useSearchParams } from "react-router-dom";
import { MessageCircle, AlertCircle } from "lucide-react";
import { ChatHistorySidebar } from "@/components/chat/ChatHistorySidebar";
import { MessageBubble, TypingIndicator } from "@/components/chat/MessageBubble";
import { SuggestedPrompts, ChatInput } from "@/components/chat/ChatComposer";
import { useChatSessions } from "@/hooks/useStudyData";
import { suggestedPrompts } from "@/mock/chats";
import * as chatService from "@/services/chatService";
import type { ChatMessage } from "@/types";

export default function ChatPage() {
  const { data: sessions, isLoading, refetch } = useChatSessions();
  const [searchParams] = useSearchParams();
  const [activeId, setActiveId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isTyping, setIsTyping] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const scrollRef = useRef<HTMLDivElement>(null);

  const studyPackIdParam = searchParams.get("pack") || undefined;

  useEffect(() => {
    if (!sessions) return;
    const requested = searchParams.get("session");
    if (requested && sessions.find((s) => s.id === requested)) {
      setActiveId(requested);
      setMessages(sessions.find((s) => s.id === requested)?.messages || []);
    } else if (sessions.length > 0 && !studyPackIdParam) {
      setActiveId(sessions[0].id);
      setMessages(sessions[0].messages);
    } else {
      setActiveId(null);
      setMessages([]);
    }
  }, [sessions, searchParams, studyPackIdParam]);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, isTyping]);

  const handleSelect = (id: string) => {
    setActiveId(id);
    setMessages(sessions?.find((s) => s.id === id)?.messages || []);
  };

  const handleNewChat = () => {
    setActiveId(null);
    setMessages([]);
  };

  const handleSend = async (text: string) => {
    setError(null);
    const userMessage: ChatMessage = { id: `local-${Date.now()}`, role: "user", content: text, createdAt: new Date().toISOString() };
    setMessages((prev) => [...prev, userMessage]);
    setIsTyping(true);
    try {
      const reply = await chatService.sendMessage(activeId ?? undefined, text, activeId ? undefined : studyPackIdParam);
      setActiveId(reply.sessionId);
      setMessages((prev) => [...prev, { id: reply.id, role: "assistant", content: reply.content, createdAt: new Date().toISOString() }]);
      refetch();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong.");
      setMessages((prev) => prev.slice(0, -1)); // roll back the optimistic user message
    } finally {
      setIsTyping(false);
    }
  };

  return (
    <div className="-m-4 flex h-[calc(100vh-65px)] sm:-m-6">
      {!isLoading && sessions && (
        <div className="hidden lg:block">
          <ChatHistorySidebar sessions={sessions} activeId={activeId} onSelect={handleSelect} onNewChat={handleNewChat} />
        </div>
      )}

      <div className="flex min-w-0 flex-1 flex-col">
        <div ref={scrollRef} className="scrollbar-thin flex-1 space-y-4 overflow-y-auto p-4 sm:p-6">
          {messages.length === 0 ? (
            <div className="flex h-full flex-col items-center justify-center text-center">
              <span className="mb-3 flex h-12 w-12 items-center justify-center rounded-full bg-amber-400/20 text-amber-600">
                <MessageCircle size={22} />
              </span>
              <p className="font-display text-xl font-semibold text-ink-900">What do you want to review?</p>
              <p className="mt-1 max-w-sm text-sm text-ink-500">Ask about any study pack, or try one of these:</p>
              <div className="mt-4 max-w-md">
                <SuggestedPrompts prompts={suggestedPrompts} onSelect={handleSend} />
              </div>
            </div>
          ) : (
            <>
              {messages.map((m) => (
                <MessageBubble key={m.id} message={m} />
              ))}
              {isTyping && <TypingIndicator />}
            </>
          )}
        </div>

        {error && (
          <div className="mx-4 mb-2 flex items-center gap-2 rounded-lg bg-coral-100 px-3 py-2 text-sm text-coral-600 sm:mx-6">
            <AlertCircle size={14} /> {error}
          </div>
        )}

        {messages.length > 0 && (
          <div className="border-t border-ink-100 px-4 pt-3 sm:px-6">
            <SuggestedPrompts prompts={suggestedPrompts.slice(0, 3)} onSelect={handleSend} />
          </div>
        )}
        <ChatInput onSend={handleSend} disabled={isTyping} />
      </div>
    </div>
  );
}
