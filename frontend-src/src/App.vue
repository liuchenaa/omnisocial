<template>
  <div v-if="isLoginPage">
    <router-view />
  </div>
  <div v-else class="app-shell">
    <Sidebar v-if="showSidebar" />
    <div class="main-content" :style="{ marginLeft: showSidebar ? '' : '0' }">
      <router-view />
    </div>
  </div>
</template>

<script setup>
import { computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from './stores/auth'
import { useChatStore } from './stores/chat'
import Sidebar from './components/Sidebar.vue'

const route = useRoute()
const auth = useAuthStore()
const chat = useChatStore()

const isLoginPage = computed(() => route.path === '/login')
const isAdminPage = computed(() => route.path === '/admin')
const showSidebar = computed(() => !isLoginPage.value && !isAdminPage.value)

// 登录成功后自动连接 WebSocket，退出登录时断开
watch(() => auth.token, (token) => {
  if (token) {
    chat.connect()
    chat.loadFriends()
  } else {
    chat.disconnect()
  }
}, { immediate: true })
</script>
