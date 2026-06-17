import { Button } from '@/components/ui/button'
import type { PageDescription } from '@/lib/pageDescriptions'
import { PageDescriptionHelp } from '@/components/shared/PageDescriptionHelp'

interface PageHeaderProps {
  title: string
  subtitle?: string
  description?: PageDescription
  onAdd?: () => void
  addLabel?: string
  actions?: React.ReactNode
}

export function PageHeader({ title, subtitle, description, onAdd, addLabel = '新建', actions }: PageHeaderProps) {
  return (
    <div className="px-6 py-4 border-b border-border bg-white">
      <div className="flex items-start justify-between gap-4">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2">
            <h1 className="text-lg font-semibold text-text">{title}</h1>
            {description && <PageDescriptionHelp title={title} description={description} />}
          </div>
          {subtitle && <p className="text-sm text-gray-600 mt-0.5">{subtitle}</p>}
        </div>
        <div className="flex gap-2 shrink-0 pt-0.5">
          {actions}
          {onAdd && <Button onClick={onAdd}>{addLabel}</Button>}
        </div>
      </div>
    </div>
  )
}
