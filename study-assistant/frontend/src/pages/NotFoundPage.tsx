import { Link } from "react-router-dom";
import { BookX } from "lucide-react";
import { Button } from "@/components/ui/Button";

export default function NotFoundPage() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-paper-100 px-6 text-center">
      <span className="mb-5 flex h-16 w-16 items-center justify-center rounded-2xl bg-ink-100 text-ink-500">
        <BookX size={28} />
      </span>
      <p className="font-display text-6xl font-semibold text-ink-900">404</p>
      <h1 className="mt-3 font-display text-2xl font-semibold text-ink-900">This page went missing from the syllabus</h1>
      <p className="mt-2 max-w-sm text-ink-500">The page you're looking for doesn't exist or may have moved.</p>
      <Link to="/" className="mt-6">
        <Button>Back to home</Button>
      </Link>
    </div>
  );
}
