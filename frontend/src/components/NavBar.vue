<template>
  <nav class="navbar">
    <RouterLink to="/" class="brand">Campus BBS</RouterLink>
    <div class="nav-links">
      <template v-if="auth.isAuthenticated">
        <RouterLink to="/new">New Post</RouterLink>
        <RouterLink :to="`/profile/${auth.user?.id}`">Profile</RouterLink>
        <button @click="auth.logout()">Logout</button>
      </template>
      <RouterLink v-else to="/login">Login</RouterLink>
    </div>
  </nav>
</template>

<script setup>
import { useAuthStore } from "../stores/auth";
const auth = useAuthStore();
</script>

<style scoped>
.navbar { display: flex; justify-content: space-between; align-items: center; padding: 0.75rem 1rem; border-bottom: 1px solid #e0e0e0; }
.brand { font-weight: bold; font-size: 1.2rem; text-decoration: none; color: #333; }
.nav-links { display: flex; gap: 1rem; align-items: center; }
.nav-links a { text-decoration: none; color: #555; }
.nav-links button { background: none; border: 1px solid #ccc; padding: 0.25rem 0.5rem; cursor: pointer; border-radius: 4px; }
</style>
