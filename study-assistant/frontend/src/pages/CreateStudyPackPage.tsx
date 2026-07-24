import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Sparkles, FileText, AlertCircle, CheckCircle2 } from "lucide-react";
import { Card } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { Button } from "@/components/ui/Button";
import { FileDropzone } from "@/components/create/FileDropzone";
import { useSubjects } from "@/hooks/useStudyData";
import { cn } from "@/lib/utils";
import * as studyPackService from "@/services/studyPackService";
import * as aiService from "@/services/aiService";

type Mode = "topic" | "file";
type Step = "idle" | "creating-pack" | "reading-file" | "generating-notes" | "generating-flashcards" | "generating-cheatsheet" | "done";

const stepLabels: Record<Step, string> = {
  idle: "",
  "creating-pack": "Creating your study pack…",
  "reading-file": "Reading your document…",
  "generating-notes": "Writing notes…",
  "generating-flashcards": "Building flashcards…",
  "generating-cheatsheet": "Putting together a cheat sheet…",
  done: "Done!",
};

export default function CreateStudyPackPage() {
  const navigate = useNavigate();
  const { data: subjects, isLoading: subjectsLoading, refetch: refetchSubjects } = useSubjects();

  const [mode, setMode] = useState<Mode>("topic");
  const [subjectId, setSubjectId] = useState<string>("");
  const [newSubjectName, setNewSubjectName] = useState("");
  const [title, setTitle] = useState("");
  const [topic, setTopic] = useState("");
  const [file, setFile] = useState<File | null>(null);

  const [step, setStep] = useState<Step>("idle");
  const [error, setError] = useState<string | null>(null);
  const isBusy = step !== "idle" && step !== "done";

  const handleSubmit = async () => {
    setError(null);
    if (!title.trim()) return setError("Give your study pack a title.");
    if (!subjectId && !newSubjectName.trim()) return setError("Choose a subject or create a new one.");
    if (mode === "topic" && !topic.trim()) return setError("Tell us what topic to research.");
    if (mode === "file" && !file) return setError("Upload a .txt or .pdf file.");

    try {
      let effectiveSubjectId = subjectId;
      if (!effectiveSubjectId) {
        const subject = await studyPackService.createSubject({ name: newSubjectName.trim() });
        effectiveSubjectId = subject.id;
        refetchSubjects();
      }

      setStep("creating-pack");
      const pack = await studyPackService.createStudyPack({ title: title.trim(), subjectId: effectiveSubjectId });

      let sourceText: string | undefined;
      let effectiveTopic = topic.trim() || title.trim();
      if (mode === "file" && file) {
        setStep("reading-file");
        const uploaded = await aiService.uploadFile(file);
        sourceText = uploaded.text;
        effectiveTopic = title.trim();
      }

      const generationInput = { topic: effectiveTopic, sourceText, studyPackId: pack.id, persist: true };

      setStep("generating-notes");
      await aiService.generateNotes(generationInput);

      setStep("generating-flashcards");
      await aiService.generateFlashcards(generationInput);

      setStep("generating-cheatsheet");
      await aiService.generateCheatSheet(generationInput);

      setStep("done");
      navigate(`/study-pack/${pack.id}`);
    } catch (e) {
      setStep("idle");
      setError(e instanceof Error ? e.message : "Something went wrong while creating your study pack.");
    }
  };

  return (
    <div className="mx-auto max-w-2xl">
      <h1 className="font-display text-3xl font-semibold text-ink-900">New study pack</h1>
      <p className="mt-1 text-ink-500">
        Give it a topic to research, or upload a document — the AI agent builds notes, flashcards, and a cheat sheet from it.
      </p>

      <Card className="mt-6 p-6">
        <div className="space-y-5">
          <div>
            <label className="mb-1.5 block text-sm font-medium text-ink-800">Subject</label>
            {subjectsLoading ? (
              <div className="h-10 animate-pulse rounded-lg bg-ink-100" />
            ) : (
              <div className="flex gap-2">
                <select
                  value={subjectId}
                  onChange={(e) => {
                    setSubjectId(e.target.value);
                    if (e.target.value) setNewSubjectName("");
                  }}
                  className="w-full rounded-lg border border-ink-100 bg-paper-50 px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-amber-400/60"
                >
                  <option value="">— Create a new subject —</option>
                  {subjects?.map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.emoji} {s.name}
                    </option>
                  ))}
                </select>
              </div>
            )}
            {!subjectId && (
              <Input
                className="mt-2"
                placeholder="New subject name, e.g. Organic Chemistry"
                value={newSubjectName}
                onChange={(e) => setNewSubjectName(e.target.value)}
              />
            )}
          </div>

          <Input label="Study pack title" placeholder="e.g. SN1 vs SN2 Reactions" value={title} onChange={(e) => setTitle(e.target.value)} />

          <div>
            <label className="mb-1.5 block text-sm font-medium text-ink-800">Build from</label>
            <div className="flex gap-2">
              <button
                onClick={() => setMode("topic")}
                className={cn(
                  "flex flex-1 items-center justify-center gap-2 rounded-lg border p-3 text-sm font-medium",
                  mode === "topic" ? "border-ink-900 bg-ink-100/60 text-ink-900" : "border-ink-100 text-ink-500"
                )}
              >
                <Sparkles size={15} /> A topic
              </button>
              <button
                onClick={() => setMode("file")}
                className={cn(
                  "flex flex-1 items-center justify-center gap-2 rounded-lg border p-3 text-sm font-medium",
                  mode === "file" ? "border-ink-900 bg-ink-100/60 text-ink-900" : "border-ink-100 text-ink-500"
                )}
              >
                <FileText size={15} /> A document
              </button>
            </div>
          </div>

          {mode === "topic" ? (
            <Input
              label="Topic to research"
              placeholder="e.g. Binary search trees"
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              hint="The AI agent searches trusted educational sites and builds your study pack from what it finds."
            />
          ) : (
            <div>
              <label className="mb-1.5 block text-sm font-medium text-ink-800">Document</label>
              <FileDropzone file={file} onFileSelected={setFile} onClear={() => setFile(null)} />
            </div>
          )}

          {error && (
            <p className="flex items-center gap-2 rounded-lg bg-coral-100 px-3 py-2 text-sm text-coral-600">
              <AlertCircle size={14} /> {error}
            </p>
          )}

          {isBusy && (
            <div className="flex items-center gap-2 rounded-lg bg-teal-100/60 px-3 py-2 text-sm text-teal-700">
              <span className="h-3.5 w-3.5 animate-spin rounded-full border-2 border-teal-300 border-t-teal-700" />
              {stepLabels[step]}
            </div>
          )}
          {step === "done" && (
            <p className="flex items-center gap-2 rounded-lg bg-teal-100/60 px-3 py-2 text-sm text-teal-700">
              <CheckCircle2 size={14} /> Study pack ready — taking you there now.
            </p>
          )}

          <Button className="w-full" size="lg" onClick={handleSubmit} isLoading={isBusy} disabled={isBusy}>
            Generate study pack
          </Button>
        </div>
      </Card>
    </div>
  );
}
