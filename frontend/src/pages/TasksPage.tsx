import { useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { PageHeader } from '@/components/shared/PageHeader'
import { pickDescription } from '@/lib/pageDescriptions'
import { ListPanel } from '@/components/shared/ListPanel'
import { DetailPanel } from '@/components/shared/DetailPanel'
import { Tabs, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription } from '@/components/ui/dialog'
import { Button } from '@/components/ui/button'
import { fetchList, createItem, updateItem, deleteItem } from '@/lib/api'
import { queryKeys } from '@/types'
import type { Task } from '@/types'
import { cn } from '@/lib/utils'

const LIST_TYPES = [
  { value: 'next_actions', label: '下一步行动' },
  { value: 'this_week', label: '本周任务' },
  { value: 'waiting', label: '等待他人' },
  { value: 'done', label: '已完成' },
]

const priorityBorder: Record<string, string> = {
  must_ship: 'border-l-primary',
  important: 'border-l-gray-400',
}

const taskFields = [
  { key: 'title', label: '标题' },
  { key: 'priority', label: '优先级', type: 'select' as const, options: [
    { value: 'must_ship', label: '必交付' },
    { value: 'important', label: '重要' },
    { value: 'flexible', label: '灵活' },
  ]},
  { key: 'due_date', label: '截止日期', type: 'date' as const },
  { key: 'energy_required', label: '能量需求', type: 'select' as const, options: [
    { value: 'high', label: '高' },
    { value: 'medium', label: '中' },
    { value: 'low', label: '低' },
  ]},
  { key: 'waiting_on', label: '等待原因', type: 'textarea' as const },
  { key: 'list_type', label: '列表', type: 'select' as const, options: LIST_TYPES },
]

export function TasksPage() {
  const [params, setParams] = useSearchParams()
  const listType = params.get('list') || 'next_actions'
  const [view, setView] = useState<'list' | 'kanban'>('list')
  const qc = useQueryClient()

  const { data: tasks = [] } = useQuery({
    queryKey: queryKeys.tasks(listType),
    queryFn: () => fetchList<Task>('/tasks', { list_type: listType }),
  })

  const [selected, setSelected] = useState<Task | null>(null)
  const [values, setValues] = useState<Record<string, string>>({})
  const [isNew, setIsNew] = useState(false)
  const [deleteOpen, setDeleteOpen] = useState(false)

  const invalidate = () => qc.invalidateQueries({ queryKey: ['tasks'] })

  const saveMutation = useMutation({
    mutationFn: async () => {
      const body: Record<string, unknown> = { ...values, list_type: values.list_type || listType }
      if (isNew) return createItem<Task>('/tasks', body)
      return updateItem<Task>(`/tasks/${selected!.id}`, body)
    },
    onSuccess: (item) => { invalidate(); setSelected(item); setIsNew(false) },
  })

  const deleteMutation = useMutation({
    mutationFn: () => deleteItem(`/tasks/${selected!.id}`),
    onSuccess: () => { invalidate(); setSelected(null); setDeleteOpen(false) },
  })

  const toggleDone = useMutation({
    mutationFn: (task: Task) => updateItem(`/tasks/${task.id}`, {
      list_type: task.list_type === 'done' ? 'next_actions' : 'done',
      completed_at: task.list_type === 'done' ? null : new Date().toISOString(),
    }),
    onSuccess: invalidate,
  })

  const kanbanCols = [
    { key: 'next_actions', label: '待开始' },
    { key: 'this_week', label: '进行中' },
    { key: 'done', label: '已完成' },
  ]

  const { data: allTasks = [] } = useQuery({
    queryKey: ['tasks', 'all'],
    queryFn: () => fetchList<Task>('/tasks'),
    enabled: view === 'kanban',
  })

  return (
    <div className="flex flex-col min-h-screen">
      <PageHeader
        title="任务"
        subtitle={LIST_TYPES.find((t) => t.value === listType)?.label}
        description={pickDescription('tasks', listType)}
        onAdd={() => { setIsNew(true); setSelected(null); setValues({ list_type: listType }) }}
        actions={
          <div className="flex gap-1 border border-border">
            <button
              className={cn('px-3 py-1.5 text-xs', view === 'list' && 'bg-surface text-primary')}
              onClick={() => setView('list')}
            >列表</button>
            <button
              className={cn('px-3 py-1.5 text-xs', view === 'kanban' && 'bg-surface text-primary')}
              onClick={() => setView('kanban')}
            >看板</button>
          </div>
        }
      />

      {view === 'list' ? (
        <>
          <Tabs value={listType} onValueChange={(v) => setParams({ list: v })} className="px-6 pt-4">
            <TabsList>
              {LIST_TYPES.map((t) => (
                <TabsTrigger key={t.value} value={t.value}>{t.label}</TabsTrigger>
              ))}
            </TabsList>
          </Tabs>
          <div className="flex flex-1">
            <ListPanel
              className="w-[60%]"
              items={tasks}
              selectedId={selected?.id}
              onSelect={(t) => {
                setSelected(t); setIsNew(false)
                const v: Record<string, string> = {}
                taskFields.forEach((f) => { v[f.key] = String(t[f.key as keyof Task] ?? '') })
                setValues(v)
              }}
              renderItem={(t) => (
                <div className={cn('border-l-2 pl-2', priorityBorder[t.priority || ''] || 'border-l-transparent')}>
                  <div className="flex items-center gap-2">
                    <input
                      type="checkbox"
                      checked={t.list_type === 'done'}
                      onChange={(e) => { e.stopPropagation(); toggleDone.mutate(t) }}
                      className="accent-primary"
                    />
                    <span className={cn('text-sm', t.list_type === 'done' && 'line-through text-gray-400')}>{t.title}</span>
                  </div>
                </div>
              )}
            />
            {(selected || isNew) ? (
              <DetailPanel
                title={isNew ? '新建任务' : '编辑任务'}
                fields={taskFields}
                values={values}
                onChange={(k, v) => setValues((p) => ({ ...p, [k]: v }))}
                onSave={() => saveMutation.mutate()}
                onDelete={!isNew ? () => setDeleteOpen(true) : undefined}
                saving={saveMutation.isPending}
              />
            ) : (
              <div className="flex-1 flex items-center justify-center text-sm text-gray-400 bg-white">选择任务</div>
            )}
          </div>
        </>
      ) : (
        <div className="flex gap-4 p-6 flex-1">
          {kanbanCols.map((col) => (
            <div key={col.key} className="flex-1 bg-white border border-border min-h-[400px]">
              <div className="px-3 py-2 border-b border-border text-sm font-medium bg-surface">{col.label}</div>
              <div className="p-2 space-y-2">
                {allTasks.filter((t) => t.list_type === col.key).map((t) => (
                  <div
                    key={t.id}
                    className={cn('p-2 border border-border text-sm cursor-pointer hover:bg-surface border-l-2', priorityBorder[t.priority || ''] || 'border-l-transparent')}
                    onClick={() => { setSelected(t); setView('list'); setParams({ list: col.key }) }}
                  >
                    {t.title}
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}

      <Dialog open={deleteOpen} onOpenChange={setDeleteOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>确认删除</DialogTitle>
            <DialogDescription>确定删除此任务？</DialogDescription>
          </DialogHeader>
          <div className="flex gap-2 justify-end mt-4">
            <Button variant="outline" onClick={() => setDeleteOpen(false)}>取消</Button>
            <Button variant="destructive" onClick={() => deleteMutation.mutate()}>删除</Button>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  )
}
