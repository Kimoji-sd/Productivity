import axios from 'axios'
import { useState, useRef, useEffect } from 'react'
import { Send } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/input'
import { useChat, useConfirmDeletes, useQuickQueries, useSituations } from '@/hooks/useApi'
import type { ChatMessage, QuickQueryOption } from '@/types'
import {
  Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle,
} from '@/components/ui/dialog'

interface Props {
  onModulesUpdated: (modules: string[]) => void
}

export function AIChatPanel({ onModulesUpdated }: Props) {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [input, setInput] = useState('')
  const [situation, setSituation] = useState('')
  const [pendingDeletes, setPendingDeletes] = useState<Record<string, unknown>[]>([])
  const bottomRef = useRef<HTMLDivElement>(null)
  const chat = useChat(onModulesUpdated)
  const confirmDel = useConfirmDeletes()
  const { data: situations = [] } = useSituations()
  const { data: quickQueries = [] } = useQuickQueries()

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const sendMessage = async (text: string, quickQuery?: string | null) => {
    const trimmed = text.trim()
    if (!trimmed || chat.isPending) return
    const userMsg: ChatMessage = { role: 'user', content: trimmed }
    const history = [...messages, userMsg]
    setMessages(history)
    setInput('')

    try {
      const res = await chat.mutateAsync({
        message: trimmed,
        history: messages,
        situation: situation || null,
        quickQuery: quickQuery || null,
      })
      setMessages((prev) => [...prev, { role: 'assistant', content: res.reply }])
      if (res.pending_deletes && res.pending_deletes.length > 0) {
        setPendingDeletes(res.pending_deletes)
      }
    } catch (err) {
      const detail =
        axios.isAxiosError(err) && err.response?.data?.detail
          ? String(err.response.data.detail)
          : axios.isAxiosError(err) && err.code === 'ECONNABORTED'
            ? '请求超时，AI 仍在处理中，请稍后重试。'
            : '请求失败，请检查后端是否运行。'
      setMessages((prev) => [...prev, { role: 'assistant', content: detail }])
    }
  }

  const send = () => sendMessage(input)

  const sendPreset = (query: QuickQueryOption) => {
    sendMessage(query.message, query.id)
  }

  const handleConfirmDelete = async () => {
    await confirmDel.mutateAsync(pendingDeletes)
    setPendingDeletes([])
    setMessages((prev) => [...prev, { role: 'assistant', content: '已确认执行删除操作。' }])
  }

  return (
    <>
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 && quickQueries.length > 0 && (
          <div className="text-sm mt-4">
            <p className="text-gray-500 mb-2">预设问题</p>
            <div className="flex flex-wrap gap-1.5">
              {quickQueries.map((q) => (
                <button
                  key={q.id}
                  type="button"
                  onClick={() => sendPreset(q)}
                  disabled={chat.isPending}
                  className="px-2.5 py-1 text-xs border border-border bg-surface text-text hover:border-primary hover:text-primary transition-colors disabled:opacity-50"
                >
                  {q.label}
                </button>
              ))}
            </div>
          </div>
        )}
        {messages.map((msg, i) => (
          <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div
              className={`max-w-[85%] px-3 py-2 text-sm ${
                msg.role === 'user'
                  ? 'bg-primary text-white'
                  : 'bg-surface border border-border text-text'
              }`}
            >
              {msg.content}
            </div>
          </div>
        ))}
        {chat.isPending && (
          <div className="text-xs text-gray-400 animate-pulse">AI 思考中...</div>
        )}
        <div ref={bottomRef} />
      </div>

      <div className="p-3 border-t border-border space-y-2">
        {messages.length > 0 && quickQueries.length > 0 && (
          <div className="flex flex-wrap gap-1 max-h-16 overflow-y-auto">
            {quickQueries.map((q) => (
              <button
                key={q.id}
                type="button"
                onClick={() => sendPreset(q)}
                disabled={chat.isPending}
                className="px-2 py-0.5 text-[11px] border border-border bg-surface text-gray-500 hover:border-primary hover:text-primary transition-colors disabled:opacity-50"
              >
                {q.label}
              </button>
            ))}
          </div>
        )}
        <div className="flex gap-2 items-end">
          <select
            id="chat-situation"
            aria-label="情景模式"
            title="情景模式"
            className="flex-[1] min-w-0 min-h-[60px] border border-border bg-white px-2 text-xs self-stretch"
            value={situation}
            onChange={(e) => setSituation(e.target.value)}
            disabled={chat.isPending}
          >
            <option value="">自动匹配</option>
            {situations.map((s) => (
              <option key={s.id} value={s.id}>{s.label}</option>
            ))}
          </select>
          <Textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send() } }}
            placeholder="描述你的需求..."
            className="min-h-[60px] resize-none flex-[4] min-w-0"
          />
          <Button onClick={send} disabled={chat.isPending || !input.trim()} size="icon" className="shrink-0 self-end">
            <Send size={16} />
          </Button>
        </div>
      </div>

      <Dialog open={pendingDeletes.length > 0} onOpenChange={() => setPendingDeletes([])}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>确认删除</DialogTitle>
            <DialogDescription>
              AI 请求删除 {pendingDeletes.length} 条记录，是否确认？
            </DialogDescription>
          </DialogHeader>
          <div className="flex gap-2 justify-end mt-4">
            <Button variant="outline" onClick={() => setPendingDeletes([])}>取消</Button>
            <Button variant="destructive" onClick={handleConfirmDelete}>确认删除</Button>
          </div>
        </DialogContent>
      </Dialog>
    </>
  )
}
