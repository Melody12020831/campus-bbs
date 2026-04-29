<template>
  <div v-if="post">
    <h1>{{ post.title }}</h1>
    <div class="meta">
      <span>{{ post.author?.username ?? "Anonymous" }}</span>
      <span>{{ new Date(post.created_at).toLocaleString() }}</span>
    </div>
    <p>{{ post.body }}</p>
  </div>
  <p v-else>Loading...</p>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRoute } from "vue-router";
import client from "../api/client";

const route = useRoute();
const post = ref(null);

onMounted(async () => {
  const { data } = await client.get(`/posts/${route.params.id}/`);
  post.value = data;
});
</script>

<style scoped>
.meta { color: #888; font-size: 0.85rem; display: flex; gap: 1rem; margin-bottom: 1rem; }
</style>
