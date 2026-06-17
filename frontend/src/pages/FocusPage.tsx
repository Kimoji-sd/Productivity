import { useSearchParams } from 'react-router-dom'
import { CrudPage } from '@/components/shared/CrudPage'
import { pickDescription } from '@/lib/pageDescriptions'
import { queryKeys } from '@/types'
import type { FocusSession, Distraction } from '@/types'

export function FocusPage() {
  const [params] = useSearchParams()
  const tab = params.get('tab') || 'sessions'

  if (tab === 'distractions') {
    return (
      <CrudPage<Distraction>
        title="专注"
        subtitle="干扰日志"
        description={pickDescription('focus', 'distractions')}
        apiPath="/distractions"
        queryKey={queryKeys.distractions}
        fields={[
          { key: 'trigger', label: '触发因素' },
          { key: 'pattern', label: '模式', type: 'textarea' },
          { key: 'countermeasure', label: '对策', type: 'textarea' },
        ]}
        listRender={(d) => (
          <div>
            <p className="text-sm font-medium">{d.trigger}</p>
            <p className="text-xs text-gray-400">{d.pattern}</p>
          </div>
        )}
      />
    )
  }

  return (
    <CrudPage<FocusSession>
      title="专注"
      subtitle="深度工作记录"
      description={pickDescription('focus', 'sessions')}
      apiPath="/focus-sessions"
      queryKey={queryKeys.focusSessions}
      fields={[
        { key: 'target', label: '目标' },
        { key: 'planned_minutes', label: '计划分钟' },
        { key: 'actual_minutes', label: '实际分钟' },
        { key: 'result', label: '结果', type: 'textarea' },
      ]}
      listRender={(s) => (
        <div>
          <p className="text-sm font-medium">{s.target}</p>
          <p className="text-xs text-gray-400">{s.actual_minutes ?? 0} / {s.planned_minutes ?? 0} 分钟</p>
        </div>
      )}
    />
  )
}
