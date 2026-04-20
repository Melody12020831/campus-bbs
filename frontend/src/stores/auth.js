import { defineStore } from "pinia";
import { ref, computed } from "vue";
import client from "../api/client";

export const useAuthStore = defineStore("auth", () => {
  const user = ref(null);
  const isAuthenticated = computed(() => !!user.value);

  async function login(username, password) {
    const { data } = await client.post("/auth/login/", { username, password });
    localStorage.setItem("access_token", data.access);
    localStorage.setItem("refresh_token", data.refresh);
    await fetchProfile();
  }

  async function fetchProfile() {
    const { data } = await client.get("/auth/me/");
    user.value = data;
  }

  function logout() {
    user.value = null;
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
  }

  function init() {
    if (localStorage.getItem("access_token")) fetchProfile().catch(logout);
  }

  return { user, isAuthenticated, login, logout, fetchProfile, init };
});
