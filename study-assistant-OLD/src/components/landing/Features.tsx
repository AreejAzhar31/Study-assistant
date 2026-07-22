import { NotebookPen, Layers, MessageSquareText, Search } from "lucide-react";

const features = [
  {
    icon: NotebookPen,
    title: "Notes that write themselves",
    body: "Feed in a reading or lecture and get clean, structured notes organized by topic — editable whenever you want to add your own thinking.",
    tone: "amber",
  },
  {
    icon: Layers,
    title: "Flashcards with a flip",
    body: "Every study pack comes with a flashcard deck you can shuffle, favorite, and mark learned as you go — no manual card-making required.",
    tone: "teal",
  },
  {
    icon: MessageSquareText,
    title: "Ask, don't just reread",
    body: "Chat with your study pack directly. Ask for a simpler explanation, a real-world example, or a quiz on what you just read.",
    tone: "coral",
  },
  {
    icon: Search,
    title: "Everything, searchable",
    body: "Every subject, pack, and past chat lives in one dashboard, so review before an exam takes minutes, not an evening.",
    tone: "ink",
  },
];

const toneClasses: Record<string, string> = {
  amber: "bg-amber-400/20 text-amber-600",
  teal: "bg-teal-100 text-teal-600",
  coral: "bg-coral-100 text-coral-600",
  ink: "bg-ink-100 text-ink-700",
};

export function Features() {
  return (
    <section id="features" className="mx-auto max-w-7xl px-6 py-24">
      <div className="max-w-2xl">
        <p className="text-sm font-semibold uppercase tracking-wide text-teal-600">Why Studio</p>
        <h2 className="mt-3 font-display text-4xl font-semibold text-ink-900">
          Everything that used to take a Sunday, done before dinner.
        </h2>
      </div>

      <div className="mt-12 grid gap-6 sm:grid-cols-2">
        {features.map((f) => (
          <div key={f.title} className="rounded-2xl border border-ink-100 bg-paper-50 p-6 card-shadow card-shadow-hover transition-shadow">
            <span className={`flex h-11 w-11 items-center justify-center rounded-xl ${toneClasses[f.tone]}`}>
              <f.icon size={20} />
            </span>
            <h3 className="mt-4 font-display text-xl font-semibold text-ink-900">{f.title}</h3>
            <p className="mt-2 text-sm leading-relaxed text-ink-600">{f.body}</p>
          </div>
        ))}
      </div>
    </section>
  );
}
