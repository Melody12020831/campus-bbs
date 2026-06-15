import AdminLayout from '../layouts/AdminLayout.vue'
import DashboardView from '../views/admin/DashboardView.vue'
import UserManageView from '../views/admin/UserManageView.vue'
import PostManageView from '../views/admin/PostManageView.vue'
import CommentManageView from '../views/admin/CommentManageView.vue'
import BoardManageView from '../views/admin/BoardManageView.vue'
import ReportManageView from '../views/admin/ReportManageView.vue'
import AuditLogView from '../views/admin/AuditLogView.vue'

/** Leaderboard route config. */
export const leaderboardRoute = {
  path: 'leaderboard',
  name: 'leaderboard',
  component: () => import('../views/leaderboard/LeaderboardView.vue'),
  meta: {
    requiresAuth: true,
  },
}

const adminRoute = {
  path: '/admin',
  component: AdminLayout,
  meta: {
    requiresAuth: true,
    requiresAdmin: true,
  },
  children: [
    {
      path: '',
      redirect: { name: 'admin-dashboard' },
    },
    {
      path: 'dashboard',
      name: 'admin-dashboard',
      component: DashboardView,
    },
    {
      path: 'users',
      name: 'admin-users',
      component: UserManageView,
    },
    {
      path: 'posts',
      name: 'admin-posts',
      component: PostManageView,
    },
    {
      path: 'comments',
      name: 'admin-comments',
      component: CommentManageView,
    },
    {
      path: 'boards',
      name: 'admin-boards',
      component: BoardManageView,
    },
    {
      path: 'reports',
      name: 'admin-reports',
      component: ReportManageView,
    },
    {
      path: 'audit-logs',
      name: 'admin-audit-logs',
      component: AuditLogView,
    },
  ],
}

export default adminRoute
