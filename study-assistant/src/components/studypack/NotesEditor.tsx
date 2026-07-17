import { useState } from "react";
import { RotateCcw, Save, X, Sparkles } from "lucide-react";
import { Textarea } from "@/components/ui/Textarea";
import { Button } from "@/components/ui/Button";
import * as studyPackService from "@/services/studyPackService";

export function NotesEditor({ studyPackId, initialNotes }: { studyPackId: string; initialNotes: string }) {
  const [notes, setNotes] = useState(initialNotes);
  const [draft, setDraft] = useState(initialNotes);
  const [isEditing, setIsEditing] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [isRegenerating, setIsRegenerating] = useState(false);

  const dirty = draft !== notes;

  const handleSave = async () => {
    setIsSaving(true);
    const result = await studyPackService.saveNotes(studyPackId, draft);
    setNotes(result.notes);
    setIsSaving(false);
    setIsEditing(false);
  };

  const handleCancel = () => {
    setDraft(notes);
    setIsEditing(false);
  };

  const handleRegenerate = async () => {
    // Placeholder only — no AI logic. Backend will replace this call.
    setIsRegenerating(true);
    const result = await studyPackService.regenerateNotes(studyPackId);
    setDraft(result.notes);
    setIsRegenerating(false);
    setIsEditing(true);
  };

  return (
    <div className="rounded-2xl border border-ink-100 bg-paper-50 p-5 card-shadow">
      <div className="mb-3 flex items-center justify-between">
        <h3 className="font-display text-lg font-semibold text-ink-900">Notes</h3>
        <Button variant="ghost" size="sm" onClick={handleRegenerate} isLoading={isRegenerating} className="gap-1.5">
          <Sparkles size={14} /> Regenerate
        </Button>
      </div>

      {isEditing ? (
        <Textarea value={draft} onChange={(e) => setDraft(e.target.value)} rows={12} className="font-body" />
      ) : (
        <div className="cursor-text whitespace-pre-line text-sm leading-relaxed text-ink-700" onClick={() => setIsEditing(true)}>
          {draft}
        </div>
      )}

      {(isEditing || dirty) && (
        <div className="mt-4 flex justify-end gap-2">
          <Button variant="outline" size="sm" onClick={handleCancel} className="gap-1.5">
            <X size={14} /> Cancel
          </Button>
          <Button size="sm" onClick={handleSave} isLoading={isSaving} className="gap-1.5">
            <Save size={14} /> Save
          </Button>
        </div>
      )}
      {!isEditing && !dirty && (
        <button className="mt-3 flex items-center gap-1.5 text-xs font-medium text-ink-400 hover:text-ink-600" onClick={() => setIsEditing(true)}>
          <RotateCcw size={12} /> Click notes to edit
        </button>
      )}
    </div>
  );
}
