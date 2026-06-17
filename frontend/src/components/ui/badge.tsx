import { cn } from '@/lib/utils'

export function Badge({ className, children, ...props }: React.HTMLAttributes<HTMLSpanElement>) {
  return (
    <span
      className={cn('inline-flex items-center border border-border px-2 py-0.5 text-xs font-medium text-text bg-surface', className)}
      {...props}
    >
      {children}
    </span>
  )
}
