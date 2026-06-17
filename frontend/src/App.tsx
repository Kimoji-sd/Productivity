import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { AppLayout } from '@/components/layout/AppLayout'
import { DashboardPage } from '@/pages/DashboardPage'
import { InboxPage } from '@/pages/InboxPage'
import { GoalsPage } from '@/pages/GoalsPage'
import { ProjectsPage } from '@/pages/ProjectsPage'
import { TasksPage } from '@/pages/TasksPage'
import { HabitsPage } from '@/pages/HabitsPage'
import { PlanningPage } from '@/pages/PlanningPage'
import { ReviewsPage } from '@/pages/ReviewsPage'
import { CommitmentsPage } from '@/pages/CommitmentsPage'
import { FocusPage } from '@/pages/FocusPage'
import { RoutinesPage } from '@/pages/RoutinesPage'
import { SomedayPage } from '@/pages/SomedayPage'
import { MemoryPage } from '@/pages/MemoryPage'

const queryClient = new QueryClient({
  defaultOptions: { queries: { staleTime: 30_000, retry: 1 } },
})

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route element={<AppLayout />}>
            <Route index element={<DashboardPage />} />
            <Route path="inbox" element={<InboxPage />} />
            <Route path="goals" element={<GoalsPage />} />
            <Route path="projects" element={<ProjectsPage />} />
            <Route path="tasks" element={<TasksPage />} />
            <Route path="habits" element={<HabitsPage />} />
            <Route path="planning" element={<PlanningPage />} />
            <Route path="reviews" element={<ReviewsPage />} />
            <Route path="commitments" element={<CommitmentsPage />} />
            <Route path="focus" element={<FocusPage />} />
            <Route path="routines" element={<RoutinesPage />} />
            <Route path="someday" element={<SomedayPage />} />
            <Route path="memory" element={<MemoryPage />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  )
}
