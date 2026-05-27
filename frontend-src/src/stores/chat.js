import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '../api'
import { useAuthStore } from './auth'

export const useChatStore = defineStore('chat', () => {
  const ws = ref(null)
  const friends = ref([])
  const pendingRequests = ref([])
  const messages = ref([])
  const activeChat = ref(null)
  const unreadCounts = ref({})  // { friendId: count }

  const totalUnread = computed(() =>
    Object.values(unreadCounts.value).reduce((a, b) => a + b, 0)
  )

  function getUnread(friendId) {
    return unreadCounts.value[friendId] || 0
  }

  let reconnectTimer = null

  // ---------- WebSocket ----------
  function connect() {
    const auth = useAuthStore()
    if (!auth.token) return
    if (ws.value && ws.value.readyState === WebSocket.OPEN) return

    const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:'
    ws.value = new WebSocket(`${protocol}//${location.host}/api/chat/ws?token=${auth.token}`)

    ws.value.onmessage = (e) => {
      const data = e.data
      if (data.startsWith('public:')) return

      const colonIdx = data.indexOf(':')
      if (colonIdx === -1) return
      const senderId = parseInt(data.slice(0, colonIdx))
      const content = data.slice(colonIdx + 1)

      const msg = { sender_id: senderId, content, id: Date.now() }

      if (activeChat.value && senderId === activeChat.value.id) {
        messages.value.push(msg)
      } else {
        unreadCounts.value = { ...unreadCounts.value, [senderId]: (unreadCounts.value[senderId] || 0) + 1 }
      }
    }

    ws.value.onclose = () => {
      ws.value = null
      // 3秒后自动重连
      if (auth.token) {
        reconnectTimer = setTimeout(connect, 3000)
      }
    }
  }

  function disconnect() {
    clearTimeout(reconnectTimer)
    reconnectTimer = null
    if (ws.value) {
      ws.value.onclose = null  // 阻止重连
      ws.value.close()
      ws.value = null
    }
  }

  // ---------- 数据加载 ----------
  async function loadFriends() {
    try { friends.value = (await api.get('/friends/list')).data } catch (e) {}
  }

  async function loadRequests() {
    try { pendingRequests.value = (await api.get('/friends/requests')).data } catch (e) {}
  }

  async function acceptFriend(userId) {
    await api.post(`/friends/accept/${userId}`)
    await loadFriends()
    await loadRequests()
  }

  // ---------- 聊天 ----------
  async function openChat(friend) {
    activeChat.value = friend
    unreadCounts.value[friend.id] = 0
    try { messages.value = (await api.get(`/chat/history/${friend.id}`)).data } catch (e) {}
  }

  function sendMessage(content) {
    if (!ws.value || !activeChat.value) return
    ws.value.send(`private|${activeChat.value.id}|${content}`)
    messages.value.push({ sender_id: useAuthStore().user.id, content, id: Date.now() })
  }

  function closeChat() {
    activeChat.value = null
    messages.value = []
  }

  return {
    ws, friends, pendingRequests, messages, activeChat, unreadCounts,
    totalUnread, getUnread,
    connect, disconnect, loadFriends, loadRequests, acceptFriend,
    openChat, sendMessage, closeChat
  }
})
