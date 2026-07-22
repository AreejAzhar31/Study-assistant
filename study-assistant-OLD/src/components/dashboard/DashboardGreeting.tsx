import { useAuth } from "@/context/AuthContext";

function timeOfDayGreeting(): string {
  const hour = new Date().getHours();
  if (hour < 12) return "Good morning";
  if (hour < 18) return "Good afternoon";
  return "Good evening";
}

export function DashboardGreeting() {
  const { user } = useAuth();
  const firstName = user?.name?.split(" ")[0] || "there";

  return (
    <div className="mb-6">
      <h1 className="font-display text-3xl font-semibold text-ink-900">
        {timeOfDayGreeting()}, {firstName} 👋
      </h1>
      <p className="mt-1 text-ink-500">Here's where you left off — pick a subject or jump back into a pack.</p>
    </div>
  );
}
