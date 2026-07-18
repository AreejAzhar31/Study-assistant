import { useState, useEffect, useRef } from "react";
import { useSearchParams } from "react-router-dom";
import { MessageCircle } from "lucide-react";
import { ChatHistorySidebar } from "@/components/chat/ChatHistorySidebar";
import { MessageBubble, TypingIndicator } from "@/components/chat/MessageBubble";
import { SuggestedPrompts, ChatInput } from "@/components/chat/ChatComposer";
import { useChatSessions } from "@/hooks/useStudyData";
import { suggestedPrompts } from "@/mock/chats";
import * as chatService from "@/services/chatService";
import type { ChatMessage } from "@/types";

export default function ChatPage() {
  const { data: sessions, isLoading } = useChatSessions();
  const [searchParams] = useSearchParams();
  const [activeId, setActiveId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isTyping, setIsTyping] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!sessions || sessions.length === 0) return;
    const requested = searchParams.get("session");
    const initial = requested && sessions.find((s) => s.id === requested) ? requested : sessions[0].id;
    setActiveId(initial);
    setMessages(sessions.find((s) => s.id === initial)?.messages || []);
  }, [sessions, searchParams]);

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
    const userMessage: ChatMessage = { id: `local-${Date.now()}`, role: "user", content: text, createdAt: new Date().toISOString() };
    setMessages((prev) => [...prev, userMessage]);
    setIsTyping(true);
    const reply = await chatService.sendMessage(activeId || "new", text);
    setIsTyping(false);
    setMessages((prev) => [...prev, { id: reply.id, role: "assistant", content: reply.content, createdAt: new Date().toISOString() }]);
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
