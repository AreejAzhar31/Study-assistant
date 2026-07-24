import { useState } from "react";
import { Sun, Moon, CircleCheck, CircleAlert, CircleX } from "lucide-react";
import { Card } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { Button } from "@/components/ui/Button";
import { useTheme } from "@/context/ThemeContext";
import { useAuth } from "@/context/AuthContext";
import { useApiStatus } from "@/hooks/useStudyData";
import { Skeleton } from "@/components/ui/Skeleton";
import { cn } from "@/lib/utils";

const statusStyles = {
  operational: { icon: CircleCheck, className: "text-teal-600" },
  degraded: { icon: CircleAlert, className: "text-amber-600" },
  down: { icon: CircleX, className: "text-coral-600" },
};

export default function SettingsPage() {
  const { theme, setTheme } = useTheme();
  const { user, logout } = useAuth();
  const { data: statuses, isLoading } = useApiStatus();
  const [name, setName] = useState(user?.name || "");
  const [email, setEmail] = useState(user?.email || "");

  return (
    <div className="mx-auto max-w-3xl space-y-8">
      <div>
        <h1 className="font-display text-3xl font-semibold text-ink-900">Settings</h1>
        <p className="mt-1 text-ink-500">Manage your account, appearance, and connection status.</p>
      </div>

      <Card className="p-6">
        <h2 className="font-display text-lg font-semibold text-ink-900">Theme</h2>
        <p className="mt-1 text-sm text-ink-500">Choose how Studio looks on this device.</p>
        <div className="mt-4 flex gap-3">
          <button
            onClick={() => setTheme("light")}
            className={cn(
              "flex flex-1 items-center gap-2 rounded-xl border p-4 text-sm font-medium",
              theme === "light" ? "border-ink-900 bg-ink-100/60 text-ink-900" : "border-ink-100 text-ink-500"
            )}
          >
            <Sun size={16} /> Light
          </button>
          <button
            onClick={() => setTheme("dark")}
            className={cn(
              "flex flex-1 items-center gap-2 rounded-xl border p-4 text-sm font-medium",
              theme === "dark" ? "border-ink-900 bg-ink-100/60 text-ink-900" : "border-ink-100 text-ink-500"
            )}
          >
            <Moon size={16} /> Dark
          </button>
        </div>
      </Card>

      <Card className="p-6">
        <h2 className="font-display text-lg font-semibold text-ink-900">Profile</h2>
        <p className="mt-1 text-sm text-ink-500">This is placeholder data — connect the backend to persist changes.</p>
        <div className="mt-4 space-y-4">
          <Input label="Full name" value={name} onChange={(e) => setName(e.target.value)} />
          <Input label="Email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
          <Button size="sm">Save changes</Button>
        </div>
      </Card>

      <Card className="p-6">
        <h2 className="font-display text-lg font-semibold text-ink-900">API status</h2>
        <p className="mt-1 text-sm text-ink-500">Live status of the services Studio depends on.</p>
        <div className="mt-4 space-y-2.5">
          {isLoading
            ? Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-10 rounded-lg" />)
            : statuses?.map((s) => {
                const { icon: Icon, className } = statusStyles[s.status];
                return (
                  <div key={s.service} className="flex items-center justify-between rounded-lg bg-paper-100 px-3.5 py-2.5">
                    <div className="flex items-center gap-2.5">
                      <Icon size={16} className={className} />
                      <span className="text-sm font-medium text-ink-800">{s.service}</span>
                    </div>
                    <span className="text-xs capitalize text-ink-500">{s.status} · {s.latencyMs}ms</span>
                  </div>
                );
              })}
        </div>
      </Card>

      <Card className="p-6">
        <h2 className="font-display text-lg font-semibold text-ink-900">Account</h2>
        <p className="mt-1 text-sm text-ink-500">Plan: <span className="font-medium text-ink-800">{user?.plan || "Free"}</span></p>
        <div className="mt-4 flex flex-wrap gap-3">
          <Button variant="outline" size="sm">Upgrade to Pro</Button>
          <Button variant="ghost" size="sm" onClick={logout} className="text-coral-600">Log out</Button>
          <Button variant="danger" size="sm">Delete account</Button>
        </div>
      </Card>
    </div>
  );
}
