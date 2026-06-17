import { useSearchParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { CrudPage } from '@/components/shared/CrudPage'
import { PageHeader } from '@/components/shared/PageHeader'
import { pickDescription } from '@/lib/pageDescriptions'
import { Tabs, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { fetchList } from '@/lib/api'
import { queryKeys } from '@/types'
import type { DailyPlan, WeeklyPlan, FocusBlock } from '@/types'

export function PlanningPage() {
  const [params, setParams] = useSearchParams()
  const tab = params.get('tab') || 'daily'

  const { data: focusBlocks = [] } = useQuery({
    queryKey: ['focus-blocks'],
    queryFn: () => fetchList<FocusBlock>('/focus-blocks'),
    enabled: tab === 'focus',
  })

  if (tab === 'daily') {
    return (
      <CrudPage<DailyPlan>
        title="规划"
        subtitle="每日计划"
        description={pickDescription('planning', 'daily')}
        apiPath="/plans/daily"
        queryKey={queryKeys.dailyPlans}
        fields={[
          { key: 'date', label: '日期', type: 'date' },
          { key: 'must_win', label: '今日必赢', type: 'textarea' },
          { key: 'top3', label: 'Top 3 (JSON 数组)', type: 'textarea' },
          { key: 'protected_focus', label: '保护专注时间', type: 'textarea' },
        ]}
        listRender={(p) => (
          <div>
            <p className="text-sm font-medium">{p.date}</p>
            <p className="text-xs text-gray-400 mt-0.5">{p.must_win || '未设置必赢'}</p>
          </div>
        )}
      />
    )
  }

  if (tab === 'weekly') {
    return (
      <CrudPage<WeeklyPlan>
        title="规划"
        subtitle="每周计划"
        description={pickDescription('planning', 'weekly')}
        apiPath="/plans/weekly"
        queryKey={queryKeys.weeklyPlans}
        fields={[
          { key: 'week_start', label: '周一开始日期', type: 'date' },
          { key: 'outcomes', label: '本周成果', type: 'textarea' },
          { key: 'protected_time', label: '保护时间', type: 'textarea' },
          { key: 'constraints', label: '约束', type: 'textarea' },
        ]}
        listRender={(p) => (
          <div>
            <p className="text-sm font-medium">周 {p.week_start}</p>
            <p className="text-xs text-gray-400 mt-0.5 line-clamp-2">{p.outcomes}</p>
          </div>
        )}
      />
    )
  }

  return (
    <div>
      <PageHeader title="规划" subtitle="专注时间块" description={pickDescription('planning', 'focus')} />
      <Tabs value={tab} onValueChange={(v) => setParams({ tab: v })} className="px-6 pt-4">
        <TabsList>
          <TabsTrigger value="daily" onClick={() => setParams({ tab: 'daily' })}>每日</TabsTrigger>
          <TabsTrigger value="weekly" onClick={() => setParams({ tab: 'weekly' })}>每周</TabsTrigger>
          <TabsTrigger value="focus">专注块</TabsTrigger>
        </TabsList>
      </Tabs>
      <div className="p-6">
        {focusBlocks.length === 0 ? (
          <p className="text-sm text-gray-400">暂无专注块，请通过 AI 管家或 API 创建</p>
        ) : (
          <div className="space-y-2">
            {focusBlocks.map((b) => (
              <div key={b.id} className="p-3 border border-border bg-white text-sm">
                <p className="font-medium">{b.purpose}</p>
                <p className="text-xs text-gray-400">{b.best_window}</p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
