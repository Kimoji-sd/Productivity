import { useState } from 'react'
import { Outlet } from 'react-router-dom'
import { MessageCircle, X } from 'lucide-react'
import { Sidebar } from './Sidebar'
import { AIChatPanel } from './AIChatPanel'
import { cn } from '@/lib/utils'

export function AppLayout() {
  const [chatOpen, setChatOpen] = useState(false)
  const [updatedModules, setUpdatedModules] = useState<Set<string>>(new Set())

  const handleModulesUpdated = (modules: string[]) => {
    setUpdatedModules((prev) => {
      const next = new Set(prev)
      modules.forEach((m) => next.add(m))
      return next
    })
  }

  const clearModuleBadge = (mod: string) => {
    setUpdatedModules((prev) => {
      const next = new Set(prev)
      next.delete(mod)
      return next
    })
  }

  return (
    <div className="flex min-h-screen">
      <Sidebar updatedModules={updatedModules} />
      <main className="flex-1 bg-surface min-h-screen overflow-auto">
        <Outlet context={{ clearModuleBadge }} />
      </main>

      <button
        onClick={() => setChatOpen(true)}
        className={cn(
          'fixed bottom-6 right-6 z-40 w-12 h-12 rounded-full bg-primary text-white flex items-center justify-center hover:bg-primary/90 transition-all',
          chatOpen && 'scale-0 opacity-0'
        )}
        aria-label="打开 AI 管家"
      >
        <MessageCircle size={22} />
        <span className="absolute top-0 right-0 w-2.5 h-2.5 bg-green-400 rounded-full border-2 border-white" />
      </button>

      <div
        className={cn(
          'fixed top-0 right-0 h-full w-1/2 min-w-[360px] bg-white border-l border-border z-50 transition-transform duration-300 flex flex-col',
          chatOpen ? 'translate-x-0' : 'translate-x-full'
        )}
      >
        <div className="flex items-center justify-between px-4 py-3 border-b border-border">
          <div>
            <h2 className="text-sm font-semibold">AI 管家</h2>
            <p className="text-xs text-gray-500">自然语言操作你的生产力系统</p>
          </div>
          <button onClick={() => setChatOpen(false)} className="p-1 hover:bg-surface">
            <X size={18} />
          </button>
        </div>
        <AIChatPanel onModulesUpdated={handleModulesUpdated} />
      </div>
      {chatOpen && (
        <div className="fixed inset-0 bg-black/10 z-40" onClick={() => setChatOpen(false)} />
      )}
    </div>
  )
}
