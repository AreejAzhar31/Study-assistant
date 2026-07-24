import { Link } from "react-router-dom";
import type { ReactNode } from "react";
import { BookOpenText, Quote } from "lucide-react";

export function AuthLayout({ title, subtitle, children }: { title: string; subtitle: string; children: ReactNode }) {
  return (
    <div className="grid min-h-screen lg:grid-cols-2">
      <div className="flex flex-col justify-center px-6 py-12 sm:px-12 lg:px-20">
        <div className="mx-auto w-full max-w-sm">
          <Link to="/" className="mb-10 flex items-center gap-2">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-ink-900 text-paper-50">
              <BookOpenText size={17} />
            </span>
            <span className="font-display text-lg font-semibold text-ink-900">Studio</span>
          </Link>
          <h1 className="font-display text-3xl font-semibold text-ink-900">{title}</h1>
          <p className="mt-2 text-sm text-ink-500">{subtitle}</p>
          <div className="mt-8">{children}</div>
        </div>
      </div>

      <div className="relative hidden overflow-hidden bg-ink-900 lg:block">
        <div className="absolute inset-0 rule-lines opacity-10" />
        <div className="relative flex h-full flex-col justify-between p-12 text-paper-50">
          <div />
          <div>
            <Quote className="mb-4 text-amber-400" size={28} />
            <p className="font-display text-2xl leading-snug">
              I used to rewrite the same notes three times before an exam. Now Studio turns my readings into a
              cheat sheet and flashcards while I'm still on the first pass.
            </p>
            <p className="mt-5 text-sm text-ink-300">Noor F. — Pre-med, studies Organic Chemistry</p>
          </div>
          <div className="flex gap-8 text-sm text-ink-300">
            <div>
              <p className="font-display text-2xl text-paper-50">40k+</p>
              <p>Study packs generated</p>
            </div>
            <div>
              <p className="font-display text-2xl text-paper-50">4.8/5</p>
              <p>Average rating</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
