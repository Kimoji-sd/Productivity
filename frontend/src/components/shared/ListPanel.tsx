import { cn } from '@/lib/utils'

interface ListPanelProps<T extends { id: number }> {
  items: T[]
  selectedId?: number
  onSelect: (item: T) => void
  renderItem: (item: T) => React.ReactNode
  emptyText?: string
  className?: string
}

export function ListPanel<T extends { id: number }>({
  items, selectedId, onSelect, renderItem, emptyText = '暂无数据', className,
}: ListPanelProps<T>) {
  return (
    <div className={cn('border-r border-border bg-white overflow-y-auto', className)}>
      {items.length === 0 ? (
        <div className="p-8 text-center text-sm text-gray-400">{emptyText}</div>
      ) : (
        items.map((item) => (
          <button
            key={item.id}
            onClick={() => onSelect(item)}
            className={cn(
              'w-full text-left px-4 py-3 border-b border-border hover:bg-surface transition-colors',
              selectedId === item.id && 'bg-surface border-l-2 border-l-primary'
            )}
          >
            {renderItem(item)}
          </button>
        ))
      )}
    </div>
  )
}
