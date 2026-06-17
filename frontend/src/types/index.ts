export interface Goal {
  id: number
  title: string
  why?: string
  deadline?: string
  current_milestone?: string
  status: string
  sort_order: number
  created_at: string
  updated_at: string
}

export interface Project {
  id: number
  title: string
  goal_id?: number
  owner?: string
  deadline?: string
  status: string
  waiting_on?: string
  follow_up_date?: string
  next_action?: string
  sort_order: number
  created_at: string
  updated_at: string
}

export interface Task {
  id: number
  title: string
  project_id?: number
  goal_id?: number
  list_type: string
  waiting_on?: string
  priority?: string
  due_date?: string
  energy_required?: string
  sort_order: number
  completed_at?: string
  created_at: string
  updated_at: string
}

export interface Habit {
  id: number
  name: string
  trigger_desc?: string
  min_version?: string
  why_matters?: string
  status: string
  current_streak: number
  best_streak: number
  created_at: string
  updated_at: string
}

export interface Commitment {
  id: number
  content: string
  commitment_type: string
  target_person?: string
  delegated_to?: string
  deadline?: string
  check_in_date?: string
  status: string
  created_at: string
  updated_at: string
}

export interface InboxItem {
  id: number
  raw_content: string
  triage_status: string
  triage_target_id?: number
  triage_target_table?: string
  created_at: string
}

export interface MemoryItem {
  id: number
  key: string
  value?: string
  category?: string
  updated_at: string
}

export interface SomedayIdea {
  id: number
  content: string
  category: string
  created_at: string
}

export interface Routine {
  id: number
  type: string
  step_order?: number
  content?: string
  is_active: boolean
}

export interface DailyPlan {
  id: number
  date: string
  must_win?: string
  top3?: string
  protected_focus?: string
  is_completed: boolean
}

export interface WeeklyPlan {
  id: number
  week_start: string
  outcomes?: string
  protected_time?: string
  constraints?: string
}

export interface FocusSession {
  id: number
  target?: string
  planned_minutes?: number
  actual_minutes?: number
  result?: string
  started_at?: string
}

export interface Distraction {
  id: number
  trigger?: string
  pattern?: string
  countermeasure?: string
  occurred_at?: string
}

export interface WeeklyReview {
  id: number
  period_start: string
  wins?: string
  stalled?: string
  to_drop?: string
  next_focus?: string
  created_at: string
}

export interface MonthlyReview {
  id: number
  period_start: string
  wins?: string
  patterns?: string
  changes_next?: string
  created_at: string
}

export interface FocusBlock {
  id: number
  weekly_plan_id?: number
  purpose?: string
  best_window?: string
  recovery_after?: string
  day_of_week?: number
}

export interface DashboardData {
  focus: {
    top_goal: { id: number; title: string; why?: string } | null
    active_projects_count: number
  }
  must_ship_tasks: { id: number; title: string; due_date?: string }[]
  risks: { type: string; message: string }[]
  charts: {
    burndown: { planned: { date: string; count: number }[]; actual: { date: string; count: number }[] }
    habit_heatmap: { date: string; count: number }[]
    project_rings: { projects: { done: number; total: number }; tasks: { done: number; total: number } }
    energy_distribution: { high: number; medium: number; low: number }
  }
  quick_stats: {
    inbox_pending: number
    today_tasks: number
    active_habits: number
    focus_minutes_this_week: number
  }
}

export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
}

export interface SituationOption {
  id: string
  label: string
}

export interface QuickQueryOption {
  id: string
  label: string
  message: string
}

export interface Diagnosis {
  bottleneck?: string | null
  framework_used?: string | null
  traps_avoided?: string[]
}

export interface ChatResponse {
  reply: string
  updated_modules: string[]
  diagnosis?: Diagnosis | null
  pending_deletes?: Record<string, unknown>[]
}

export const queryKeys = {
  goals: (status?: string) => ['goals', { status }] as const,
  goal: (id: number) => ['goals', id] as const,
  projects: (status?: string) => ['projects', { status }] as const,
  tasks: (list_type?: string) => ['tasks', { list_type }] as const,
  habits: (status?: string) => ['habits', { status }] as const,
  commitments: (type?: string) => ['commitments', { type }] as const,
  inbox: ['inbox'] as const,
  someday: ['someday'] as const,
  memory: ['memory'] as const,
  routines: (type?: string) => ['routines', { type }] as const,
  dailyPlans: ['plans', 'daily'] as const,
  weeklyPlans: ['plans', 'weekly'] as const,
  focusSessions: ['focus-sessions'] as const,
  distractions: ['distractions'] as const,
  weeklyReviews: ['reviews', 'weekly'] as const,
  monthlyReviews: ['reviews', 'monthly'] as const,
  dashboard: ['dashboard'] as const,
}
