import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Menu, Search, ChevronDown, LogOut, User as UserIcon, Settings as SettingsIcon } from "lucide-react";
import { Avatar } from "@/components/ui/Avatar";
import { useAuth } from "@/context/AuthContext";

export function Topbar({ onMenuClick }: { onMenuClick: () => void }) {
  const { user, logout } = useAuth();
  const [menuOpen, setMenuOpen] = useState(false);
  const navigate = useNavigate();

  return (
    <header className="sticky top-0 z-20 flex items-center gap-4 border-b border-ink-100 bg-paper-100/90 px-4 py-3 backdrop-blur-md sm:px-6">
      <button className="rounded-md p-1.5 text-ink-700 hover:bg-ink-100 md:hidden" onClick={onMenuClick} aria-label="Open menu">
        <Menu size={20} />
      </button>

      <div className="relative hidden max-w-md flex-1 sm:block">
        <Search className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-ink-300" size={16} />
        <input
          type="search"
          placeholder="Search subjects, packs, or notes…"
          className="w-full rounded-lg border border-ink-100 bg-paper-50 py-2 pl-9 pr-3 text-sm placeholder:text-ink-300 focus:outline-none focus:ring-2 focus:ring-amber-400/60"
        />
      </div>

      <div className="ml-auto relative">
        <button
          className="flex items-center gap-2 rounded-full py-1 pl-1 pr-2 hover:bg-ink-100"
          onClick={() => setMenuOpen((v) => !v)}
        >
          <Avatar name={user?.name || "You"} color={user?.avatarColor} size="sm" />
          <ChevronDown size={14} className="text-ink-500" />
        </button>
        {menuOpen && (
          <>
            <div className="fixed inset-0 z-10" onClick={() => setMenuOpen(false)} />
            <div className="absolute right-0 z-20 mt-2 w-52 overflow-hidden rounded-xl border border-ink-100 bg-paper-50 py-1.5 shadow-lg">
              <button
                className="flex w-full items-center gap-2.5 px-4 py-2 text-left text-sm text-ink-700 hover:bg-ink-100"
                onClick={() => { setMenuOpen(false); navigate("/profile"); }}
              >
                <UserIcon size={15} /> Profile
              </button>
              <button
                className="flex w-full items-center gap-2.5 px-4 py-2 text-left text-sm text-ink-700 hover:bg-ink-100"
                onClick={() => { setMenuOpen(false); navigate("/settings"); }}
              >
                <SettingsIcon size={15} /> Settings
              </button>
              <div className="my-1 h-px bg-ink-100" />
              <button
                className="flex w-full items-center gap-2.5 px-4 py-2 text-left text-sm text-coral-600 hover:bg-coral-100/60"
                onClick={async () => { setMenuOpen(false); await logout(); navigate("/"); }}
              >
                <LogOut size={15} /> Log out
              </button>
            </div>
          </>
        )}
      </div>
    </header>
  );
}
