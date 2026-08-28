<template>
  <section class="leaderboard-view">
    <div class="page-header">
      <h2>积分排行榜</h2>
    </div>

    <div v-if="myLevelInfo" class="panel my-level-card">
      <div class="level-badge">{{ myLevelInfo.name }}</div>
      <div class="level-detail">
        <strong>{{ myLevelInfo.title || myLevelInfo.name }}</strong>
        <span v-if="myLevelInfo.privileges" class="level-privileges">{{ myLevelInfo.privileges }}</span>
      </div>
    </div>

    <div class="period-tabs">
      <button
        v-for="tab in periods"
        :key="tab.value"
        class="tab-btn"
        :class="{ 'is-active': activePeriod === tab.value }"
        @click="switchPeriod(tab.value)"
      >
        {{ tab.label }}
      </button>
    </div>

    <div v-if="loading" class="loading-text">加载中…</div>
    <div v-else-if="error" class="inline-error">{{ error }}</div>
    <div v-else-if="!leaderboard.length" class="page-placeholder">暂无排行数据</div>
    <div v-else class="panel leaderboard-table-wrap">
      <table class="data-table">
        <thead>
          <tr>
            <th class="col-rank">排名</th>
            <th>用户</th>
            <th class="col-points">积分</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="(row, idx) in leaderboard"
            :key="row.user_id"
            :class="{ 'is-me': row.user_id === currentUserId }"
          >
            <td class="col-rank">
              <span v-if="idx < 3" class="rank-medal">{{ ['🥇', '🥈', '🥉'][idx] }}</span>
              <span v-else>{{ idx + 1 }}</span>
            </td>
            <td>
              <span class="username">{{ row.username }}</span>
              <span v-if="row.user_id === currentUserId" class="me-tag">我</span>
            </td>
            <td class="col-points">{{ row.points }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>

/**
 * 排行榜页面：按周期展示用户声望排名
 */
<script setup>
import { computed, onMounted, ref } from 'vue'
import { useAdminStore } from '../../stores/admin'
import { useUserStore } from '../../stores/user'
import { formatDate } from '../../utils/format'

const adminStore = useAdminStore()
const userStore = useUserStore()

const currentUserId = computed(() => userStore.user?.id)

const periods = [
  { value: 'week', label: '本周' },
  { value: 'month', label: '本月' },
  { value: 'all', label: '总榜' },
]

const activePeriod = ref('all')
const leaderboard = ref([])
const loading = ref(false)
const error = ref('')
const myLevelInfo = ref(null)

/** 加载指定周期的排行榜数据 */
async function loadLeaderboard() {
  loading.value = true
  error.value = ''
  try {
    const data = await adminStore.fetchLeaderboard(activePeriod.value, 50)
    leaderboard.value = data || []
  } catch (e) {
    error.value = e?.message || '加载排行榜失败'
    leaderboard.value = []
  } finally {
    loading.value = false
  }
}

/** 加载当前用户的等级信息 */
async function loadMyLevel() {
  try {
    const data = await adminStore.fetchMyLevel()
    myLevelInfo.value = data
  } catch {
    myLevelInfo.value = null
  }
}

/** 切换排名周期 */
function switchPeriod(value) {
  activePeriod.value = value
  loadLeaderboard()
}

onMounted(() => {
  loadLeaderboard()
  loadMyLevel()
})
</script>

<style scoped>
.my-level-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 18px 22px;
}

.level-badge {
  display: grid;
  place-items: center;
  width: 56px;
  height: 56px;
  border: 1px solid var(--color-divider);
  border-radius: var(--radius-full);
  background: var(--accent);
  color: #FFFFFF;
  font-family: var(--font-mono);
  font-weight: 400;
  font-size: 0.75rem;
  text-align: center;
  line-height: 1.2;
  flex-shrink: 0;
}

.level-detail {
  display: grid;
  gap: 4px;
}

.level-detail strong {
  font-size: 1rem;
}

.level-privileges {
  font-size: 0.85rem;
  color: var(--text-secondary);
}

.period-tabs {
  display: flex;
  gap: 8px;
}

.tab-btn {
  border: 1px solid var(--border);
  background: transparent;
  padding: 8px 18px;
  border-radius: var(--radius-full);
  font-family: var(--font-mono);
  font-size: 0.9rem;
  font-weight: 400;
  letter-spacing: 1px;
  cursor: pointer;
  transition: all 0.15s ease;
  color: var(--text-primary);
}

.tab-btn:hover {
  border-color: var(--accent);
  color: var(--accent);
}

.tab-btn.is-active {
  background: var(--accent);
  color: #FFFFFF;
  border-color: var(--accent);
}

.leaderboard-table-wrap {
  padding: 0;
  overflow-x: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
}

.data-table th,
.data-table td {
  padding: 12px 16px;
  text-align: left;
  border-bottom: 1px solid var(--border);
}

.data-table th {
  font-family: var(--font-mono);
  font-weight: 400;
  color: var(--text-secondary);
  font-size: 0.8rem;
  text-transform: uppercase;
  letter-spacing: 1.6px;
}

.data-table tbody tr:hover {
  background: color-mix(in srgb, var(--color-accent), transparent 97%);
}

.data-table tbody tr.is-me {
  background: var(--color-accent-light);
  font-weight: 400;
}

.col-rank {
  width: 60px;
  text-align: center;
}

.col-points {
  width: 80px;
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.rank-medal {
  font-size: 1.2rem;
}

.username {
  font-weight: 400;
}

.me-tag {
  display: inline-block;
  margin-left: 6px;
  padding: 1px 8px;
  border-radius: var(--radius-full);
  background: var(--accent);
  color: #FFFFFF;
  font-size: 0.7rem;
  font-family: var(--font-mono);
  font-weight: 400;
  vertical-align: middle;
}

.leaderboard-view {
  display: grid;
  gap: 18px;
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.page-header h2 {
  margin: 0;
  font-size: 1.4rem;
  font-weight: 400;
  letter-spacing: 1.8px;
  text-transform: uppercase;
}

.page-placeholder {
  color: var(--text-secondary);
  padding: 40px 20px;
  text-align: center;
  border: 2px dashed var(--border);
  border-radius: var(--radius-md);
  background: var(--surface-card);
}

.loading-text {
  color: var(--text-secondary);
  padding: 20px;
  text-align: center;
}

.inline-error {
  padding: 10px 14px;
  border-radius: var(--radius-md);
  background: rgba(220, 38, 38, 0.06);
  border: 1px solid rgba(220, 38, 38, 0.2);
  color: var(--danger);
  font-size: 0.9rem;
}
</style>
