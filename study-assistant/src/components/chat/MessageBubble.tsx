import { motion } from "framer-motion";
import type { ChatMessage } from "@/types";
import { cn } from "@/lib/utils";
import { Sparkles } from "lucide-react";

export function MessageBubble({ message }: { message: ChatMessage }) {
  const isUser = message.role === "user";
  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className={cn("flex items-start gap-2.5", isUser && "flex-row-reverse")}
    >
      {!isUser && (
        <span className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-amber-400/25 text-amber-600">
          <Sparkles size={13} />
        </span>
      )}
      <div
        className={cn(
          "max-w-[75%] rounded-2xl px-4 py-2.5 text-sm leading-relaxed",
          isUser ? "rounded-tr-sm bg-ink-900 text-paper-50" : "rounded-tl-sm bg-paper-50 border border-ink-100 text-ink-800"
        )}
      >
        {message.content}
      </div>
    </motion.div>
  );
}

export function TypingIndicator() {
  return (
    <div className="flex items-center gap-2.5">
      <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-amber-400/25 text-amber-600">
        <Sparkles size={13} />
      </span>
      <div className="flex items-center gap-1 rounded-2xl rounded-tl-sm border border-ink-100 bg-paper-50 px-4 py-3">
        {[0, 1, 2].map((i) => (
          <motion.span
            key={i}
            className="h-1.5 w-1.5 rounded-full bg-ink-300"
            animate={{ opacity: [0.3, 1, 0.3] }}
            transition={{ duration: 1, repeat: Infinity, delay: i * 0.15 }}
          />
        ))}
      </div>
    </div>
  );
}
