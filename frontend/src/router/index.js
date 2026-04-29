import { createRouter, createWebHistory } from "vue-router";

const routes = [
  { path: "/", name: "home", component: () => import("../views/HomeView.vue") },
  { path: "/login", name: "login", component: () => import("../views/LoginView.vue") },
  { path: "/post/:id", name: "post-detail", component: () => import("../views/PostDetailView.vue") },
  { path: "/new", name: "create-post", component: () => import("../views/CreatePostView.vue"), meta: { requiresAuth: true } },
  { path: "/profile/:id?", name: "profile", component: () => import("../views/ProfileView.vue") },
];

const router = createRouter({ history: createWebHistory(), routes });

router.beforeEach((to) => {
  if (to.meta.requiresAuth && !localStorage.getItem("access_token")) return { name: "login" };
});

export default router;
