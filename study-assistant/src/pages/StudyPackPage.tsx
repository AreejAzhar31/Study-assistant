import { useState } from "react";
import { useParams, Link } from "react-router-dom";
import { Star, ArrowLeft, MessageCircle } from "lucide-react";
import { useStudyPack, useSubjects, useToggleFavorite } from "@/hooks/useStudyData";
import { Skeleton } from "@/components/ui/Skeleton";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { ProgressBar } from "@/components/ui/ProgressBar";
import { NotesEditor } from "@/components/studypack/NotesEditor";
import { CheatSheetView } from "@/components/studypack/CheatSheetView";
import { ResourceList } from "@/components/studypack/ResourceList";
import { FlashcardDeck } from "@/components/flashcards/FlashcardDeck";
import { cn } from "@/lib/utils";

const tabs = ["Notes", "Cheat Sheet", "Flashcards", "Resources"] as const;
type Tab = (typeof tabs)[number];

export default function StudyPackPage() {
  const { id } = useParams();
  const { data: pack, isLoading } = useStudyPack(id);
  const { data: subjects } = useSubjects();
  const toggleFavorite = useToggleFavorite();
  const [activeTab, setActiveTab] = useState<Tab>("Notes");
  const [isFavorite, setIsFavorite] = useState<boolean | null>(null);

  if (isLoading) {
    return (
      <div className="mx-auto max-w-5xl space-y-4">
        <Skeleton className="h-8 w-64" />
        <Skeleton className="h-40 rounded-2xl" />
        <Skeleton className="h-64 rounded-2xl" />
      </div>
    );
  }

  if (!pack) {
    return (
      <div className="mx-auto max-w-lg py-20 text-center">
        <p className="font-display text-2xl text-ink-900">Study pack not found</p>
        <Link to="/dashboard" className="mt-3 inline-block text-sm font-medium text-teal-600 hover:underline">
          Back to dashboard
        </Link>
      </div>
    );
  }

  const subject = subjects?.find((s) => s.id === pack.subjectId);
  const favorite = isFavorite === null ? pack.favorite : isFavorite;

  const handleFavorite = () => {
    setIsFavorite(!favorite);
    toggleFavorite.mutate(pack.id);
  };

  return (
    <div className="mx-auto max-w-5xl">
      <Link to="/dashboard" className="mb-4 inline-flex items-center gap-1.5 text-sm font-medium text-ink-500 hover:text-ink-800">
        <ArrowLeft size={15} /> Back to dashboard
      </Link>

      <div className="mb-6 flex flex-col justify-between gap-4 sm:flex-row sm:items-start">
        <div>
          <Badge tone="teal">{subject?.emoji} {subject?.name}</Badge>
          <h1 className="mt-3 font-display text-3xl font-semibold text-ink-900">{pack.title}</h1>
          <div className="mt-3 flex flex-wrap gap-2">
            {pack.topics.map((t) => (
              <Badge key={t} tone="neutral">{t}</Badge>
            ))}
          </div>
        </div>
        <div className="flex shrink-0 gap-2">
          <Button variant={favorite ? "secondary" : "outline"} size="sm" onClick={handleFavorite} className="gap-1.5">
            <Star size={15} className={cn(favorite && "fill-ink-950")} /> {favorite ? "Favorited" : "Favorite"}
          </Button>
          <Link to={`/chat?pack=${pack.id}`}>
            <Button size="sm" className="gap-1.5">
              <MessageCircle size={15} /> Ask about this
            </Button>
          </Link>
        </div>
      </div>

      <div className="mb-6 max-w-sm">
        <div className="mb-1.5 flex justify-between text-sm">
          <span className="text-ink-500">Pack progress</span>
          <span className="font-semibold text-ink-900">{pack.progress}%</span>
        </div>
        <ProgressBar value={pack.progress} />
      </div>

      <div className="mb-6 flex gap-1 overflow-x-auto border-b border-ink-100">
        {tabs.map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={cn(
              "shrink-0 border-b-2 px-4 py-2.5 text-sm font-medium transition-colors",
              activeTab === tab ? "border-ink-900 text-ink-900" : "border-transparent text-ink-400 hover:text-ink-700"
            )}
          >
            {tab}
          </button>
        ))}
      </div>

      {activeTab === "Notes" && <NotesEditor studyPackId={pack.id} initialNotes={pack.notes} />}
      {activeTab === "Cheat Sheet" && <CheatSheetView sections={pack.cheatSheet} />}
      {activeTab === "Flashcards" && <FlashcardDeck cards={pack.flashcards} />}
      {activeTab === "Resources" && <ResourceList resources={pack.resources} />}
    </div>
  );
}
