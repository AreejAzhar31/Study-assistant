import { Flame, BookMarked, Star } from "lucide-react";
import { Card } from "@/components/ui/Card";
import { Avatar } from "@/components/ui/Avatar";
import { Badge } from "@/components/ui/Badge";
import { useAuth } from "@/context/AuthContext";
import { useStudyPacks } from "@/hooks/useStudyData";

export default function ProfilePage() {
  const { user } = useAuth();
  const { data: packs } = useStudyPacks();
  const favoritesCount = (packs || []).filter((p) => p.favorite).length;

  return (
    <div className="mx-auto max-w-3xl">
      <Card className="p-6 sm:p-8">
        <div className="flex flex-col items-center gap-4 text-center sm:flex-row sm:text-left">
          <Avatar name={user?.name || "You"} color={user?.avatarColor} size="lg" />
          <div>
            <h1 className="font-display text-2xl font-semibold text-ink-900">{user?.name || "Your name"}</h1>
            <p className="text-sm text-ink-500">{user?.email}</p>
            <Badge tone="amber" className="mt-2">{user?.plan || "Free"} plan</Badge>
          </div>
        </div>

        <div className="mt-8 grid grid-cols-3 gap-4">
          <div className="rounded-xl bg-teal-100/60 p-4 text-center">
            <Flame className="mx-auto mb-1.5 text-teal-600" size={20} />
            <p className="font-display text-xl font-semibold text-ink-900">{user?.studyStreak ?? 0}</p>
            <p className="text-xs text-ink-500">day streak</p>
          </div>
          <div className="rounded-xl bg-amber-400/15 p-4 text-center">
            <BookMarked className="mx-auto mb-1.5 text-amber-600" size={20} />
            <p className="font-display text-xl font-semibold text-ink-900">{packs?.length ?? 0}</p>
            <p className="text-xs text-ink-500">study packs</p>
          </div>
          <div className="rounded-xl bg-coral-100/60 p-4 text-center">
            <Star className="mx-auto mb-1.5 text-coral-600" size={20} />
            <p className="font-display text-xl font-semibold text-ink-900">{favoritesCount}</p>
            <p className="text-xs text-ink-500">favorites</p>
          </div>
        </div>
      </Card>
    </div>
  );
}
