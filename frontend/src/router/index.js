import { createRouter, createWebHistory } from 'vue-router'

import DefaultLayout from '../layouts/DefaultLayout.vue'
import HomeView from '../views/HomeView.vue'
import LoginView from '../views/auth/LoginView.vue'
import NotificationView from '../views/notification/NotificationView.vue'
import RegisterView from '../views/auth/RegisterView.vue'
import BoardView from '../views/board/BoardView.vue'
import BoardsView from '../views/board/BoardsView.vue'
import SearchView from '../views/search/SearchView.vue'
import UsageGuideView from '../views/guide/UsageGuideView.vue'
import adminRoutes, { leaderboardRoute } from './admin'
import { useUserStore } from '../stores/user'
import { useAppStore } from '../stores/app'
import { setAuthFailureHandler } from '../api/client'

const PostCreateView = () => import('../views/post/PostCreateView.vue')
const PostDetailView = () => import('../views/post/PostDetailView.vue')
const NewTopicsView = () => import('../views/post/NewTopicsView.vue')
const ProfileView = () => import('../views/profile/ProfileView.vue')
const UserView = () => import('../views/profile/UserView.vue')

const routes = [
  {
    path: '/login',
    name: 'login',
    component: LoginView,
    meta: {
      guestOnly: true,
    },
  },
  {
    path: '/register',
    name: 'register',
    component: RegisterView,
    meta: {
      guestOnly: true,
    },
  },
  {
    path: '/',
    component: DefaultLayout,
    meta: {
      requiresAuth: true,
    },
    children: [
      {
        path: '',
        name: 'home',
        component: HomeView,
        meta: {
          requiresAuth: true,
        },
      },
      {
        path: 'notifications',
        name: 'notifications',
        component: NotificationView,
        meta: {
          requiresAuth: true,
        },
      },
      {
        path: 'post/create',
        name: 'post-create',
        component: PostCreateView,
        meta: { requiresAuth: true },
      },
      {
        path: 'new-topics',
        name: 'new-topics',
        component: NewTopicsView,
        meta: { requiresAuth: true },
      },
      {
        path: 'new-topic',
        redirect: { name: 'post-create' },
      },
      {
        path: 'post/:id/edit',
        name: 'post-edit',
        component: PostCreateView,
        meta: { requiresAuth: true },
      },
      {
        path: 'post/:id',
        name: 'post-detail',
        component: PostDetailView,
        meta: {
          requiresAuth: true,
        },
      },
      {
        path: 'board/:slug',
        name: 'board',
        component: BoardView,
        meta: {
          requiresAuth: true,
        },
      },
      {
        path: 'search',
        name: 'search',
        component: SearchView,
        meta: {
          requiresAuth: true,
        },
      },
      {
        path: 'boards',
        name: 'boards',
        component: BoardsView,
        meta: {
          requiresAuth: true,
        },
      },
      {
        path: 'profile',
        name: 'profile',
        component: ProfileView,
        meta: { requiresAuth: true },
      },
      {
        path: 'user/:id',
        name: 'user-profile',
        component: UserView,
        meta: { requiresAuth: true },
      },
      leaderboardRoute,
      {
        path: 'guide',
        name: 'guide',
        component: UsageGuideView,
        meta: { requiresAuth: true },
      },
    ],
  },
  adminRoutes,
  {
    path: '/:pathMatch(.*)*',
    redirect: '/',
  },
]

/** Main application router instance. */
const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  },
})

/** Redirect to login and clear session on auth failure. */
setAuthFailureHandler(() => {
  const userStore = useUserStore()
  userStore.clearSession()

  const currentRoute = router.currentRoute.value
  const nextPath = currentRoute?.fullPath || '/'
  if (currentRoute?.name !== 'login') {
    router.replace({
      name: 'login',
      query: {
        redirect: nextPath,
      },
    })
  }
})

/** Global navigation guard for auth, guest-only, and admin routes. */
router.beforeEach(async (to) => {
  const userStore = useUserStore()
  const appStore = useAppStore()

  if (!userStore.bootstrapped) {
    await userStore.bootstrap()
  }

  if (to.meta.requiresAuth && !userStore.isLoggedIn) {
    return {
      name: 'login',
      query: {
        redirect: to.fullPath,
      },
    }
  }

  if (to.meta.guestOnly && userStore.isLoggedIn) {
    return { name: 'home' }
  }

  if (to.meta.requiresAdmin && !userStore.isAdmin) {
    appStore.pushToast('需要管理员权限', 'error')
    return { name: 'home' }
  }

  return true
})

export default router
