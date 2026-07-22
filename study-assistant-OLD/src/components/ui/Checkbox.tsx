import { type InputHTMLAttributes, forwardRef, useId } from "react";
import { cn } from "@/lib/utils";

interface CheckboxProps extends InputHTMLAttributes<HTMLInputElement> {
  label: string;
  error?: string;
}

export const Checkbox = forwardRef<HTMLInputElement, CheckboxProps>(({ label, error, className, id, ...props }, ref) => {
  const autoId = useId();
  const inputId = id || autoId;
  return (
    <div>
      <label htmlFor={inputId} className="flex cursor-pointer items-start gap-2.5 text-sm text-ink-700">
        <input
          id={inputId}
          ref={ref}
          type="checkbox"
          className={cn("mt-0.5 h-4 w-4 rounded border-ink-300 text-teal-500 focus:ring-amber-400/60", className || "")}
          {...props}
        />
        <span>{label}</span>
      </label>
      {error && <p className="mt-1 text-xs font-medium text-coral-600">{error}</p>}
    </div>
  );
});
Checkbox.displayName = "Checkbox";
