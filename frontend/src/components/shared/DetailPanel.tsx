import { Button } from '@/components/ui/button'
import { Input, Textarea } from '@/components/ui/input'

export interface FieldDef {
  key: string
  label: string
  type?: 'text' | 'textarea' | 'date' | 'select'
  options?: { value: string; label: string }[]
}

interface DetailPanelProps {
  title: string
  fields: FieldDef[]
  values: Record<string, string>
  onChange: (key: string, value: string) => void
  onSave: () => void
  onDelete?: () => void
  saving?: boolean
}

export function DetailPanel({ title, fields, values, onChange, onSave, onDelete, saving }: DetailPanelProps) {
  return (
    <div className="flex-1 bg-white p-6 overflow-y-auto">
      <h2 className="text-sm font-semibold mb-4">{title}</h2>
      <div className="space-y-4 max-w-lg">
        {fields.map((f) => (
          <div key={f.key}>
            <label className="text-xs text-gray-500 mb-1 block">{f.label}</label>
            {f.type === 'textarea' ? (
              <Textarea value={values[f.key] || ''} onChange={(e) => onChange(f.key, e.target.value)} />
            ) : f.type === 'select' ? (
              <select
                className="flex h-9 w-full border border-border bg-white px-3 text-sm"
                value={values[f.key] || ''}
                onChange={(e) => onChange(f.key, e.target.value)}
              >
                <option value="">—</option>
                {f.options?.map((o) => (
                  <option key={o.value} value={o.value}>{o.label}</option>
                ))}
              </select>
            ) : (
              <Input
                type={f.type === 'date' ? 'date' : 'text'}
                value={values[f.key] || ''}
                onChange={(e) => onChange(f.key, e.target.value)}
              />
            )}
          </div>
        ))}
      </div>
      <div className="flex gap-2 mt-6">
        <Button onClick={onSave} disabled={saving}>{saving ? '保存中...' : '保存'}</Button>
        {onDelete && (
          <Button variant="destructive" onClick={onDelete}>删除</Button>
        )}
      </div>
    </div>
  )
}
