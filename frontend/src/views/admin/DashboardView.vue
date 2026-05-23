<template>
  <section class="admin-page">
    <div class="page-header">
      <h2>数据总览</h2>
      <button class="secondary-button" type="button" @click="loadAll" :disabled="loading">
        {{ loading ? '刷新中…' : '刷新数据' }}
      </button>
    </div>

    <div v-if="error" class="inline-error">{{ error }}</div>

    <div v-if="overview" class="stat-grid">
      <div class="stat-card panel">
        <span class="stat-value">{{ overview.total_users }}</span>
        <span class="stat-label">用户总数</span>
      </div>
      <div class="stat-card panel">
        <span class="stat-value">{{ overview.total_posts }}</span>
        <span class="stat-label">帖子总数</span>
      </div>
      <div class="stat-card panel">
        <span class="stat-value">{{ overview.total_comments }}</span>
        <span class="stat-label">评论总数</span>
      </div>
      <div class="stat-card panel">
        <span class="stat-value">{{ overview.total_boards }}</span>
        <span class="stat-label">板块总数</span>
      </div>
    </div>

    <div v-if="activeUsers" class="panel stat-grid">
      <div class="stat-card">
        <span class="stat-value">{{ activeUsers.dau }}</span>
        <span class="stat-label">日活跃用户 (DAU)</span>
      </div>
      <div class="stat-card">
        <span class="stat-value">{{ activeUsers.wau }}</span>
        <span class="stat-label">周活跃用户 (WAU)</span>
      </div>
    </div>

    <div v-if="dailyStats.length" class="panel">
      <h3 class="section-title">近 7 日趋势</h3>
      <div class="table-wrap">
        <table class="data-table">
          <thead>
            <tr>
              <th>日期</th>
              <th>新增用户</th>
              <th>新增帖子</th>
              <th>新增评论</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="day in dailyStats" :key="day.date">
              <td>{{ day.date }}</td>
              <td>{{ day.new_users }}</td>
              <td>{{ day.new_posts }}</td>
              <td>{{ day.new_comments }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useAdminStore } from '../../stores/admin'

const adminStore = useAdminStore()

const overview = ref(null)
const activeUsers = ref(null)
const dailyStats = ref([])
const loading = ref(false)
const error = ref('')

async function loadAll() {
  loading.value = true
  error.value = ''
  try {
    const [ov, au, ds] = await Promise.all([
      adminStore.fetchStatsOverview(),
      adminStore.fetchActiveUsers(),
      adminStore.fetchDailyStats(7),
    ])
    overview.value = ov
    activeUsers.value = au
    dailyStats.value = ds
  } catch (e) {
    error.value = e?.message || '加载数据失败'
  } finally {
    loading.value = false
  }
}

onMounted(loadAll)
</script>

<style scoped>
.stat-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 16px;
}

.stat-card {
  display: grid;
  gap: 6px;
  padding: 22px;
  text-align: center;
}

.stat-value {
  font-size: 2rem;
  font-weight: 700;
  color: var(--accent);
  line-height: 1.1;
}

.stat-label {
  font-size: 0.85rem;
  color: var(--text-secondary);
}

.section-title {
  margin: 0 0 14px;
  font-size: 1rem;
  font-weight: 600;
}

.table-wrap {
  overflow-x: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
}

.data-table th,
.data-table td {
  padding: 10px 14px;
  text-align: left;
  border-bottom: 1px solid var(--border);
}

.data-table th {
  font-weight: 600;
  color: var(--text-secondary);
  font-size: 0.8rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

.data-table tbody tr:hover {
  background: rgba(37, 99, 235, 0.03);
}

.inline-error {
  padding: 10px 14px;
  border-radius: 8px;
  background: rgba(220, 38, 38, 0.06);
  border: 1px solid rgba(220, 38, 38, 0.2);
  color: var(--danger);
  font-size: 0.9rem;
}
</style>
