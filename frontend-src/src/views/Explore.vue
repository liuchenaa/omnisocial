<template>
  <div>
    <div class="page-header"><h2>发现好友</h2></div>
    <div class="content-area">
      <div class="search-box">
        <input v-model="keyword" placeholder="搜索用户名..." @input="search" />
      </div>
      <div v-if="results.length > 0">
        <div v-for="user in results" :key="user.id" class="user-list-item">
          <div class="info">
            <div class="post-avatar">{{ (user.nickname || user.username)?.[0] || '?' }}</div>
            <div>
              <div style="font-weight:600;font-size:14px">{{ user.nickname || user.username }}</div>
              <div style="font-size:12px;color:var(--text-muted)">@{{ user.username }}</div>
            </div>
          </div>
          <button v-if="user.id !== auth.user?.id" class="btn-sm primary" @click="addFriend(user.id)">添加好友</button>
        </div>
      </div>
      <div v-else-if="keyword" class="empty-state"><p>未找到相关用户</p></div>
      <div v-else class="empty-state"><p>输入关键词搜索用户</p></div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import api from '../api'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const keyword = ref('')
const results = ref([])
let timer = null

function search() {
  clearTimeout(timer)
  timer = setTimeout(async () => {
    if (!keyword.value.trim()) { results.value = []; return }
    try { results.value = (await api.get('/users/search', { params: { keyword: keyword.value } })).data } catch (e) {}
  }, 300)
}

async function addFriend(userId) {
  try { await api.post(`/friends/request/${userId}`); alert('好友请求已发送！') }
  catch (e) { alert(e.message) }
}
</script>
