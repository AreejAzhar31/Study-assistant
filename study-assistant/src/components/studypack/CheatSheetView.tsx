import type { CheatSheetSection } from "@/types";
import { Card } from "@/components/ui/Card";

export function CheatSheetView({ sections }: { sections: CheatSheetSection[] }) {
  return (
    <div className="grid gap-4 sm:grid-cols-2">
      {sections.map((s) => (
        <Card key={s.id} className="p-5">
          <h3 className="mb-3 font-display text-base font-semibold text-ink-900">{s.heading}</h3>

          {s.kind === "bullets" && s.bullets && (
            <ul className="space-y-2">
              {s.bullets.map((b, i) => (
                <li key={i} className="flex gap-2 text-sm text-ink-700">
                  <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-amber-500" />
                  {b}
                </li>
              ))}
            </ul>
          )}

          {s.kind === "table" && s.table && (
            <div className="overflow-x-auto">
              <table className="w-full border-collapse text-left text-sm">
                <thead>
                  <tr>
                    {s.table.headers.map((h) => (
                      <th key={h} className="border-b border-ink-100 pb-2 pr-3 font-semibold text-ink-800">
                        {h}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {s.table.rows.map((row, ri) => (
                    <tr key={ri}>
                      {row.map((cell, ci) => (
                        <td key={ci} className="border-b border-ink-100/70 py-2 pr-3 text-ink-700">
                          {cell}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {s.kind === "code" && s.code && (
            <pre className="scrollbar-thin overflow-x-auto rounded-xl bg-ink-950 p-4 text-xs leading-relaxed text-paper-100">
              <code className="font-mono">{s.code.snippet}</code>
            </pre>
          )}

          {s.kind === "formula" && s.formula && (
            <div className="space-y-2.5">
              {s.formula.map((f, i) => (
                <div key={i} className="rounded-lg bg-ink-100/50 px-3 py-2">
                  <p className="text-xs font-medium text-ink-500">{f.label}</p>
                  <p className="font-mono text-sm font-semibold text-ink-900">{f.expression}</p>
                  {f.note && <p className="mt-0.5 text-xs text-ink-500">{f.note}</p>}
                </div>
              ))}
            </div>
          )}
        </Card>
      ))}
    </div>
  );
}
