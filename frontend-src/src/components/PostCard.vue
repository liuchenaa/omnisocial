<template>
  <div class="post-card">
    <div class="post-header">
      <div class="post-avatar">{{ post.author_name?.[0] || '?' }}</div>
      <div>
        <div class="post-author">{{ post.author_name }}</div>
        <div class="post-time">{{ timeAgo(post.created_at) }}</div>
      </div>
      <div style="margin-left:auto" v-if="showDelete">
        <button class="btn-sm danger" @click="$emit('delete', post.id)">删除</button>
      </div>
    </div>
    <div class="post-content">{{ post.content }}</div>
    <span v-if="post.tag" class="post-tag">{{ post.tag }}</span>
    <div class="post-actions">
      <button class="action-btn" :class="{ liked: post.liked_by_me }" @click="$emit('like', post.id)">
        <svg width="16" height="16" viewBox="0 0 24 24" :fill="post.liked_by_me ? '#e11d48' : 'none'" :stroke="post.liked_by_me ? '#e11d48' : 'currentColor'" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M20.84 4.61a5.5 5.5 0 00-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 00-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 000-7.78z"/></svg>
        <span class="count">{{ post.likes_count || 0 }}</span>
      </button>
      <button class="action-btn" :class="{ favorited: post.favorite_of_me }" @click="$emit('favorite', post.id)">
        <svg width="16" height="16" viewBox="0 0 24 24" :fill="post.favorite_of_me ? '#d97706' : 'none'" :stroke="post.favorite_of_me ? '#d97706' : 'currentColor'" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
        <span class="count">{{ post.favorites_count || 0 }}</span>
      </button>
      <button class="action-btn" @click="$emit('comment', post)">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z"/></svg>
        <span class="count">{{ post.comments_count || 0 }}</span>
      </button>
    </div>
  </div>
</template>

<script setup>
defineProps({
  post: { type: Object, required: true },
  showDelete: { type: Boolean, default: false }
})
defineEmits(['like', 'favorite', 'comment', 'delete'])

function timeAgo(dateStr) {
  if (!dateStr) return ''
  const diff = Date.now() - new Date(dateStr).getTime()
  const mins = Math.floor(diff / 60000)
  if (mins < 1) return '刚刚'
  if (mins < 60) return `${mins}分钟前`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}小时前`
  const days = Math.floor(hours / 24)
  if (days < 7) return `${days}天前`
  return new Date(dateStr).toLocaleDateString('zh-CN')
}
</script>
