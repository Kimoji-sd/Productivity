import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar, PieChart, Pie, Cell } from 'recharts'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import type { DashboardData } from '@/types'

const COLORS = ['#3B5DF6', '#1A1F36', '#9CA3AF']

export function BurndownChart({ data }: { data: DashboardData['charts']['burndown'] }) {
  const merged = data.planned.map((p, i) => ({
    date: p.date.slice(5),
    planned: p.count,
    actual: data.actual[i]?.count ?? 0,
  }))
  return (
    <Card>
      <CardHeader><CardTitle>本周任务燃尽图</CardTitle></CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={180}>
          <LineChart data={merged}>
            <CartesianGrid strokeDasharray="3 3" stroke="#E5E6EB" />
            <XAxis dataKey="date" tick={{ fontSize: 11 }} />
            <YAxis tick={{ fontSize: 11 }} />
            <Tooltip />
            <Line type="monotone" dataKey="planned" stroke="#9CA3AF" name="计划" dot={false} />
            <Line type="monotone" dataKey="actual" stroke="#3B5DF6" name="实际" dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  )
}

export function HabitHeatmap({ data }: { data: DashboardData['charts']['habit_heatmap'] }) {
  const map = new Map(data.map((d) => [d.date, d.count]))
  const days = Array.from({ length: 30 }, (_, i) => {
    const d = new Date()
    d.setDate(d.getDate() - 29 + i)
    const key = d.toISOString().slice(0, 10)
    return { date: key, count: map.get(key) || 0 }
  })
  return (
    <Card>
      <CardHeader><CardTitle>习惯打卡热力图（30天）</CardTitle></CardHeader>
      <CardContent>
        <div className="grid grid-cols-10 gap-1">
          {days.map((d) => (
            <div
              key={d.date}
              title={d.date}
              className="aspect-square"
              style={{
                backgroundColor: d.count > 0 ? `rgba(59, 93, 246, ${Math.min(d.count * 0.3 + 0.2, 1)})` : '#F5F6F8',
                border: '1px solid #E5E6EB',
              }}
            />
          ))}
        </div>
      </CardContent>
    </Card>
  )
}

export function ProjectRings({ data }: { data: DashboardData['charts']['project_rings'] }) {
  const items = [
    { name: '项目完成', value: data.projects.done, total: data.projects.total },
    { name: '任务完成', value: data.tasks.done, total: data.tasks.total },
  ]
  return (
    <Card>
      <CardHeader><CardTitle>项目进度</CardTitle></CardHeader>
      <CardContent>
        <div className="flex justify-around">
          {items.map((item, idx) => {
            const pct = item.total > 0 ? Math.round((item.value / item.total) * 100) : 0
            const pieData = [
              { name: 'done', value: item.value },
              { name: 'remaining', value: Math.max(item.total - item.value, 0) },
            ]
            return (
              <div key={item.name} className="text-center">
                <PieChart width={100} height={100}>
                  <Pie data={pieData} innerRadius={30} outerRadius={45} dataKey="value" startAngle={90} endAngle={-270}>
                    <Cell fill={COLORS[idx]} />
                    <Cell fill="#E5E6EB" />
                  </Pie>
                </PieChart>
                <p className="text-xs text-gray-500 mt-1">{item.name}</p>
                <p className="text-sm font-semibold">{pct}%</p>
              </div>
            )
          })}
        </div>
      </CardContent>
    </Card>
  )
}

export function EnergyChart({ data }: { data: DashboardData['charts']['energy_distribution'] }) {
  const chartData = [
    { name: '高能量', value: data.high },
    { name: '中能量', value: data.medium },
    { name: '低能量', value: data.low },
  ]
  return (
    <Card>
      <CardHeader><CardTitle>能量分布</CardTitle></CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={180}>
          <BarChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#E5E6EB" />
            <XAxis dataKey="name" tick={{ fontSize: 11 }} />
            <YAxis tick={{ fontSize: 11 }} />
            <Tooltip />
            <Bar dataKey="value" fill="#3B5DF6" />
          </BarChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  )
}

export function FocusCards({ data }: { data: DashboardData }) {
  return (
    <div className="grid grid-cols-3 gap-4">
      <Card>
        <CardHeader><CardTitle>当前焦点</CardTitle></CardHeader>
        <CardContent>
          {data.focus.top_goal ? (
            <>
              <p className="text-base font-medium">{data.focus.top_goal.title}</p>
              <p className="text-xs text-gray-500 mt-1">{data.focus.active_projects_count} 个关联项目</p>
            </>
          ) : (
            <p className="text-sm text-gray-400">暂无活跃目标</p>
          )}
        </CardContent>
      </Card>
      <Card>
        <CardHeader><CardTitle>本周必交付</CardTitle></CardHeader>
        <CardContent>
          {data.must_ship_tasks.length === 0 ? (
            <p className="text-sm text-gray-400">暂无 must_ship 任务</p>
          ) : (
            <ul className="space-y-2">
              {data.must_ship_tasks.map((t) => (
                <li key={t.id} className="flex items-center gap-2 text-sm border-l-2 border-primary pl-2">
                  {t.title}
                </li>
              ))}
            </ul>
          )}
        </CardContent>
      </Card>
      <Card>
        <CardHeader><CardTitle>风险预警</CardTitle></CardHeader>
        <CardContent>
          {data.risks.length === 0 ? (
            <p className="text-sm text-gray-400">一切正常</p>
          ) : (
            <ul className="space-y-1">
              {data.risks.slice(0, 3).map((r, i) => (
                <li key={i} className="text-xs text-red-600">{r.message}</li>
              ))}
            </ul>
          )}
        </CardContent>
      </Card>
    </div>
  )
}

export function QuickStats({ stats }: { stats: DashboardData['quick_stats'] }) {
  const items = [
    { label: '收件箱待处理', value: stats.inbox_pending, to: '/inbox' },
    { label: '今日任务', value: stats.today_tasks, to: '/tasks' },
    { label: '活跃习惯', value: stats.active_habits, to: '/habits' },
    { label: '本周专注(分钟)', value: stats.focus_minutes_this_week, to: '/focus' },
  ]
  return (
    <div className="grid grid-cols-4 gap-4">
      {items.map((item) => (
        <Card key={item.label} className="cursor-pointer hover:border-primary transition-colors">
          <CardContent className="pt-4">
            <p className="text-2xl font-semibold text-primary">{item.value}</p>
            <p className="text-xs text-gray-500 mt-1">{item.label}</p>
          </CardContent>
        </Card>
      ))}
    </div>
  )
}
