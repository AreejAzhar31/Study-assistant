import { cn } from "@/lib/utils";

export function ProgressBar({ value, tone = "teal", className }: { value: number; tone?: "teal" | "amber" | "coral"; className?: string }) {
  const toneClass = { teal: "bg-teal-500", amber: "bg-amber-500", coral: "bg-coral-500" }[tone];
  return (
    <div className={cn("h-2 w-full overflow-hidden rounded-full bg-ink-100", className || "")}>
      <div
        className={cn("h-full rounded-full transition-all duration-500", toneClass)}
        style={{ width: `${Math.min(100, Math.max(0, value))}%` }}
      />
    </div>
  );
}
