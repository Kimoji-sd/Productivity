import { useSearchParams } from 'react-router-dom'
import { CrudPage } from '@/components/shared/CrudPage'
import { pickDescription } from '@/lib/pageDescriptions'
import { queryKeys } from '@/types'
import type { Routine } from '@/types'
import { Badge } from '@/components/ui/badge'

export function RoutinesPage() {
  const [params] = useSearchParams()
  const type = params.get('type') || undefined

  return (
    <CrudPage<Routine>
      title="日常程序"
      subtitle={type === 'shutdown' ? '关机程序' : '早晨启动'}
      description={pickDescription('routines', type || 'morning')}
      apiPath="/routines"
      queryKey={queryKeys.routines(type)}
      filterParam={{ key: 'type', queryKey: 'type' }}
      fields={[
        { key: 'type', label: '类型', type: 'select', options: [
          { value: 'morning', label: '早晨启动' },
          { value: 'shutdown', label: '关机程序' },
        ]},
        { key: 'step_order', label: '步骤顺序' },
        { key: 'content', label: '内容', type: 'textarea' },
      ]}
      defaultValues={{ type: type || 'morning', step_order: '1' }}
      listRender={(r) => (
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs text-gray-400">#{r.step_order}</span>
            <p className="text-sm">{r.content}</p>
          </div>
          <Badge className="mt-1">{r.type}</Badge>
        </div>
      )}
    />
  )
}
