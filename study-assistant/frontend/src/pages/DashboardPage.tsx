import { Link } from "react-router-dom";
import { Plus } from "lucide-react";
import { DashboardGreeting } from "@/components/dashboard/DashboardGreeting";
import { SubjectCards } from "@/components/dashboard/SubjectCards";
import { RecentStudyPacks } from "@/components/dashboard/RecentStudyPacks";
import { ProgressOverview } from "@/components/dashboard/ProgressOverview";
import { FavoritesWidget, RecentChatsWidget } from "@/components/dashboard/SideWidgets";
import { Button } from "@/components/ui/Button";

export default function DashboardPage() {
  return (
    <div className="mx-auto max-w-7xl">
      <div className="flex items-start justify-between gap-4">
        <DashboardGreeting />
        <Link to="/study-pack/new" className="shrink-0">
          <Button size="md" variant="secondary" className="gap-1.5">
            <Plus size={16} /> New study pack
          </Button>
        </Link>
      </div>

      <div className="space-y-8 lg:grid lg:grid-cols-3 lg:gap-8 lg:space-y-0">
        <div className="space-y-8 lg:col-span-2">
          <SubjectCards />
          <RecentStudyPacks />
        </div>
        <div className="space-y-6">
          <ProgressOverview />
          <FavoritesWidget />
          <RecentChatsWidget />
        </div>
      </div>
    </div>
  );
}
