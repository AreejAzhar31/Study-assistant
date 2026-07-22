import { useState } from "react";
import { RotateCcw, Save, X, Sparkles, AlertCircle } from "lucide-react";
import { Textarea } from "@/components/ui/Textarea";
import { Button } from "@/components/ui/Button";
import * as studyPackService from "@/services/studyPackService";
import * as aiService from "@/services/aiService";

export function NotesEditor({ studyPackId, initialNotes }: { studyPackId: string; initialNotes: string }) {
  const [notes, setNotes] = useState(initialNotes);
  const [draft, setDraft] = useState(initialNotes);
  const [isEditing, setIsEditing] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [isRegenerating, setIsRegenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);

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
    setError(null);
    setIsRegenerating(true);
    try {
      // The AI service re-runs its search -> extract -> Gemini pipeline and
      // writes the combined result straight to the backend; we just refetch it.
      await aiService.regenerate(studyPackId, "notes");
      const updated = await studyPackService.getNote(studyPackId);
      setNotes(updated);
      setDraft(updated);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Couldn't regenerate notes right now.");
    } finally {
      setIsRegenerating(false);
    }
  };

  return (
    <div className="rounded-2xl border border-ink-100 bg-paper-50 p-5 card-shadow">
      <div className="mb-3 flex items-center justify-between">
        <h3 className="font-display text-lg font-semibold text-ink-900">Notes</h3>
        <Button variant="ghost" size="sm" onClick={handleRegenerate} isLoading={isRegenerating} className="gap-1.5">
          <Sparkles size={14} /> Regenerate
        </Button>
      </div>

      {error && (
        <p className="mb-3 flex items-center gap-2 rounded-lg bg-coral-100 px-3 py-2 text-sm text-coral-600">
          <AlertCircle size={14} /> {error}
        </p>
      )}

      {isEditing ? (
        <Textarea value={draft} onChange={(e) => setDraft(e.target.value)} rows={12} className="font-body" />
      ) : (
        <div className="cursor-text whitespace-pre-line text-sm leading-relaxed text-ink-700" onClick={() => setIsEditing(true)}>
          {draft || "No notes yet — click Regenerate to create some, or click here to write your own."}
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
