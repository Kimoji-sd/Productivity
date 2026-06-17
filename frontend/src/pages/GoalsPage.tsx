import { useSearchParams } from 'react-router-dom'
import { CrudPage } from '@/components/shared/CrudPage'
import { pickDescription } from '@/lib/pageDescriptions'
import { queryKeys } from '@/types'
import type { Goal } from '@/types'
import { Badge } from '@/components/ui/badge'

export function GoalsPage() {
  const [params] = useSearchParams()
  const status = params.get('status') || undefined

  return (
    <CrudPage<Goal>
      title="目标"
      subtitle={status === 'someday' ? '暂缓目标' : '活跃目标'}
      description={pickDescription('goals', status || 'active')}
      apiPath="/goals"
      queryKey={queryKeys.goals(status)}
      filterParam={{ key: 'status', queryKey: 'status' }}
      fields={[
        { key: 'title', label: '标题' },
        { key: 'why', label: '为什么重要', type: 'textarea' },
        { key: 'deadline', label: '截止日期', type: 'date' },
        { key: 'current_milestone', label: '当前里程碑' },
        { key: 'status', label: '状态', type: 'select', options: [
          { value: 'active', label: '活跃' },
          { value: 'someday', label: '暂缓' },
          { value: 'achieved', label: '已达成' },
          { value: 'dropped', label: '已放弃' },
        ]},
      ]}
      defaultValues={{ status: status || 'active' }}
      listRender={(g) => (
        <div>
          <p className="text-sm font-medium">{g.title}</p>
          {g.deadline && <p className="text-xs text-gray-400 mt-0.5">截止 {g.deadline}</p>}
          <Badge className="mt-1">{g.status}</Badge>
        </div>
      )}
    />
  )
}
