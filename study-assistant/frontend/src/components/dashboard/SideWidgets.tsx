import { Link } from "react-router-dom";
import { Star, MessageCircle } from "lucide-react";
import { Card } from "@/components/ui/Card";
import { useStudyPacks, useChatSessions } from "@/hooks/useStudyData";
import { formatRelativeDate } from "@/lib/utils";

export function FavoritesWidget() {
  const { data: packs } = useStudyPacks();
  const favorites = (packs || []).filter((p) => p.favorite).slice(0, 3);

  return (
    <Card className="p-5">
      <div className="mb-3 flex items-center justify-between">
        <h2 className="font-display text-lg font-semibold text-ink-900">Favorites</h2>
        <Link to="/favorites" className="text-sm font-medium text-teal-600 hover:text-teal-500">
          All
        </Link>
      </div>
      {favorites.length === 0 ? (
        <p className="text-sm text-ink-400">Star a study pack to pin it here.</p>
      ) : (
        <ul className="space-y-3">
          {favorites.map((p) => (
            <li key={p.id}>
              <Link to={`/study-pack/${p.id}`} className="flex items-center gap-2.5 text-sm text-ink-700 hover:text-ink-900">
                <Star size={14} className="shrink-0 fill-amber-400 text-amber-400" />
                <span className="truncate">{p.title}</span>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </Card>
  );
}

export function RecentChatsWidget() {
  const { data: chats } = useChatSessions();
  const recent = [...(chats || [])].sort((a, b) => +new Date(b.updatedAt) - +new Date(a.updatedAt)).slice(0, 3);

  return (
    <Card className="p-5">
      <div className="mb-3 flex items-center justify-between">
        <h2 className="font-display text-lg font-semibold text-ink-900">Recent chats</h2>
        <Link to="/chat" className="text-sm font-medium text-teal-600 hover:text-teal-500">
          Open chat
        </Link>
      </div>
      <ul className="space-y-3">
        {recent.map((c) => (
          <li key={c.id}>
            <Link to={`/chat?session=${c.id}`} className="flex items-start gap-2.5 text-sm text-ink-700 hover:text-ink-900">
              <MessageCircle size={14} className="mt-0.5 shrink-0 text-ink-400" />
              <span className="min-w-0 flex-1">
                <span className="block truncate">{c.title}</span>
                <span className="text-xs text-ink-400">{formatRelativeDate(c.updatedAt)}</span>
              </span>
            </Link>
          </li>
        ))}
      </ul>
    </Card>
  );
}
