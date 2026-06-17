import { useEffect, useRef, useState } from 'react'
import { CircleHelp } from 'lucide-react'
import { cn } from '@/lib/utils'
import type { PageDescription } from '@/lib/pageDescriptions'

interface PageDescriptionHelpProps {
  title: string
  description: PageDescription
}

export function PageDescriptionHelp({ title, description }: PageDescriptionHelpProps) {
  const [open, setOpen] = useState(false)
  const containerRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (!open) return
    const handleClickOutside = (event: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(event.target as Node)) {
        setOpen(false)
      }
    }
    const handleEscape = (event: KeyboardEvent) => {
      if (event.key === 'Escape') setOpen(false)
    }
    document.addEventListener('mousedown', handleClickOutside)
    document.addEventListener('keydown', handleEscape)
    return () => {
      document.removeEventListener('mousedown', handleClickOutside)
      document.removeEventListener('keydown', handleEscape)
    }
  }, [open])

  return (
    <div ref={containerRef} className="relative inline-flex">
      <button
        type="button"
        onClick={() => setOpen((prev) => !prev)}
        className={cn(
          'inline-flex items-center justify-center w-5 h-5 text-gray-400 hover:text-primary transition-colors',
          open && 'text-primary'
        )}
        aria-label={`查看${title}版块说明`}
        aria-expanded={open}
      >
        <CircleHelp size={16} strokeWidth={1.75} />
      </button>
      {open && (
        <div
          role="dialog"
          aria-label={`${title}版块说明`}
          className="absolute left-0 top-full mt-2 z-50 w-[min(22rem,calc(100vw-3rem))] border border-border bg-white p-4"
        >
          <p className="text-xs font-semibold text-text mb-2">版块说明</p>
          <div className="space-y-2 text-xs text-gray-500 leading-relaxed">
            <p>
              <span className="font-medium text-gray-600">用途：</span>
              {description.purpose}
            </p>
            <p>
              <span className="font-medium text-gray-600">使用说明：</span>
              {description.usage}
            </p>
          </div>
        </div>
      )}
    </div>
  )
}
