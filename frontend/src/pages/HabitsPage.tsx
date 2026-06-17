import { useSearchParams } from 'react-router-dom'
import { CrudPage } from '@/components/shared/CrudPage'
import { pickDescription } from '@/lib/pageDescriptions'
import { queryKeys } from '@/types'
import type { Habit } from '@/types'
import { Badge } from '@/components/ui/badge'

export function HabitsPage() {
  const [params] = useSearchParams()
  const view = params.get('view')
  const status = params.get('status') || 'active'
  const variant = view === 'friction' ? 'friction' : status

  return (
    <CrudPage<Habit>
      title="习惯"
      subtitle={view === 'friction' ? '摩擦记录' : '活跃习惯'}
      description={pickDescription('habits', variant)}
      apiPath="/habits"
      queryKey={queryKeys.habits(status)}
      filterParam={{ key: 'status', queryKey: 'status' }}
      fields={[
        { key: 'name', label: '名称' },
        { key: 'trigger_desc', label: '触发条件' },
        { key: 'min_version', label: '最小版本' },
        { key: 'why_matters', label: '为什么重要', type: 'textarea' },
        { key: 'status', label: '状态', type: 'select', options: [
          { value: 'active', label: '活跃' },
          { value: 'paused', label: '暂停' },
          { value: 'dropped', label: '放弃' },
        ]},
      ]}
      defaultValues={{ status: 'active' }}
      listRender={(h) => (
        <div>
          <p className="text-sm font-medium">{h.name}</p>
          <div className="flex items-center gap-2 mt-1">
            <span className="text-xs text-primary font-semibold">{h.current_streak} 天</span>
            <span className="text-xs text-gray-400">最长 {h.best_streak} 天</span>
            {h.trigger_desc && <span className="text-xs text-gray-400">· {h.trigger_desc}</span>}
          </div>
          <div className="flex gap-1 mt-2">
            {Array.from({ length: 7 }).map((_, i) => (
              <div key={i} className={`w-2 h-2 rounded-full ${i < h.current_streak % 7 ? 'bg-primary' : 'bg-border'}`} />
            ))}
          </div>
        </div>
      )}
    />
  )
}
