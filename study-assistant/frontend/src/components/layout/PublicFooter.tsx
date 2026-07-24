import { BookOpenText } from "lucide-react";

const columns = [
  { title: "Product", links: ["Features", "How it works", "Pricing", "Changelog"] },
  { title: "Resources", links: ["Study guides", "Blog", "Help center", "API status"] },
  { title: "Company", links: ["About", "Careers", "Contact", "Privacy"] },
];

export function PublicFooter() {
  return (
    <footer className="border-t border-ink-100 bg-paper-50">
      <div className="mx-auto max-w-7xl px-6 py-14">
        <div className="grid grid-cols-2 gap-10 md:grid-cols-5">
          <div className="col-span-2">
            <div className="mb-3 flex items-center gap-2">
              <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-ink-900 text-paper-50">
                <BookOpenText size={17} />
              </span>
              <span className="font-display text-lg font-semibold text-ink-900">Studio</span>
            </div>
            <p className="max-w-xs text-sm text-ink-500">
              Turn any topic into notes, a cheat sheet, and flashcards you'll actually remember.
            </p>
          </div>
          {columns.map((col) => (
            <div key={col.title}>
              <h4 className="mb-3 text-sm font-semibold text-ink-900">{col.title}</h4>
              <ul className="space-y-2.5">
                {col.links.map((link) => (
                  <li key={link}>
                    <a href="#" className="text-sm text-ink-500 hover:text-ink-800">{link}</a>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
        <div className="mt-12 flex flex-col items-center justify-between gap-4 border-t border-ink-100 pt-6 text-xs text-ink-500 sm:flex-row">
          <p>© 2026 Studio. All rights reserved.</p>
          <p>Built for people who take studying seriously.</p>
        </div>
      </div>
    </footer>
  );
}
