import type { ReactNode } from "react";
import { cn } from "@/lib/utils";

type Tone = "ink" | "amber" | "teal" | "coral" | "neutral";

const toneClasses: Record<Tone, string> = {
  ink: "bg-ink-100 text-ink-800",
  amber: "bg-amber-400/25 text-amber-600",
  teal: "bg-teal-100 text-teal-600",
  coral: "bg-coral-100 text-coral-600",
  neutral: "bg-paper-200 text-ink-700",
};

export function Badge({ tone = "neutral", children, className }: { tone?: Tone; children: ReactNode; className?: string }) {
  return (
    <span className={cn("inline-flex items-center rounded-full px-2.5 py-1 text-xs font-semibold tracking-wide", toneClasses[tone], className || "")}>
      {children}
    </span>
  );
}
