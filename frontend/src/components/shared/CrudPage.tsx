import { useState, useEffect } from 'react'
import { useSearchParams } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { PageHeader } from '@/components/shared/PageHeader'
import { ListPanel } from '@/components/shared/ListPanel'
import { DetailPanel, type FieldDef } from '@/components/shared/DetailPanel'
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription } from '@/components/ui/dialog'
import { Button } from '@/components/ui/button'
import { fetchList, createItem, updateItem, deleteItem } from '@/lib/api'
import type { PageDescription } from '@/lib/pageDescriptions'

interface CrudPageConfig<T extends { id: number }> {
  title: string
  subtitle?: string
  description?: PageDescription
  apiPath: string
  queryKey: readonly unknown[]
  fields: FieldDef[]
  listRender: (item: T) => React.ReactNode
  defaultValues?: Record<string, string>
  filterParam?: { key: string; queryKey: string }
  emptyText?: string
}

export function CrudPage<T extends { id: number }>(config: CrudPageConfig<T>) {
  const [searchParams] = useSearchParams()
  const filterValue = config.filterParam ? searchParams.get(config.filterParam.queryKey) || undefined : undefined
  const qc = useQueryClient()

  const params = config.filterParam && filterValue
    ? { [config.filterParam.key]: filterValue }
    : undefined

  const { data: items = [], isLoading } = useQuery({
    queryKey: [...config.queryKey, filterValue],
    queryFn: () => fetchList<T>(config.apiPath, params as Record<string, string>),
  })

  const [selected, setSelected] = useState<T | null>(null)
  const [values, setValues] = useState<Record<string, string>>({})
  const [isNew, setIsNew] = useState(false)
  const [deleteOpen, setDeleteOpen] = useState(false)

  useEffect(() => {
    if (selected) {
      const v: Record<string, string> = {}
      config.fields.forEach((f) => {
        const val = (selected as Record<string, unknown>)[f.key]
        v[f.key] = val != null ? String(val) : ''
      })
      setValues(v)
    }
  }, [selected])

  const invalidate = () => qc.invalidateQueries({ queryKey: config.queryKey as string[] })

  const saveMutation = useMutation({
    mutationFn: async () => {
      const body: Record<string, unknown> = {}
      config.fields.forEach((f) => {
        if (values[f.key]) body[f.key] = values[f.key]
      })
      if (isNew) {
        if (config.filterParam && filterValue) body[config.filterParam.key] = filterValue
        return createItem<T>(config.apiPath, body)
      }
      return updateItem<T>(`${config.apiPath}/${selected!.id}`, body)
    },
    onSuccess: (item) => {
      invalidate()
      setSelected(item)
      setIsNew(false)
    },
  })

  const deleteMutation = useMutation({
    mutationFn: () => deleteItem(`${config.apiPath}/${selected!.id}`),
    onSuccess: () => {
      invalidate()
      setSelected(null)
      setDeleteOpen(false)
    },
  })

  const startNew = () => {
    setIsNew(true)
    setSelected(null)
    setValues({ ...config.defaultValues, ...(config.filterParam && filterValue ? { [config.filterParam.key]: filterValue } : {}) })
  }

  return (
    <div className="flex flex-col h-full min-h-screen">
      <PageHeader title={config.title} subtitle={config.subtitle} description={config.description} onAdd={startNew} />
      <div className="flex flex-1 min-h-0">
        <ListPanel
          className="w-[60%]"
          items={items}
          selectedId={selected?.id}
          onSelect={(item) => { setSelected(item); setIsNew(false) }}
          renderItem={config.listRender}
          emptyText={isLoading ? '加载中...' : config.emptyText}
        />
        {(selected || isNew) ? (
          <DetailPanel
            title={isNew ? '新建' : '编辑'}
            fields={config.fields.filter((f) => f.key !== config.filterParam?.key || isNew)}
            values={values}
            onChange={(k, v) => setValues((prev) => ({ ...prev, [k]: v }))}
            onSave={() => saveMutation.mutate()}
            onDelete={!isNew ? () => setDeleteOpen(true) : undefined}
            saving={saveMutation.isPending}
          />
        ) : (
          <div className="flex-1 flex items-center justify-center text-sm text-gray-400 bg-white">
            选择一项或点击「新建」
          </div>
        )}
      </div>

      <Dialog open={deleteOpen} onOpenChange={setDeleteOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>确认删除</DialogTitle>
            <DialogDescription>此操作不可撤销，确定要删除吗？</DialogDescription>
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
