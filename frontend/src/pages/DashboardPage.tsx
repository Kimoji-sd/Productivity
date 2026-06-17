import { useDashboard } from '@/hooks/useApi'
import { PageHeader } from '@/components/shared/PageHeader'
import { pickDescription } from '@/lib/pageDescriptions'
import { Skeleton } from '@/components/ui/skeleton'
import { FocusCards, BurndownChart, HabitHeatmap, ProjectRings, EnergyChart, QuickStats } from '@/components/dashboard/DashboardCharts'

export function DashboardPage() {
  const { data, isLoading } = useDashboard()

  if (isLoading || !data) {
    return (
      <div className="p-6 space-y-4">
        <Skeleton className="h-8 w-48" />
        <div className="grid grid-cols-3 gap-4">
          <Skeleton className="h-32" /><Skeleton className="h-32" /><Skeleton className="h-32" />
        </div>
      </div>
    )
  }

  return (
    <div>
      <PageHeader
        title="仪表盘"
        subtitle="你的生产力全景视图"
        description={pickDescription('dashboard')}
      />
      <div className="p-6 space-y-6">
        <FocusCards data={data} />
        <div className="grid grid-cols-2 gap-4">
          <BurndownChart data={data.charts.burndown} />
          <HabitHeatmap data={data.charts.habit_heatmap} />
          <ProjectRings data={data.charts.project_rings} />
          <EnergyChart data={data.charts.energy_distribution} />
        </div>
        <QuickStats stats={data.quick_stats} />
      </div>
    </div>
  )
}
