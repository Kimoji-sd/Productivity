import { useSearchParams } from 'react-router-dom'
import { CrudPage } from '@/components/shared/CrudPage'
import { pickDescription } from '@/lib/pageDescriptions'
import { queryKeys } from '@/types'
import type { Commitment } from '@/types'
import { Badge } from '@/components/ui/badge'

export function CommitmentsPage() {
  const [params] = useSearchParams()
  const type = params.get('type') || undefined

  return (
    <CrudPage<Commitment>
      title="承诺"
      apiPath="/commitments"
      queryKey={queryKeys.commitments(type)}
      filterParam={{ key: 'commitment_type', queryKey: 'type' }}
      description={pickDescription('commitments', type || 'promise')}
      fields={[
        { key: 'content', label: '内容', type: 'textarea' },
        { key: 'target_person', label: '对象' },
        { key: 'delegated_to', label: '委托给' },
        { key: 'deadline', label: '截止日期', type: 'date' },
        { key: 'check_in_date', label: '检查日期', type: 'date' },
        { key: 'commitment_type', label: '类型', type: 'select', options: [
          { value: 'promise', label: '承诺' },
          { value: 'delegated', label: '已委托' },
        ]},
        { key: 'status', label: '状态', type: 'select', options: [
          { value: 'pending', label: '待完成' },
          { value: 'fulfilled', label: '已完成' },
          { value: 'broken', label: '已违约' },
        ]},
      ]}
      defaultValues={{ commitment_type: type || 'promise', status: 'pending' }}
      listRender={(c) => (
        <div>
          <p className="text-sm">{c.content}</p>
          <div className="flex gap-2 mt-1">
            <Badge>{c.commitment_type}</Badge>
            <Badge>{c.status}</Badge>
            {c.deadline && <span className="text-xs text-gray-400">{c.deadline}</span>}
          </div>
        </div>
      )}
    />
  )
}
