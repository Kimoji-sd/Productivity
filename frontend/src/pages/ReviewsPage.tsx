import { useSearchParams } from 'react-router-dom'
import { CrudPage } from '@/components/shared/CrudPage'
import { pickDescription } from '@/lib/pageDescriptions'
import { queryKeys } from '@/types'
import type { WeeklyReview, MonthlyReview } from '@/types'

export function ReviewsPage() {
  const [params] = useSearchParams()
  const tab = params.get('tab') || 'weekly'

  if (tab === 'monthly') {
    return (
      <CrudPage<MonthlyReview>
        title="回顾"
        subtitle="每月回顾"
        description={pickDescription('reviews', 'monthly')}
        apiPath="/reviews/monthly"
        queryKey={queryKeys.monthlyReviews}
        fields={[
          { key: 'period_start', label: '月初日期', type: 'date' },
          { key: 'wins', label: '收获', type: 'textarea' },
          { key: 'patterns', label: '模式', type: 'textarea' },
          { key: 'changes_next', label: '下月调整', type: 'textarea' },
        ]}
        listRender={(r) => (
          <div>
            <p className="text-sm font-medium">{r.period_start}</p>
            <p className="text-xs text-gray-400 line-clamp-2">{r.wins}</p>
          </div>
        )}
      />
    )
  }

  return (
    <CrudPage<WeeklyReview>
      title="回顾"
      subtitle="每周回顾"
      description={pickDescription('reviews', 'weekly')}
      apiPath="/reviews/weekly"
      queryKey={queryKeys.weeklyReviews}
      fields={[
        { key: 'period_start', label: '周一开始', type: 'date' },
        { key: 'wins', label: '本周收获', type: 'textarea' },
        { key: 'stalled', label: '停滞项', type: 'textarea' },
        { key: 'to_drop', label: '要放弃', type: 'textarea' },
        { key: 'next_focus', label: '下周焦点', type: 'textarea' },
      ]}
      listRender={(r) => (
        <div>
          <p className="text-sm font-medium">周 {r.period_start}</p>
          <p className="text-xs text-gray-400 line-clamp-2">{r.wins}</p>
        </div>
      )}
    />
  )
}
