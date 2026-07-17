import { Link } from "react-router-dom";
import { Star } from "lucide-react";
import { useStudyPacks, useSubjects } from "@/hooks/useStudyData";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Skeleton } from "@/components/ui/Skeleton";
import { ProgressBar } from "@/components/ui/ProgressBar";

export default function FavoritesPage() {
  const { data: packs, isLoading } = useStudyPacks();
  const { data: subjects } = useSubjects();
  const favorites = (packs || []).filter((p) => p.favorite);

  return (
    <div className="mx-auto max-w-5xl">
      <h1 className="font-display text-3xl font-semibold text-ink-900">Favorites</h1>
      <p className="mt-1 text-ink-500">Study packs you've starred for quick access.</p>

      <div className="mt-8 grid gap-4 sm:grid-cols-2">
        {isLoading
          ? Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-32 rounded-2xl" />)
          : favorites.map((pack) => {
              const subject = subjects?.find((s) => s.id === pack.subjectId);
              return (
                <Link key={pack.id} to={`/study-pack/${pack.id}`}>
                  <Card className="p-5 card-shadow-hover transition-shadow">
                    <div className="flex items-center justify-between">
                      <Badge tone="teal">{subject?.emoji} {subject?.name}</Badge>
                      <Star size={16} className="fill-amber-400 text-amber-400" />
                    </div>
                    <p className="mt-3 font-display text-lg font-semibold text-ink-900">{pack.title}</p>
                    <ProgressBar value={pack.progress} className="mt-3" />
                  </Card>
                </Link>
              );
            })}
      </div>

      {!isLoading && favorites.length === 0 && (
        <div className="mt-16 text-center text-ink-400">
          <p>No favorites yet. Star a study pack to see it here.</p>
        </div>
      )}
    </div>
  );
}
