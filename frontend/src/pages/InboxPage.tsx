import { CrudPage } from '@/components/shared/CrudPage'
import { pickDescription } from '@/lib/pageDescriptions'
import { queryKeys } from '@/types'
import type { InboxItem } from '@/types'
import { Badge } from '@/components/ui/badge'

export function InboxPage() {
  return (
    <CrudPage<InboxItem>
      title="捕获收件箱"
      subtitle="快速捕获，稍后分流"
      description={pickDescription('inbox')}
      apiPath="/inbox"
      queryKey={queryKeys.inbox}
      fields={[
        { key: 'raw_content', label: '内容', type: 'textarea' },
        { key: 'triage_status', label: '分流状态', type: 'select', options: [
          { value: 'uncategorized', label: '未分类' },
          { value: 'moved_to_goal', label: '已移至目标' },
          { value: 'moved_to_project', label: '已移至项目' },
          { value: 'moved_to_task', label: '已移至任务' },
          { value: 'someday', label: '暂存' },
        ]},
      ]}
      defaultValues={{ triage_status: 'uncategorized' }}
      listRender={(item) => (
        <div>
          <p className="text-sm">{item.raw_content}</p>
          <Badge className="mt-1">{item.triage_status}</Badge>
        </div>
      )}
    />
  )
}
