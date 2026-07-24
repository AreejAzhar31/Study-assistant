import { Link } from "react-router-dom";
import { Star, ChevronRight } from "lucide-react";
import { Card } from "@/components/ui/Card";
import { ProgressBar } from "@/components/ui/ProgressBar";
import { Skeleton } from "@/components/ui/Skeleton";
import { Badge } from "@/components/ui/Badge";
import { useStudyPacks, useSubjects } from "@/hooks/useStudyData";
import { formatRelativeDate } from "@/lib/utils";

export function RecentStudyPacks() {
  const { data: packs, isLoading } = useStudyPacks();
  const { data: subjects } = useSubjects();

  const recent = [...(packs || [])].sort((a, b) => +new Date(b.updatedAt) - +new Date(a.updatedAt)).slice(0, 4);

  return (
    <div>
      <div className="mb-3 flex items-center justify-between">
        <h2 className="font-display text-xl font-semibold text-ink-900">Recent study packs</h2>
        <Link to="/history" className="text-sm font-medium text-teal-600 hover:text-teal-500">
          See history
        </Link>
      </div>
      <div className="space-y-3">
        {isLoading
          ? Array.from({ length: 3 }).map((_, i) => <Skeleton key={i} className="h-20 rounded-2xl" />)
          : recent.map((pack) => {
              const subject = subjects?.find((s) => s.id === pack.subjectId);
              return (
                <Link key={pack.id} to={`/study-pack/${pack.id}`}>
                  <Card className="flex items-center gap-4 p-4 card-shadow-hover transition-shadow">
                    <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-ink-100 text-xl">
                      {subject?.emoji || "📘"}
                    </span>
                    <div className="min-w-0 flex-1">
                      <div className="flex items-center gap-2">
                        <p className="truncate font-display text-base font-semibold text-ink-900">{pack.title}</p>
                        {pack.favorite && <Star size={14} className="shrink-0 fill-amber-400 text-amber-400" />}
                      </div>
                      <div className="mt-1 flex items-center gap-2">
                        <Badge tone="neutral">{subject?.name}</Badge>
                        <span className="text-xs text-ink-400">Updated {formatRelativeDate(pack.updatedAt)}</span>
                      </div>
                    </div>
                    <div className="hidden w-28 shrink-0 sm:block">
                      <ProgressBar value={pack.progress} />
                      <p className="mt-1 text-right text-xs text-ink-400">{pack.progress}%</p>
                    </div>
                    <ChevronRight size={18} className="shrink-0 text-ink-300" />
                  </Card>
                </Link>
              );
            })}
      </div>
    </div>
  );
}
