import { Link } from "react-router-dom";
import { Card } from "@/components/ui/Card";
import { ProgressBar } from "@/components/ui/ProgressBar";
import { Skeleton } from "@/components/ui/Skeleton";
import { useSubjects } from "@/hooks/useStudyData";

export function SubjectCards() {
  const { data: subjects, isLoading } = useSubjects();

  return (
    <div>
      <div className="mb-3 flex items-center justify-between">
        <h2 className="font-display text-xl font-semibold text-ink-900">Your subjects</h2>
        <Link to="/dashboard" className="text-sm font-medium text-teal-600 hover:text-teal-500">
          View all
        </Link>
      </div>
      <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-6">
        {isLoading
          ? Array.from({ length: 6 }).map((_, i) => <Skeleton key={i} className="h-32 rounded-2xl" />)
          : subjects?.map((s) => (
              <Card key={s.id} className="cursor-pointer p-4 card-shadow-hover transition-shadow">
                <span className="text-2xl">{s.emoji}</span>
                <p className="mt-2 line-clamp-2 font-display text-sm font-semibold text-ink-900">{s.name}</p>
                <p className="mt-0.5 text-xs text-ink-400">{s.packCount} packs</p>
                <ProgressBar value={s.progress} className="mt-3" />
              </Card>
            ))}
      </div>
    </div>
  );
}
