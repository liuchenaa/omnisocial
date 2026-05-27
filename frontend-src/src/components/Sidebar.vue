<template>
  <aside class="sidebar">
    <div class="sidebar-brand">
      <h1>OmniSocial</h1>
      <div class="sub">全能社交系统</div>
    </div>

    <nav class="sidebar-nav">
      <router-link
        v-for="item in navItems"
        :key="item.path"
        :to="item.path"
        class="sidebar-item"
        active-class="active"
      >
        <span class="nav-icon-wrap">
          <component :is="item.icon" />
          <span v-if="item.badge && item.badge > 0" class="nav-badge">{{ item.badge }}</span>
        </span>
        <span>{{ item.label }}</span>
      </router-link>
    </nav>

    <div class="sidebar-footer">
      <div class="sidebar-user">
        <div class="sidebar-avatar">{{ initial }}</div>
        <div class="sidebar-user-info">
          <div class="sidebar-user-name">{{ auth.user?.nickname || auth.user?.username }}</div>
          <div class="sidebar-user-id">@{{ auth.user?.username }}</div>
        </div>
        <button class="sidebar-logout" title="退出登录" @click="handleLogout">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 21H5a2 2 0 01-2-2V5a2 2 0 012-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>
        </button>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { computed, h } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { useChatStore } from '../stores/chat'

const auth = useAuthStore()
const chat = useChatStore()
const router = useRouter()

const initial = computed(() => (auth.user?.nickname || auth.user?.username || '?')[0])

const navItems = computed(() => {
  const list = [
    { path: '/', label: '动态广场', icon: iconHome },
    { path: '/explore', label: '发现好友', icon: iconSearch },
    { path: '/messages', label: '消息', icon: iconMessage, badge: chat.totalUnread },
    { path: '/profile', label: '个人主页', icon: iconUser },
    { path: '/settings', label: '设置', icon: iconSettings },
  ]
  return list
})

function handleLogout() {
  auth.logout()
  router.push('/login')
}

const svg = (d) => ({
  render() { return h('svg', { width: 20, height: 20, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': 1.5, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, [h('path', { d })]) }
})

const iconHome = svg('M3 9l9-7 9 7v11a2 2 0 01-2 2H5a2 2 0 01-2-2z M9 22V12h6v10')
const iconSearch = svg('M21 21l-4.35-4.35 M11 19a8 8 0 100-16 8 8 0 000 16z')
const iconMessage = svg('M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z')
const iconUser = svg('M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2 M12 3a4 4 0 100 8 4 4 0 000-8z')
const iconSettings = svg('M12 15a3 3 0 100-6 3 3 0 000 6z M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 010 2.83 2 2 0 01-2.83 0l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 01-4 0v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 01-2.83-2.83l.06-.06A1.65 1.65 0 004.68 15a1.65 1.65 0 00-1.51-1H3a2 2 0 010-4h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 012.83-2.83l.06.06A1.65 1.65 0 009 4.68a1.65 1.65 0 001-1.51V3a2 2 0 014 0v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 012.83 2.83l-.06.06A1.65 1.65 0 0019.4 9a1.65 1.65 0 001.51 1H21a2 2 0 010 4h-.09a1.65 1.65 0 00-1.51 1z')
</script>

<style scoped>
.nav-icon-wrap {
  position: relative;
  display: inline-flex;
}
.nav-badge {
  position: absolute;
  top: -6px;
  right: -8px;
  min-width: 18px;
  height: 18px;
  border-radius: 9px;
  background: #dc2626;
  color: #fff;
  font-size: 11px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 4px;
  line-height: 1;
  box-shadow: 0 0 0 2px var(--surface);
}
</style>
