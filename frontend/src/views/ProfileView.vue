<template>
  <div v-if="profile">
    <h1>{{ profile.username }}</h1>
    <p>Department: {{ profile.department }}</p>
    <p>Enrolled: {{ profile.enrollment_year }}</p>
  </div>
  <p v-else>Loading...</p>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useAuthStore } from "../stores/auth";

const auth = useAuthStore();
const profile = ref(null);

onMounted(() => { profile.value = auth.user; });
</script>
