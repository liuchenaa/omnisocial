<template>
  <div>
    <div class="page-header">
      <h2>动态广场</h2>
      <button class="btn-sm primary" @click="showPostModal = true">发动态</button>
    </div>

    <div class="content-area">
      <PostCard
        v-for="post in posts"
        :key="post.id"
        :post="post"
        :show-delete="auth.user?.role === 'admin' || post.user_id === auth.user?.id"
        @like="toggleLike"
        @favorite="toggleFavorite"
        @comment="openComments"
        @delete="deletePost"
      />
      <div v-if="posts.length === 0" class="empty-state">
        <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" style="margin-bottom:12px"><path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>
        <p>还没有动态，快来发第一条吧</p>
      </div>
    </div>

    <div v-if="showPostModal" class="modal-overlay" @click.self="showPostModal = false">
      <div class="modal">
        <h3>发布动态</h3>
        <textarea v-model="newPost.content" placeholder="分享你的想法..."></textarea>
        <select v-model="newPost.tag" style="margin-top:12px">
          <option value="">选择标签</option>
          <option value="技术">技术</option>
          <option value="生活">生活</option>
          <option value="艺术">艺术</option>
          <option value="活动">活动</option>
        </select>
        <div class="modal-actions">
          <button class="btn-cancel" @click="showPostModal = false">取消</button>
          <button class="btn-submit" @click="createPost" :disabled="!newPost.content.trim()">发布</button>
        </div>
      </div>
    </div>

    <div v-if="commentPost" class="modal-overlay" @click.self="commentPost = null">
      <div class="modal">
        <h3>评论</h3>
        <div v-if="comments.length === 0" style="color:var(--text-muted);padding:16px 0">暂无评论</div>
        <div v-for="c in comments" :key="c.id" style="padding:8px 0;border-bottom:1px solid var(--border)">
          <strong>{{ c.author_name }}</strong>
          <span style="color:var(--text-muted);font-size:12px;margin-left:8px">{{ timeAgo(c.created_at) }}</span>
          <p style="margin-top:4px">{{ c.content }}</p>
        </div>
        <div style="display:flex;gap:8px;margin-top:12px">
          <input v-model="newComment" placeholder="写评论..." style="flex:1;padding:8px;border:1px solid var(--border);border-radius:8px;outline:none" @keyup.enter="addComment">
          <button class="btn-submit" @click="addComment">发送</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api'
import { useAuthStore } from '../stores/auth'
import PostCard from '../components/PostCard.vue'

const auth = useAuthStore()
const posts = ref([])
const showPostModal = ref(false)
const commentPost = ref(null)
const comments = ref([])
const newComment = ref('')
const newPost = ref({ content: '', tag: '' })

onMounted(async () => {
  await auth.fetchMe()
  loadPosts()
})

async function loadPosts() {
  try { posts.value = (await api.get('/posts/')).data } catch (e) {}
}

async function createPost() {
  if (!newPost.value.content.trim()) return
  try {
    await api.post('/posts/', { content: newPost.value.content, tag: newPost.value.tag, image: '' })
    newPost.value = { content: '', tag: '' }
    showPostModal.value = false
    loadPosts()
  } catch (e) { alert(e.message) }
}

async function toggleLike(postId) {
  await api.post(`/posts/${postId}/like`); loadPosts()
}

async function toggleFavorite(postId) {
  await api.post(`/posts/${postId}/favorite`); loadPosts()
}

async function openComments(post) {
  commentPost.value = post
  try { comments.value = (await api.get(`/posts/${post.id}/comments`)).data } catch (e) {}
}

async function addComment() {
  if (!newComment.value.trim() || !commentPost.value) return
  await api.post(`/posts/${commentPost.value.id}/comments`, { content: newComment.value })
  newComment.value = ''
  openComments(commentPost.value)
}

async function deletePost(postId) {
  if (!confirm('确认删除这条动态？')) return
  await api.delete(`/posts/${postId}`); loadPosts()
}

function timeAgo(dateStr) {
  if (!dateStr) return ''
  const diff = Date.now() - new Date(dateStr).getTime()
  const mins = Math.floor(diff / 60000)
  if (mins < 1) return '刚刚'
  if (mins < 60) return `${mins}分钟前`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}小时前`
  return new Date(dateStr).toLocaleDateString('zh-CN')
}
</script>
