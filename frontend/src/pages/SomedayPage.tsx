import { CrudPage } from '@/components/shared/CrudPage'
import { pickDescription } from '@/lib/pageDescriptions'
import { queryKeys } from '@/types'
import type { SomedayIdea } from '@/types'
import { Badge } from '@/components/ui/badge'

export function SomedayPage() {
  return (
    <CrudPage<SomedayIdea>
      title="暂存想法"
      description={pickDescription('someday')}
      apiPath="/someday"
      queryKey={queryKeys.someday}
      fields={[
        { key: 'content', label: '内容', type: 'textarea' },
        { key: 'category', label: '分类', type: 'select', options: [
          { value: 'idea', label: '想法' },
          { value: 'opportunity', label: '机会' },
          { value: 'maybe_later', label: '以后再说' },
        ]},
      ]}
      defaultValues={{ category: 'idea' }}
      listRender={(item) => (
        <div>
          <p className="text-sm">{item.content}</p>
          <Badge className="mt-1">{item.category}</Badge>
        </div>
      )}
    />
  )
}
