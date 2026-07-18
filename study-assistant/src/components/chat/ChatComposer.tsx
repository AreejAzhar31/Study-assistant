import { useState, type FormEvent } from "react";
import { Send } from "lucide-react";

export function SuggestedPrompts({ prompts, onSelect }: { prompts: string[]; onSelect: (p: string) => void }) {
  return (
    <div className="flex flex-wrap gap-2">
      {prompts.map((p) => (
        <button
          key={p}
          onClick={() => onSelect(p)}
          className="rounded-full border border-ink-100 bg-paper-50 px-3.5 py-1.5 text-xs font-medium text-ink-700 transition-colors hover:border-ink-300 hover:bg-ink-100/60"
        >
          {p}
        </button>
      ))}
    </div>
  );
}

export function ChatInput({ onSend, disabled }: { onSend: (text: string) => void; disabled?: boolean }) {
  const [value, setValue] = useState("");

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (!value.trim()) return;
    onSend(value.trim());
    setValue("");
  };

  return (
    <form onSubmit={handleSubmit} className="flex items-end gap-2 border-t border-ink-100 bg-paper-100 p-4">
      <textarea
        value={value}
        onChange={(e) => setValue(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            handleSubmit(e);
          }
        }}
        placeholder="Ask about this study pack…"
        rows={1}
        className="max-h-32 flex-1 resize-none rounded-xl border border-ink-100 bg-paper-50 px-4 py-3 text-sm placeholder:text-ink-300 focus:outline-none focus:ring-2 focus:ring-amber-400/60"
      />
      <button
        type="submit"
        disabled={disabled || !value.trim()}
        className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-ink-900 text-paper-50 transition-colors hover:bg-ink-800 disabled:opacity-40"
        aria-label="Send message"
      >
        <Send size={17} />
      </button>
    </form>
  );
}
