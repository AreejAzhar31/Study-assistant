import { motion } from "framer-motion";
import { ArrowRight, Sparkles } from "lucide-react";
import { Link } from "react-router-dom";
import { Button } from "@/components/ui/Button";

export function Hero() {
  return (
    <section className="relative overflow-hidden">
      <div className="absolute inset-0 rule-lines opacity-60" />
      <div className="relative mx-auto max-w-7xl px-6 pb-20 pt-20 sm:pt-28 lg:flex lg:items-center lg:gap-12 lg:pb-28">
        <div className="lg:w-1/2">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-amber-400/25 px-3 py-1 text-xs font-semibold text-amber-600">
            <Sparkles size={13} /> Built from your own material
          </span>
          <h1 className="mt-5 font-display text-5xl font-semibold leading-[1.08] text-ink-900 sm:text-6xl">
            Turn any reading list into a <span className="highlight-mark">study pack</span> you'll actually use.
          </h1>
          <p className="mt-6 max-w-lg text-lg text-ink-600">
            Notes, a cheat sheet, and flashcards — organized by subject, generated from what you're already
            studying, and ready before your next class.
          </p>
          <div className="mt-8 flex flex-wrap items-center gap-4">
            <Link to="/register">
              <Button size="lg" variant="secondary" className="gap-2">
                Start studying free <ArrowRight size={17} />
              </Button>
            </Link>
            <a href="#how-it-works">
              <Button size="lg" variant="outline">
                See how it works
              </Button>
            </a>
          </div>
          <p className="mt-5 text-sm text-ink-400">No credit card required · Free plan included</p>
        </div>

        <motion.div
          className="mt-16 lg:mt-0 lg:w-1/2"
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.15 }}
        >
          <div className="dog-ear rounded-2xl border border-ink-100 bg-paper-50 p-5 card-shadow">
            <div className="flex items-center justify-between border-b border-ink-100 pb-3">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-teal-600">Organic Chemistry</p>
                <p className="font-display text-lg font-semibold text-ink-900">SN1 vs SN2 Reactions</p>
              </div>
              <span className="rounded-full bg-teal-100 px-2.5 py-1 text-xs font-semibold text-teal-600">55%</span>
            </div>
            <div className="mt-4 space-y-3">
              <div className="rounded-xl bg-ink-100/50 p-3">
                <p className="text-xs font-semibold text-ink-500">FLASHCARD 3 / 8</p>
                <p className="mt-1.5 font-display text-base text-ink-900">Which mechanism causes inversion of configuration?</p>
              </div>
              <div className="flex gap-2">
                <div className="flex-1 rounded-lg bg-amber-400/20 px-3 py-2 text-center text-xs font-semibold text-amber-600">Cheat Sheet</div>
                <div className="flex-1 rounded-lg bg-ink-100 px-3 py-2 text-center text-xs font-semibold text-ink-700">Notes</div>
                <div className="flex-1 rounded-lg bg-ink-100 px-3 py-2 text-center text-xs font-semibold text-ink-700">Resources</div>
              </div>
            </div>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
