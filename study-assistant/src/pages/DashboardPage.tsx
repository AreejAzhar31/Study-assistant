import { DashboardGreeting } from "@/components/dashboard/DashboardGreeting";
import { SubjectCards } from "@/components/dashboard/SubjectCards";
import { RecentStudyPacks } from "@/components/dashboard/RecentStudyPacks";
import { ProgressOverview } from "@/components/dashboard/ProgressOverview";
import { FavoritesWidget, RecentChatsWidget } from "@/components/dashboard/SideWidgets";

export default function DashboardPage() {
  return (
    <div className="mx-auto max-w-7xl">
      <DashboardGreeting />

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
