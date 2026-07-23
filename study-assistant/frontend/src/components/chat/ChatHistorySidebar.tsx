import { MessageCircle, Plus } from "lucide-react";
import type { ChatSession } from "@/types";
import { cn, formatRelativeDate } from "@/lib/utils";

export function ChatHistorySidebar({
  sessions,
  activeId,
  onSelect,
  onNewChat,
}: {
  sessions: ChatSession[];
  activeId: string | null;
  onSelect: (id: string) => void;
  onNewChat: () => void;
}) {
  return (
    <div className="flex h-full w-72 shrink-0 flex-col border-r border-ink-100 bg-paper-50">
      <div className="p-4">
        <button
          onClick={onNewChat}
          className="flex w-full items-center justify-center gap-2 rounded-lg bg-ink-900 px-3 py-2.5 text-sm font-medium text-paper-50 hover:bg-ink-800"
        >
          <Plus size={16} /> New chat
        </button>
      </div>
      <div className="scrollbar-thin flex-1 space-y-1 overflow-y-auto px-2 pb-4">
        {sessions.map((s) => (
          <button
            key={s.id}
            onClick={() => onSelect(s.id)}
            className={cn(
              "flex w-full items-start gap-2.5 rounded-lg px-3 py-2.5 text-left text-sm transition-colors",
              activeId === s.id ? "bg-ink-100 text-ink-900" : "text-ink-600 hover:bg-ink-100/60"
            )}
          >
            <MessageCircle size={15} className="mt-0.5 shrink-0 text-ink-400" />
            <span className="min-w-0 flex-1">
              <span className="block truncate font-medium">{s.title}</span>
              <span className="text-xs text-ink-400">{formatRelativeDate(s.updatedAt)}</span>
            </span>
          </button>
        ))}
      </div>
    </div>
  );
}
