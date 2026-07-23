import { Link } from "react-router-dom";
import { ChevronRight, MessageCircle } from "lucide-react";
import { useStudyPacks, useSubjects, useChatSessions } from "@/hooks/useStudyData";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Skeleton } from "@/components/ui/Skeleton";
import { formatRelativeDate } from "@/lib/utils";

export default function HistoryPage() {
  const { data: packs, isLoading: packsLoading } = useStudyPacks();
  const { data: subjects } = useSubjects();
  const { data: chats, isLoading: chatsLoading } = useChatSessions();

  const sortedPacks = [...(packs || [])].sort((a, b) => +new Date(b.updatedAt) - +new Date(a.updatedAt));
  const sortedChats = [...(chats || [])].sort((a, b) => +new Date(b.updatedAt) - +new Date(a.updatedAt));

  return (
    <div className="mx-auto max-w-5xl">
      <h1 className="font-display text-3xl font-semibold text-ink-900">History</h1>
      <p className="mt-1 text-ink-500">Everything you've studied and asked about, most recent first.</p>

      <div className="mt-8 grid gap-8 lg:grid-cols-2">
        <div>
          <h2 className="mb-3 font-display text-lg font-semibold text-ink-900">Study packs</h2>
          <div className="space-y-3">
            {packsLoading
              ? Array.from({ length: 3 }).map((_, i) => <Skeleton key={i} className="h-16 rounded-xl" />)
              : sortedPacks.map((pack) => {
                  const subject = subjects?.find((s) => s.id === pack.subjectId);
                  return (
                    <Link key={pack.id} to={`/study-pack/${pack.id}`}>
                      <Card className="flex items-center gap-3 p-3.5 card-shadow-hover transition-shadow">
                        <span className="text-lg">{subject?.emoji}</span>
                        <div className="min-w-0 flex-1">
                          <p className="truncate text-sm font-medium text-ink-900">{pack.title}</p>
                          <p className="text-xs text-ink-400">{formatRelativeDate(pack.updatedAt)}</p>
                        </div>
                        <ChevronRight size={16} className="text-ink-300" />
                      </Card>
                    </Link>
                  );
                })}
          </div>
        </div>

        <div>
          <h2 className="mb-3 font-display text-lg font-semibold text-ink-900">Chats</h2>
          <div className="space-y-3">
            {chatsLoading
              ? Array.from({ length: 3 }).map((_, i) => <Skeleton key={i} className="h-16 rounded-xl" />)
              : sortedChats.map((chat) => (
                  <Link key={chat.id} to={`/chat?session=${chat.id}`}>
                    <Card className="flex items-center gap-3 p-3.5 card-shadow-hover transition-shadow">
                      <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-ink-100 text-ink-600">
                        <MessageCircle size={15} />
                      </span>
                      <div className="min-w-0 flex-1">
                        <p className="truncate text-sm font-medium text-ink-900">{chat.title}</p>
                        <p className="text-xs text-ink-400">{formatRelativeDate(chat.updatedAt)} · {chat.messages.length} messages</p>
                      </div>
                      <Badge tone="neutral">Chat</Badge>
                    </Card>
                  </Link>
                ))}
          </div>
        </div>
      </div>
    </div>
  );
}
