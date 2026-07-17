import { Card } from "@/components/ui/Card";
import { ProgressBar } from "@/components/ui/ProgressBar";
import { useStudyPacks } from "@/hooks/useStudyData";
import { Flame, BookMarked, CheckCircle2 } from "lucide-react";

export function ProgressOverview() {
  const { data: packs } = useStudyPacks();
  const total = packs?.length || 0;
  const avgProgress = total ? Math.round(packs!.reduce((sum, p) => sum + p.progress, 0) / total) : 0;
  const learnedCards = packs?.reduce((sum, p) => sum + p.flashcards.filter((f) => f.learned).length, 0) || 0;
  const totalCards = packs?.reduce((sum, p) => sum + p.flashcards.length, 0) || 0;

  return (
    <Card className="p-5">
      <h2 className="font-display text-xl font-semibold text-ink-900">Progress overview</h2>

      <div className="mt-4">
        <div className="mb-1.5 flex items-center justify-between text-sm">
          <span className="text-ink-600">Overall completion</span>
          <span className="font-semibold text-ink-900">{avgProgress}%</span>
        </div>
        <ProgressBar value={avgProgress} tone="amber" />
      </div>

      <div className="mt-5 grid grid-cols-3 gap-3">
        <div className="rounded-xl bg-teal-100/60 p-3 text-center">
          <Flame className="mx-auto mb-1 text-teal-600" size={18} />
          <p className="font-display text-lg font-semibold text-ink-900">12</p>
          <p className="text-[11px] text-ink-500">day streak</p>
        </div>
        <div className="rounded-xl bg-amber-400/15 p-3 text-center">
          <BookMarked className="mx-auto mb-1 text-amber-600" size={18} />
          <p className="font-display text-lg font-semibold text-ink-900">{total}</p>
          <p className="text-[11px] text-ink-500">study packs</p>
        </div>
        <div className="rounded-xl bg-coral-100/60 p-3 text-center">
          <CheckCircle2 className="mx-auto mb-1 text-coral-600" size={18} />
          <p className="font-display text-lg font-semibold text-ink-900">
            {learnedCards}/{totalCards}
          </p>
          <p className="text-[11px] text-ink-500">cards learned</p>
        </div>
      </div>
    </Card>
  );
}
