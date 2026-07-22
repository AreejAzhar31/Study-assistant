import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ChevronLeft, ChevronRight, Shuffle, Star, CheckCircle2 } from "lucide-react";
import type { Flashcard } from "@/types";
import { Button } from "@/components/ui/Button";
import { cn } from "@/lib/utils";

export function FlashcardDeck({ cards: initialCards }: { cards: Flashcard[] }) {
  const [cards, setCards] = useState(initialCards);
  const [index, setIndex] = useState(0);
  const [flipped, setFlipped] = useState(false);
  const [direction, setDirection] = useState(1);

  const card = cards[index];
  const learnedCount = cards.filter((c) => c.learned).length;

  const goTo = (newIndex: number, dir: number) => {
    setDirection(dir);
    setFlipped(false);
    setIndex((newIndex + cards.length) % cards.length);
  };

  const handleShuffle = () => {
    const shuffled = [...cards].sort(() => Math.random() - 0.5);
    setCards(shuffled);
    setIndex(0);
    setFlipped(false);
  };

  const toggleFavorite = () => {
    setCards((prev) => prev.map((c, i) => (i === index ? { ...c, favorite: !c.favorite } : c)));
  };

  const toggleLearned = () => {
    setCards((prev) => prev.map((c, i) => (i === index ? { ...c, learned: !c.learned } : c)));
  };

  if (!card) return null;

  return (
    <div className="mx-auto max-w-xl">
      <div className="mb-3 flex items-center justify-between text-sm text-ink-500">
        <span>
          Card {index + 1} of {cards.length}
        </span>
        <span>{learnedCount} learned</span>
      </div>

      <div className="relative h-72 [perspective:1200px] sm:h-80">
        <AnimatePresence initial={false} custom={direction} mode="wait">
          <motion.div
            key={card.id}
            custom={direction}
            initial={{ opacity: 0, x: direction * 40 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -direction * 40 }}
            transition={{ duration: 0.2 }}
            className="absolute inset-0 cursor-pointer [transform-style:preserve-3d]"
            onClick={() => setFlipped((f) => !f)}
          >
            <motion.div
              className="relative h-full w-full [transform-style:preserve-3d]"
              animate={{ rotateY: flipped ? 180 : 0 }}
              transition={{ duration: 0.45 }}
            >
              {/* Front */}
              <div className="absolute inset-0 flex flex-col items-center justify-center rounded-2xl border border-ink-100 bg-paper-50 p-8 text-center card-shadow [backface-visibility:hidden]">
                <span className="mb-3 text-xs font-semibold uppercase tracking-wide text-ink-400">Question</span>
                <p className="font-display text-xl font-semibold text-ink-900 sm:text-2xl">{card.front}</p>
                <span className="mt-6 text-xs text-ink-400">Tap to flip</span>
              </div>
              {/* Back */}
              <div className="absolute inset-0 flex flex-col items-center justify-center rounded-2xl border border-teal-200 bg-teal-100/60 p-8 text-center card-shadow [backface-visibility:hidden] [transform:rotateY(180deg)]">
                <span className="mb-3 text-xs font-semibold uppercase tracking-wide text-teal-600">Answer</span>
                <p className="font-display text-xl font-semibold text-ink-900 sm:text-2xl">{card.back}</p>
                <span className="mt-6 text-xs text-ink-500">Tap to flip back</span>
              </div>
            </motion.div>
          </motion.div>
        </AnimatePresence>
      </div>

      <div className="mt-5 flex items-center justify-center gap-3">
        <Button variant="outline" size="sm" onClick={() => goTo(index - 1, -1)} aria-label="Previous card">
          <ChevronLeft size={16} />
        </Button>
        <Button
          variant={card.favorite ? "secondary" : "outline"}
          size="sm"
          onClick={toggleFavorite}
          className="gap-1.5"
        >
          <Star size={15} className={cn(card.favorite && "fill-ink-950")} /> Favorite
        </Button>
        <Button
          variant={card.learned ? "primary" : "outline"}
          size="sm"
          onClick={toggleLearned}
          className="gap-1.5"
        >
          <CheckCircle2 size={15} /> {card.learned ? "Learned" : "Mark learned"}
        </Button>
        <Button variant="outline" size="sm" onClick={handleShuffle} aria-label="Shuffle deck">
          <Shuffle size={16} />
        </Button>
        <Button variant="outline" size="sm" onClick={() => goTo(index + 1, 1)} aria-label="Next card">
          <ChevronRight size={16} />
        </Button>
      </div>
    </div>
  );
}
