const steps = [
  { label: "Drop in your material", body: "Paste a reading, upload lecture slides, or just name a topic you need to learn." },
  { label: "Get a full study pack", body: "Notes, a cheat sheet, and flashcards are organized under one subject, ready to review." },
  { label: "Study your way", body: "Flip through flashcards, skim the cheat sheet before class, or ask the chat to explain what's unclear." },
];

export function HowItWorks() {
  return (
    <section id="how-it-works" className="bg-ink-900 py-24 text-paper-50">
      <div className="mx-auto max-w-7xl px-6">
        <p className="text-sm font-semibold uppercase tracking-wide text-amber-400">How it works</p>
        <h2 className="mt-3 max-w-xl font-display text-4xl font-semibold">Three steps, start to review.</h2>

        <div className="mt-14 grid gap-10 md:grid-cols-3">
          {steps.map((step, i) => (
            <div key={step.label} className="relative border-t border-ink-700 pt-6">
              <span className="font-display text-sm text-amber-400">Step {i + 1}</span>
              <h3 className="mt-2 font-display text-2xl font-semibold">{step.label}</h3>
              <p className="mt-3 text-sm leading-relaxed text-ink-300">{step.body}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
