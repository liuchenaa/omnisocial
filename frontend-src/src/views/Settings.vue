<template>
  <div>
    <div class="page-header"><h2>设置</h2></div>
    <div class="content-area" style="max-width:600px">
      <div class="settings-section">
        <h3>主题切换</h3>
        <div class="theme-options">
          <div class="theme-btn theme-default" :class="{ active: theme === 'default' }" @click="setTheme('default')" title="蓝紫"></div>
          <div class="theme-btn theme-gold" :class="{ active: theme === 'gold' }" @click="setTheme('gold')" title="暗金"></div>
          <div class="theme-btn theme-green" :class="{ active: theme === 'green' }" @click="setTheme('green')" title="翠绿"></div>
        </div>
      </div>

      <div class="settings-section">
        <h3>默认发帖标签</h3>
        <select v-model="defaultTag" @change="saveTag" style="padding:8px 12px;border:1px solid var(--border);border-radius:8px;font-size:14px;width:200px">
          <option value="">无</option>
          <option value="技术">技术</option>
          <option value="生活">生活</option>
          <option value="艺术">艺术</option>
          <option value="活动">活动</option>
        </select>
      </div>

      <div class="settings-section">
        <h3>关于</h3>
        <p style="font-size:13px;color:var(--text-secondary);line-height:1.8">
          OmniSocial 全能社交系统 v2.0<br />
          基于论文《多功能社交系统的设计与实现》<br />
          技术栈：FastAPI + Vue3 + WebSocket<br />
          学号：2022-1-220320123 · 刘玉柱
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const theme = ref('default')
const defaultTag = ref('')

onMounted(async () => {
  await auth.fetchMe()
  if (auth.user) {
    theme.value = auth.user.theme || 'default'
    defaultTag.value = auth.user.default_tag || ''
    applyTheme()
  }
})

function applyTheme() { document.body.className = theme.value === 'default' ? '' : `theme-${theme.value}` }
async function setTheme(t) {
  theme.value = t; applyTheme()
  const fd = new FormData(); fd.append('theme', t)
  try { await api.put('/users/me', fd); auth.fetchMe() } catch (e) {}
}
async function saveTag() {
  const fd = new FormData(); fd.append('default_tag', defaultTag.value)
  try { await api.put('/users/me', fd); auth.fetchMe() } catch (e) {}
}
</script>
