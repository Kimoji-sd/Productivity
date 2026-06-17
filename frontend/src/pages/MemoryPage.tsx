import { CrudPage } from '@/components/shared/CrudPage'
import { pickDescription } from '@/lib/pageDescriptions'
import { queryKeys } from '@/types'
import type { MemoryItem } from '@/types'
import { Badge } from '@/components/ui/badge'

export function MemoryPage() {
  return (
    <CrudPage<MemoryItem>
      title="个人设置"
      subtitle="工作风格、能量、约束与偏好"
      description={pickDescription('memory')}
      apiPath="/memory"
      queryKey={queryKeys.memory}
      fields={[
        { key: 'key', label: '键名' },
        { key: 'value', label: '值', type: 'textarea' },
        { key: 'category', label: '分类', type: 'select', options: [
          { value: 'energy', label: '能量' },
          { value: 'work_style', label: '工作风格' },
          { value: 'constraints', label: '约束' },
          { value: 'preferences', label: '偏好' },
        ]},
      ]}
      listRender={(item) => (
        <div>
          <p className="text-sm font-medium">{item.key}</p>
          <p className="text-xs text-gray-400 mt-0.5 line-clamp-2">{item.value}</p>
          {item.category && <Badge className="mt-1">{item.category}</Badge>}
        </div>
      )}
    />
  )
}
