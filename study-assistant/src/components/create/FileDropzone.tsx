import { useCallback, useRef, useState } from "react";
import { UploadCloud, FileText, X } from "lucide-react";
import { cn } from "@/lib/utils";

const ACCEPTED = [".txt", ".pdf"];

export function FileDropzone({ file, onFileSelected, onClear }: { file: File | null; onFileSelected: (f: File) => void; onClear: () => void }) {
  const [dragOver, setDragOver] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleFiles = useCallback(
    (files: FileList | null) => {
      if (!files || files.length === 0) return;
      const f = files[0];
      const ext = "." + f.name.split(".").pop()?.toLowerCase();
      if (!ACCEPTED.includes(ext)) return;
      onFileSelected(f);
    },
    [onFileSelected]
  );

  if (file) {
    return (
      <div className="flex items-center gap-3 rounded-xl border border-ink-100 bg-paper-50 p-4">
        <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-teal-100 text-teal-600">
          <FileText size={18} />
        </span>
        <div className="min-w-0 flex-1">
          <p className="truncate text-sm font-medium text-ink-900">{file.name}</p>
          <p className="text-xs text-ink-400">{(file.size / 1024).toFixed(0)} KB</p>
        </div>
        <button onClick={onClear} className="rounded-full p-1.5 text-ink-400 hover:bg-ink-100 hover:text-ink-700" aria-label="Remove file">
          <X size={16} />
        </button>
      </div>
    );
  }

  return (
    <div
      onDragOver={(e) => {
        e.preventDefault();
        setDragOver(true);
      }}
      onDragLeave={() => setDragOver(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDragOver(false);
        handleFiles(e.dataTransfer.files);
      }}
      onClick={() => inputRef.current?.click()}
      className={cn(
        "flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed p-8 text-center transition-colors",
        dragOver ? "border-amber-500 bg-amber-400/10" : "border-ink-200 hover:border-ink-300 hover:bg-ink-100/40"
      )}
    >
      <UploadCloud className="mb-2 text-ink-400" size={28} />
      <p className="text-sm font-medium text-ink-700">Drop a .txt or .pdf file here, or click to browse</p>
      <p className="mt-1 text-xs text-ink-400">Your notes, a reading, or lecture slides exported as PDF</p>
      <input
        ref={inputRef}
        type="file"
        accept={ACCEPTED.join(",")}
        className="hidden"
        onChange={(e) => handleFiles(e.target.files)}
      />
    </div>
  );
}
