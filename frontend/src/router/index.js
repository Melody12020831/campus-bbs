import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'

const routes = [
  { path: '/', name: 'home', component: HomeView },
  { path: '/post/:id', name: 'post-detail', component: () => import('../views/post/PostDetailView.vue') },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
