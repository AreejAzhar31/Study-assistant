import { FileText, Video, Link as LinkIcon, Globe } from "lucide-react";
import type { Resource } from "@/types";
import { Card } from "@/components/ui/Card";

const iconMap = { article: FileText, video: Video, pdf: FileText, site: Globe };

export function ResourceList({ resources }: { resources: Resource[] }) {
  if (resources.length === 0) return <p className="text-sm text-ink-400">No resources added yet.</p>;
  return (
    <div className="space-y-2.5">
      {resources.map((r) => {
        const Icon = iconMap[r.type] || LinkIcon;
        return (
          <Card key={r.id} className="flex items-center gap-3 p-3.5 card-shadow-hover transition-shadow">
            <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-ink-100 text-ink-700">
              <Icon size={16} />
            </span>
            <div className="min-w-0 flex-1">
              <p className="truncate text-sm font-medium text-ink-900">{r.title}</p>
              <p className="text-xs capitalize text-ink-400">{r.type}</p>
            </div>
            <a href={r.url} className="text-xs font-semibold text-teal-600 hover:text-teal-500">
              Open
            </a>
          </Card>
        );
      })}
    </div>
  );
}
