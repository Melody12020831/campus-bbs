<template>
  <section class="boards-view">
    <div class="boards-header panel">
      <h1>版面列表</h1>
      <p class="boards-subtitle">选择一个板块，浏览该板块下的所有帖子</p>
    </div>

    <div v-if="loading" class="loading-text">加载中...</div>
    <div v-else-if="!postStore.boards.length" class="empty-text">暂无板块</div>
    <div v-else class="boards-grid">
      <BoardCard v-for="board in postStore.boards" :key="board.id" :board="board" />
    </div>
  </section>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { usePostStore } from '../../stores/post'
import BoardCard from '../../components/board/BoardCard.vue'

const postStore = usePostStore()
const loading = ref(true)

onMounted(async () => {
  await postStore.fetchBoards()
  loading.value = false
})
</script>

<style scoped>
.boards-view {
  display: grid;
  gap: 18px;
}

.boards-header {
  padding: 24px 28px;
}

.boards-header h1 {
  margin: 0 0 8px;
  font-size: 1.5rem;
}

.boards-subtitle {
  margin: 0;
  color: var(--text-secondary);
}

.boards-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 16px;
}

.loading-text, .empty-text {
  padding: 32px 0;
  text-align: center;
  color: var(--text-secondary);
}
</style>