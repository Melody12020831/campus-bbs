<template>
  <article class="post-card" @click="$router.push(`/post/${post.id}`)">
    <h3>{{ post.title }}</h3>
    <div class="meta">
      <span>{{ post.author?.username ?? "Anonymous" }}</span>
      <span>{{ formatDate(post.created_at) }}</span>
      <span>{{ post.like_count ?? 0 }} likes</span>
    </div>
  </article>
</template>

<script setup>
defineProps({ post: Object });
function formatDate(iso) { return new Date(iso).toLocaleDateString(); }
</script>

<style scoped>
.post-card { border: 1px solid #e0e0e0; border-radius: 8px; padding: 1rem; margin-bottom: 0.75rem; cursor: pointer; transition: box-shadow 0.15s; }
.post-card:hover { box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
.post-card h3 { margin: 0 0 0.5rem; }
.meta { color: #888; font-size: 0.85rem; display: flex; gap: 1rem; }
</style>
