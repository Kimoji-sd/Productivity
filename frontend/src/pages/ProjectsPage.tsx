import { useSearchParams } from 'react-router-dom'
import { CrudPage } from '@/components/shared/CrudPage'
import { pickDescription } from '@/lib/pageDescriptions'
import { queryKeys } from '@/types'
import type { Project } from '@/types'
import { Badge } from '@/components/ui/badge'

export function ProjectsPage() {
  const [params] = useSearchParams()
  const status = params.get('status') || undefined

  return (
    <CrudPage<Project>
      title="项目"
      subtitle={status === 'waiting' ? '等待中' : '进行中'}
      description={pickDescription('projects', status || 'active')}
      apiPath="/projects"
      queryKey={queryKeys.projects(status)}
      filterParam={{ key: 'status', queryKey: 'status' }}
      fields={[
        { key: 'title', label: '标题' },
        { key: 'owner', label: '负责人' },
        { key: 'deadline', label: '截止日期', type: 'date' },
        { key: 'next_action', label: '下一步行动' },
        { key: 'waiting_on', label: '等待原因', type: 'textarea' },
        { key: 'follow_up_date', label: '跟进日期', type: 'date' },
        { key: 'status', label: '状态', type: 'select', options: [
          { value: 'active', label: '进行中' },
          { value: 'waiting', label: '等待中' },
          { value: 'done', label: '已完成' },
        ]},
      ]}
      defaultValues={{ status: status || 'active' }}
      listRender={(p) => (
        <div>
          <p className="text-sm font-medium">{p.title}</p>
          {p.next_action && <p className="text-xs text-gray-400 mt-0.5">→ {p.next_action}</p>}
          <Badge className="mt-1">{p.status}</Badge>
        </div>
      )}
    />
  )
}
