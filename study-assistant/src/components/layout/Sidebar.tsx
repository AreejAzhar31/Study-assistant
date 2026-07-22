import { NavLink } from "react-router-dom";
import { LayoutDashboard, MessageCircle, Star, History, Settings, BookOpenText, X } from "lucide-react";
import { cn } from "@/lib/utils";
import { useAuth } from "@/context/AuthContext";

const navItems = [
  { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { to: "/chat", label: "Chat", icon: MessageCircle },
  { to: "/favorites", label: "Favorites", icon: Star },
  { to: "/history", label: "History", icon: History },
  { to: "/settings", label: "Settings", icon: Settings },
];

export function Sidebar({ open, onClose }: { open: boolean; onClose: () => void }) {
  const { user } = useAuth();
  const streak = user?.studyStreak ?? 0;

  return (
    <>
      {open && <div className="fixed inset-0 z-30 bg-ink-950/40 md:hidden" onClick={onClose} />}
      <aside
        className={cn(
          "fixed inset-y-0 left-0 z-40 flex w-64 flex-col border-r border-ink-100 bg-paper-50 transition-transform duration-200 md:sticky md:top-0 md:h-screen md:translate-x-0",
          open ? "translate-x-0" : "-translate-x-full"
        )}
      >
        <div className="flex items-center justify-between px-5 py-5">
          <div className="flex items-center gap-2">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-ink-900 text-paper-50">
              <BookOpenText size={17} />
            </span>
            <span className="font-display text-lg font-semibold text-ink-900">Studio</span>
          </div>
          <button className="rounded-md p-1 text-ink-500 hover:bg-ink-100 md:hidden" onClick={onClose} aria-label="Close menu">
            <X size={18} />
          </button>
        </div>

        <nav className="flex-1 space-y-1 px-3">
          {navItems.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              onClick={onClose}
              className={({ isActive }) =>
                cn(
                  "flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors",
                  isActive ? "bg-ink-900 text-paper-50" : "text-ink-700 hover:bg-ink-100"
                )
              }
            >
              <Icon size={18} />
              {label}
            </NavLink>
          ))}
        </nav>

        <div className="m-3 rounded-xl bg-teal-100 p-4">
          <p className="text-xs font-semibold uppercase tracking-wide text-teal-600">Study streak</p>
          <p className="mt-1 font-display text-2xl font-semibold text-ink-900">
            {streak} {streak === 1 ? "day" : "days"} {streak > 0 ? "🔥" : ""}
          </p>
          <p className="mt-1 text-xs text-ink-600">
            {streak > 0 ? "Keep it going — study today to extend it." : "Study today to start your streak."}
          </p>
        </div>
      </aside>
    </>
  );
}