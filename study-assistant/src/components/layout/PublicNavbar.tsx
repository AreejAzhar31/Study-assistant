import { Link, useNavigate } from "react-router-dom";
import { BookOpenText } from "lucide-react";
import { Button } from "@/components/ui/Button";
import { useAuth } from "@/context/AuthContext";

export function PublicNavbar() {
  const { isAuthenticated } = useAuth();
  const navigate = useNavigate();

  return (
    <header className="sticky top-0 z-40 border-b border-ink-100 bg-paper-100/80 backdrop-blur-md">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
        <Link to="/" className="flex items-center gap-2">
          <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-ink-900 text-paper-50">
            <BookOpenText size={17} />
          </span>
          <span className="font-display text-lg font-semibold text-ink-900">Studio</span>
        </Link>

        <nav className="hidden items-center gap-8 md:flex">
          <a href="#features" className="text-sm font-medium text-ink-700 hover:text-ink-900">Features</a>
          <a href="#how-it-works" className="text-sm font-medium text-ink-700 hover:text-ink-900">How it works</a>
          <a href="#cta" className="text-sm font-medium text-ink-700 hover:text-ink-900">Pricing</a>
        </nav>

        <div className="flex items-center gap-3">
          {isAuthenticated ? (
            <Button size="sm" onClick={() => navigate("/dashboard")}>Go to dashboard</Button>
          ) : (
            <>
              <Button variant="ghost" size="sm" onClick={() => navigate("/login")}>Log in</Button>
              <Button variant="secondary" size="sm" onClick={() => navigate("/register")}>Get started</Button>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
