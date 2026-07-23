import { initials, cn } from "@/lib/utils";

const colorMap: Record<string, string> = {
  amber: "bg-amber-400 text-ink-950",
  teal: "bg-teal-500 text-white",
  coral: "bg-coral-500 text-white",
  ink: "bg-ink-900 text-white",
};

export function Avatar({ name, color = "amber", size = "md" }: { name: string; color?: string; size?: "sm" | "md" | "lg" }) {
  const sizeClasses = { sm: "h-8 w-8 text-xs", md: "h-10 w-10 text-sm", lg: "h-14 w-14 text-base" }[size];
  return (
    <div className={cn("flex shrink-0 items-center justify-center rounded-full font-display font-semibold", sizeClasses, colorMap[color] || colorMap.amber)}>
      {initials(name)}
    </div>
  );
}
