<template>
  <div class="post-list">
    <p v-if="loading">Loading...</p>
    <p v-else-if="posts.length === 0">No posts yet.</p>
    <PostCard v-for="post in posts" :key="post.id" :post="post" />
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import client from "../api/client";
import PostCard from "./PostCard.vue";

const posts = ref([]);
const loading = ref(true);

onMounted(async () => {
  try {
    const { data } = await client.get("/posts/");
    posts.value = data.results;
  } finally {
    loading.value = false;
  }
});
</script>
