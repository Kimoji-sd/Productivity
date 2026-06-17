import { useEffect, useState } from 'react'
import { NavLink, useLocation } from 'react-router-dom'
import {
  LayoutDashboard, Inbox, Target, FolderKanban, CheckSquare, RefreshCw,
  Calendar, FileText, Handshake, Brain, Sunrise, Lightbulb, Settings,
  ChevronDown, ChevronRight,
} from 'lucide-react'
import { cn } from '@/lib/utils'

interface NavItem {
  to: string
  label: string
  icon: React.ReactNode
  children?: { to: string; label: string }[]
}

const navItems: NavItem[] = [
  { to: '/', label: '仪表盘', icon: <LayoutDashboard size={16} /> },
  { to: '/inbox', label: '捕获收件箱', icon: <Inbox size={16} /> },
  {
    to: '/goals',
    label: '目标',
    icon: <Target size={16} />,
    children: [
      { to: '/goals?status=active', label: '活跃目标' },
      { to: '/goals?status=someday', label: '暂缓目标' },
    ],
  },
  {
    to: '/projects',
    label: '项目',
    icon: <FolderKanban size={16} />,
    children: [
      { to: '/projects?status=active', label: '进行中' },
      { to: '/projects?status=waiting', label: '等待中' },
    ],
  },
  {
    to: '/tasks',
    label: '任务',
    icon: <CheckSquare size={16} />,
    children: [
      { to: '/tasks?list=next_actions', label: '下一步行动' },
      { to: '/tasks?list=this_week', label: '本周任务' },
      { to: '/tasks?list=waiting', label: '等待他人' },
      { to: '/tasks?list=done', label: '已完成' },
    ],
  },
  {
    to: '/habits',
    label: '习惯',
    icon: <RefreshCw size={16} />,
    children: [
      { to: '/habits?status=active', label: '活跃习惯' },
      { to: '/habits?view=friction', label: '摩擦记录' },
    ],
  },
  {
    to: '/planning',
    label: '规划',
    icon: <Calendar size={16} />,
    children: [
      { to: '/planning?tab=daily', label: '每日计划' },
      { to: '/planning?tab=weekly', label: '每周计划' },
      { to: '/planning?tab=focus', label: '专注块' },
    ],
  },
  {
    to: '/reviews',
    label: '回顾',
    icon: <FileText size={16} />,
    children: [
      { to: '/reviews?tab=weekly', label: '每周回顾' },
      { to: '/reviews?tab=monthly', label: '每月回顾' },
    ],
  },
  {
    to: '/commitments',
    label: '承诺',
    icon: <Handshake size={16} />,
    children: [
      { to: '/commitments?type=promise', label: '对他人的承诺' },
      { to: '/commitments?type=delegated', label: '已委托' },
    ],
  },
  {
    to: '/focus',
    label: '专注',
    icon: <Brain size={16} />,
    children: [
      { to: '/focus?tab=sessions', label: '深度工作记录' },
      { to: '/focus?tab=distractions', label: '干扰日志' },
    ],
  },
  {
    to: '/routines',
    label: '日常程序',
    icon: <Sunrise size={16} />,
    children: [
      { to: '/routines?type=morning', label: '早晨启动' },
      { to: '/routines?type=shutdown', label: '关机程序' },
    ],
  },
  { to: '/someday', label: '暂存想法', icon: <Lightbulb size={16} /> },
  { to: '/memory', label: '个人设置', icon: <Settings size={16} /> },
]

interface SidebarProps {
  updatedModules: Set<string>
}

const moduleRouteMap: Record<string, string> = {
  goals: '/goals',
  projects: '/projects',
  tasks: '/tasks',
  habits: '/habits',
  planning: '/planning',
  reviews: '/reviews',
  commitments: '/commitments',
  focus: '/focus',
  routines: '/routines',
  inbox: '/inbox',
  someday: '/someday',
  memory: '/memory',
}

function isChildActive(pathname: string, search: string, childTo: string): boolean {
  const [path, query] = childTo.split('?')
  if (pathname !== path) return false
  if (!query) return true
  const expected = new URLSearchParams(query)
  const current = new URLSearchParams(search)
  for (const [key, value] of expected.entries()) {
    if (current.get(key) !== value) return false
  }
  return true
}

function isParentActive(pathname: string, search: string, item: NavItem): boolean {
  if (item.to === '/') return pathname === '/'
  if (pathname !== item.to) return false
  if (!item.children?.length) return true
  return !item.children.some((child) => isChildActive(pathname, search, child.to))
}

function getInitiallyExpanded(pathname: string, search: string): Set<string> {
  const expanded = new Set<string>()
  navItems.forEach((item) => {
    if (!item.children) return
    const childActive = item.children.some((child) => isChildActive(pathname, search, child.to))
    if (childActive || pathname === item.to) expanded.add(item.to)
  })
  return expanded
}

export function Sidebar({ updatedModules }: SidebarProps) {
  const location = useLocation()
  const [expanded, setExpanded] = useState<Set<string>>(() =>
    getInitiallyExpanded(location.pathname, location.search)
  )

  useEffect(() => {
    setExpanded((prev) => {
      const next = new Set(prev)
      navItems.forEach((item) => {
        if (!item.children) return
        const childActive = item.children.some((child) =>
          isChildActive(location.pathname, location.search, child.to)
        )
        if (childActive || location.pathname === item.to) next.add(item.to)
      })
      return next
    })
  }, [location.pathname, location.search])

  const toggleExpanded = (to: string) => {
    setExpanded((prev) => {
      const next = new Set(prev)
      if (next.has(to)) next.delete(to)
      else next.add(to)
      return next
    })
  }

  const hasUpdateBadge = (to: string) =>
    Object.entries(moduleRouteMap).some(([mod, route]) => route === to && updatedModules.has(mod))

  return (
    <aside className="w-60 min-h-screen bg-navy text-white flex flex-col shrink-0">
      <div className="px-5 py-5 border-b border-white/10">
        <h1 className="text-base font-semibold tracking-wide">Productivity OS</h1>
        <p className="text-xs text-white/50 mt-1">AI 驱动的生产力系统</p>
      </div>
      <nav className="flex-1 overflow-y-auto py-3">
        {navItems.map((item) => {
          const isExpanded = expanded.has(item.to)
          const parentActive = isParentActive(location.pathname, location.search, item)

          if (!item.children) {
            return (
              <div key={item.to} className="mb-1">
                <NavLink
                  to={item.to}
                  end={item.to === '/'}
                  className={({ isActive }) =>
                    cn(
                      'flex items-center gap-2.5 px-5 py-2 text-sm text-white/70 hover:text-white hover:bg-white/5 transition-colors relative',
                      isActive && 'text-white bg-white/10 border-r-2 border-primary'
                    )
                  }
                >
                  {item.icon}
                  <span>{item.label}</span>
                  {hasUpdateBadge(item.to) && (
                    <span className="absolute right-4 w-1.5 h-1.5 rounded-full bg-primary" />
                  )}
                </NavLink>
              </div>
            )
          }

          return (
            <div key={item.to} className="mb-1">
              <div
                className={cn(
                  'flex items-center text-sm text-white/70 hover:text-white hover:bg-white/5 transition-colors relative',
                  parentActive && 'text-white bg-white/10 border-r-2 border-primary'
                )}
              >
                <button
                  type="button"
                  onClick={() => toggleExpanded(item.to)}
                  className="flex items-center justify-center w-8 h-9 shrink-0 text-white/50 hover:text-white"
                  aria-label={isExpanded ? `收起${item.label}` : `展开${item.label}`}
                  aria-expanded={isExpanded}
                >
                  {isExpanded ? <ChevronDown size={14} /> : <ChevronRight size={14} />}
                </button>
                <NavLink
                  to={item.to}
                  className="flex flex-1 items-center gap-2.5 py-2 pr-5 min-w-0"
                >
                  {item.icon}
                  <span className="truncate">{item.label}</span>
                </NavLink>
                {hasUpdateBadge(item.to) && (
                  <span className="absolute right-4 w-1.5 h-1.5 rounded-full bg-primary" />
                )}
              </div>
              {isExpanded && (
                <div className="ml-9 border-l border-white/10">
                  {item.children.map((child) => (
                    <NavLink
                      key={child.to}
                      to={child.to}
                      className={() =>
                        cn(
                          'block px-3 py-1.5 text-xs text-white/40 hover:text-white/80 transition-colors',
                          isChildActive(location.pathname, location.search, child.to) && 'text-primary'
                        )
                      }
                    >
                      {child.label}
                    </NavLink>
                  ))}
                </div>
              )}
            </div>
          )
        })}
      </nav>
    </aside>
  )
}
