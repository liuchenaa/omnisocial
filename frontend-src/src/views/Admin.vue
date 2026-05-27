<template>
  <div style="max-width:1100px;margin:0 auto">
    <div class="page-header">
      <h2>管理后台</h2>
      <div style="display:flex;gap:10px;align-items:center">
        <span style="font-size:13px;color:var(--text-muted);font-weight:500">admin</span>
        <button class="btn-sm danger" @click="handleLogout">退出</button>
      </div>
    </div>

    <div class="tabs">
      <div class="tab" :class="{ active: tab === 'dashboard' }" @click="tab = 'dashboard'">数据概览</div>
      <div class="tab" :class="{ active: tab === 'users' }" @click="tab = 'users'">用户管理</div>
      <div class="tab" :class="{ active: tab === 'posts' }" @click="tab = 'posts'">帖子管理</div>
    </div>

    <!-- ========== 数据概览 ========== -->
    <template v-if="tab === 'dashboard'">
      <!-- 统计卡片 -->
      <div style="padding:0 20px;display:grid;grid-template-columns:repeat(5,1fr);gap:16px;margin-bottom:20px">
        <div class="stat-box">
          <div class="num">{{ allUsers.length }}</div>
          <div class="label">注册用户</div>
        </div>
        <div class="stat-box">
          <div class="num">{{ allPosts.length }}</div>
          <div class="label">动态总数</div>
        </div>
        <div class="stat-box">
          <div class="num">{{ totalLikes }}</div>
          <div class="label">总点赞</div>
        </div>
        <div class="stat-box">
          <div class="num">{{ totalComments }}</div>
          <div class="label">总评论</div>
        </div>
        <div class="stat-box">
          <div class="num">{{ allUsers.filter(u => u.role === 'admin').length }}</div>
          <div class="label">管理员</div>
        </div>
      </div>

      <!-- 折线图 -->
      <div style="padding:0 20px;display:grid;grid-template-columns:1fr 1fr;gap:16px">
        <div class="admin-card">
          <h3>用户增长趋势</h3>
          <div style="height:260px;position:relative">
            <canvas ref="userChartCanvas"></canvas>
          </div>
        </div>
        <div class="admin-card">
          <h3>动态发布趋势</h3>
          <div style="height:260px;position:relative">
            <canvas ref="postChartCanvas"></canvas>
          </div>
        </div>
      </div>
    </template>

    <!-- ========== 用户管理 ========== -->
    <template v-if="tab === 'users'">
      <div class="admin-card">
        <h3>所有用户 ({{ allUsers.length }})</h3>
        <div style="overflow-x:auto">
          <table class="user-table">
            <thead>
              <tr><th>ID</th><th>账号</th><th>昵称</th><th>角色</th><th>注册时间</th></tr>
            </thead>
            <tbody>
              <tr v-for="u in allUsers" :key="u.id">
                <td>{{ u.id }}</td>
                <td style="font-weight:600;font-family:monospace">{{ u.username }}</td>
                <td>{{ u.nickname || '-' }}</td>
                <td>
                  <span :style="{color: u.role === 'admin' ? 'var(--danger)' : 'var(--green)',fontWeight:600}">
                    {{ u.role === 'admin' ? '管理员' : '用户' }}
                  </span>
                </td>
                <td style="font-size:12px;color:var(--text-muted)">{{ formatDate(u.created_at) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </template>

    <!-- ========== 帖子管理 ========== -->
    <template v-if="tab === 'posts'">
      <div class="admin-card">
        <h3>所有帖子 ({{ allPosts.length }})</h3>
        <div v-if="allPosts.length === 0" style="color:var(--text-muted);padding:20px;text-align:center">暂无帖子</div>
        <div v-else style="overflow-x:auto">
          <table class="user-table">
            <thead>
              <tr><th>ID</th><th>作者</th><th>内容</th><th>标签</th><th>点赞</th><th>评论</th><th>操作</th></tr>
            </thead>
            <tbody>
              <tr v-for="p in allPosts" :key="p.id">
                <td>{{ p.id }}</td>
                <td style="font-weight:500">{{ p.author_name }}</td>
                <td style="max-width:180px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{{ p.content }}</td>
                <td><span style="background:var(--primary-light);color:var(--primary);padding:2px 8px;border-radius:100px;font-size:11px;font-weight:500">{{ p.tag || '-' }}</span></td>
                <td>{{ p.likes_count }}</td>
                <td>{{ p.comments_count }}</td>
                <td>
                  <button class="btn-sm danger" @click="deletePost(p.id)">删除</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import { Chart, registerables } from 'chart.js'
import api from '../api'
import { useAuthStore } from '../stores/auth'

Chart.register(...registerables)

const auth = useAuthStore()
const router = useRouter()
const tab = ref('dashboard')
const allUsers = ref([])
const allPosts = ref([])
const userChartCanvas = ref(null)
const postChartCanvas = ref(null)
let userChart = null
let postChart = null

const totalLikes = computed(() => allPosts.value.reduce((s, p) => s + (p.likes_count || 0), 0))
const totalComments = computed(() => allPosts.value.reduce((s, p) => s + (p.comments_count || 0), 0))

onMounted(async () => {
  await auth.fetchMe()
  if (auth.user?.role !== 'admin') { router.push('/'); return }
  try {
    allUsers.value = (await api.get('/users/search')).data || []
    allPosts.value = (await api.get('/posts/')).data || []
    await nextTick()
    if (tab.value === 'dashboard') renderCharts()
  } catch (e) {}
})

watch(tab, async (val) => {
  if (val === 'dashboard') {
    await nextTick()
    renderCharts()
  }
})

function aggregateByDate(items, dateKey = 'created_at') {
  const map = {}
  const sorted = [...items].sort((a, b) => new Date(a[dateKey]) - new Date(b[dateKey]))
  sorted.forEach(item => {
    const d = new Date(item[dateKey])
    const key = `${d.getMonth() + 1}/${d.getDate()}`
    map[key] = (map[key] || 0) + 1
  })
  return map
}

function cumulativeByDate(items, dateKey = 'created_at') {
  const daily = aggregateByDate(items, dateKey)
  const labels = Object.keys(daily)
  let acc = 0
  const data = labels.map(k => { acc += daily[k]; return acc })
  return { labels, data }
}

function renderCharts() {
  if (userChart) userChart.destroy()
  if (postChart) postChart.destroy()

  const users = cumulativeByDate(allUsers.value)
  const posts = aggregateByDate(allPosts.value)

  const chartOptions = (title, color) => ({
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: false },
      tooltip: {
        backgroundColor: '#1e293b',
        titleFont: { size: 13, weight: '600' },
        bodyFont: { size: 12 },
        padding: 12,
        cornerRadius: 8,
        displayColors: false
      }
    },
    scales: {
      x: {
        grid: { display: false, drawBorder: false },
        ticks: { color: '#94a3b8', font: { size: 11 }, maxTicksLimit: 8 }
      },
      y: {
        grid: { color: '#f1f5f9', drawBorder: false },
        ticks: { color: '#94a3b8', font: { size: 11 }, padding: 8 },
        beginAtZero: true
      }
    },
    elements: {
      line: {
        tension: 0.35,
        borderColor: color,
        borderWidth: 2.5,
        backgroundColor: (ctx) => {
          const g = ctx.chart.ctx.createLinearGradient(0, 0, 0, 260)
          g.addColorStop(0, `${color}20`)
          g.addColorStop(1, `${color}02`)
          return g
        },
        fill: true,
        pointRadius: 3,
        pointBackgroundColor: '#fff',
        pointBorderColor: color,
        pointBorderWidth: 2,
        pointHoverRadius: 6
      }
    }
  })

  if (userChartCanvas.value) {
    userChart = new Chart(userChartCanvas.value, {
      type: 'line',
      data: {
        labels: users.labels,
        datasets: [{ data: users.data }]
      },
      options: chartOptions('用户增长', '#4f46e5')
    })
  }

  if (postChartCanvas.value) {
    const postLabels = Object.keys(posts)
    const postData = Object.values(posts)
    postChart = new Chart(postChartCanvas.value, {
      type: 'line',
      data: {
        labels: postLabels,
        datasets: [{ data: postData }]
      },
      options: chartOptions('动态发布', '#059669')
    })
  }
}

async function deletePost(postId) {
  if (!confirm('确认删除这条帖子？')) return
  try {
    await api.delete(`/posts/${postId}`)
    allPosts.value = allPosts.value.filter(p => p.id !== postId)
  } catch (e) { alert(e.message) }
}

function handleLogout() { auth.logout(); router.push('/login') }

function formatDate(d) {
  if (!d) return '-'
  return new Date(d).toLocaleDateString('zh-CN')
}
</script>
