<template>
  <div class="chat-layout">
    <!-- 左侧好友列表 -->
    <div class="chat-sidebar">
      <div class="tabs" style="position:sticky;top:0;z-index:2">
        <div class="tab" :class="{ active: tab === 'chats' }" @click="tab = 'chats'">聊天</div>
        <div class="tab" :class="{ active: tab === 'requests' }" @click="tab = 'requests'">好友请求</div>
      </div>

      <template v-if="tab === 'chats'">
        <div v-if="chat.friends.length === 0" style="padding:40px 20px;text-align:center;color:var(--text-muted);font-size:13px">暂无好友</div>
        <div
          v-for="friend in chat.friends" :key="friend.id"
          class="chat-contact"
          :class="{ active: chat.activeChat?.id === friend.id }"
          @click="chat.openChat(friend)"
        >
          <div class="contact-avatar-wrap">
            <div class="sidebar-avatar">{{ (friend.nickname || friend.username)?.[0] }}</div>
            <span v-if="chat.getUnread(friend.id) > 0" class="unread-badge">{{ chat.getUnread(friend.id) }}</span>
          </div>
          <div style="flex:1;min-width:0">
            <div style="font-weight:600;font-size:13px">{{ friend.nickname || friend.username }}</div>
            <div style="font-size:11px;color:var(--text-muted)">@{{ friend.username }}</div>
          </div>
        </div>
      </template>

      <template v-else>
        <div v-if="chat.pendingRequests.length === 0" style="padding:40px 20px;text-align:center;color:var(--text-muted);font-size:13px">没有待处理的好友请求</div>
        <div v-for="req in chat.pendingRequests" :key="req.id" class="chat-contact">
          <div class="sidebar-avatar">{{ (req.nickname || req.username)?.[0] }}</div>
          <div style="flex:1">
            <div style="font-weight:600;font-size:13px">{{ req.nickname || req.username }}</div>
            <div style="font-size:11px;color:var(--text-muted)">@{{ req.username }}</div>
          </div>
          <button class="btn-sm primary" @click="chat.acceptFriend(req.id)">接受</button>
        </div>
      </template>
    </div>

    <!-- 右侧聊天区 -->
    <div class="chat-main">
      <template v-if="chat.activeChat">
        <div class="page-header" style="border-bottom:1px solid var(--border)">
          <div style="display:flex;align-items:center;gap:10px">
            <div class="sidebar-avatar">{{ (chat.activeChat.nickname || chat.activeChat.username)?.[0] }}</div>
            <div>
              <div style="font-weight:600;font-size:14px">{{ chat.activeChat.nickname || chat.activeChat.username }}</div>
              <div style="font-size:12px;color:var(--text-muted)">@{{ chat.activeChat.username }}</div>
            </div>
          </div>
        </div>
        <div class="chat-messages" ref="chatContainer">
          <div v-if="chat.messages.length === 0" class="empty-state" style="padding:60px 20px"><p>开始聊天吧</p></div>
          <div v-for="msg in chat.messages" :key="msg.id" class="chat-bubble" :class="msg.sender_id === auth.user?.id ? 'me' : 'other'">{{ msg.content }}</div>
        </div>
        <div class="chat-input-area">
          <input v-model="chatInput" placeholder="输入消息..." @keyup.enter="send" />
          <button @click="send">发送</button>
        </div>
      </template>
      <template v-else>
        <div class="empty-state" style="padding:120px 20px">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" style="margin-bottom:12px"><path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z"/></svg>
          <p>选择一个好友开始聊天</p>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import { useAuthStore } from '../stores/auth'
import { useChatStore } from '../stores/chat'

const auth = useAuthStore()
const chat = useChatStore()
const tab = ref('chats')
const chatInput = ref('')
const chatContainer = ref(null)

onMounted(() => {
  chat.loadFriends()
  chat.loadRequests()
})

// 新消息时自动滚到底部
watch(() => chat.messages.length, () => {
  nextTick(() => {
    if (chatContainer.value) {
      chatContainer.value.scrollTop = chatContainer.value.scrollHeight
    }
  })
})

function send() {
  if (!chatInput.value.trim()) return
  chat.sendMessage(chatInput.value)
  chatInput.value = ''
}
</script>

<style scoped>
.contact-avatar-wrap {
  position: relative;
  flex-shrink: 0;
}
.unread-badge {
  position: absolute;
  top: -4px;
  right: -4px;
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
  padding: 0 5px;
  line-height: 1;
  box-shadow: 0 0 0 2px #fff;
}
</style>
