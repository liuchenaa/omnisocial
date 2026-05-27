<template>
  <div>
    <div class="page-header"><h2>个人主页</h2></div>
    <div class="content-area">
      <div class="profile-layout" v-if="auth.user">
        <!-- 左侧信息卡 -->
        <div class="profile-side">
          <div class="profile-avatar-lg">{{ (auth.user.nickname || auth.user.username)?.[0] || '?' }}</div>
          <div class="profile-name">{{ auth.user.nickname || auth.user.username }}</div>
          <div class="profile-username">@{{ auth.user.username }}</div>
          <div class="profile-signature">{{ auth.user.signature || '这个人很懒，什么都没写...' }}</div>
          <div style="display:flex;flex-direction:column;gap:6px">
            <button class="btn-sm primary" style="width:100%" @click="showNickModal = true">修改昵称</button>
            <button class="btn-sm primary" style="width:100%" @click="showSigModal = true">修改签名</button>
            <button class="btn-sm" style="width:100%;background:var(--danger-light);color:var(--danger)" @click="handleLogout">退出登录</button>
          </div>
          <div class="profile-stats">
            <div class="stat-item"><div class="stat-num">{{ friends.length }}</div><div class="stat-label">好友</div></div>
            <div class="stat-item"><div class="stat-num">{{ myPosts.length }}</div><div class="stat-label">动态</div></div>
          </div>
        </div>

        <!-- 右侧帖子 -->
        <div class="profile-main">
          <h3 style="margin-bottom:12px;font-size:15px;font-weight:600">我的帖子</h3>
          <PostCard
            v-for="post in myPosts" :key="post.id" :post="post" show-delete
            @like="toggleLike" @favorite="toggleFavorite" @delete="deletePost"
          />
          <div v-if="myPosts.length === 0" class="empty-state" style="padding:40px"><p>还没有发布过动态</p></div>
        </div>
      </div>
    </div>

    <div v-if="showNickModal" class="modal-overlay" @click.self="showNickModal = false">
      <div class="modal">
        <h3>修改昵称</h3>
        <div class="form-group">
          <label>账号：<strong>@{{ auth.user?.username }}</strong>（不可修改）</label>
        </div>
        <div class="form-group">
          <label>新昵称</label>
          <input v-model="newNickname" placeholder="输入新昵称" />
        </div>
        <div class="modal-actions">
          <button class="btn-cancel" @click="showNickModal = false">取消</button>
          <button class="btn-submit" @click="updateProfile({ nickname: newNickname })">保存</button>
        </div>
      </div>
    </div>

    <div v-if="showSigModal" class="modal-overlay" @click.self="showSigModal = false">
      <div class="modal">
        <h3>修改签名</h3>
        <textarea v-model="newSignature" placeholder="写一句个性签名..."></textarea>
        <div class="modal-actions">
          <button class="btn-cancel" @click="showSigModal = false">取消</button>
          <button class="btn-submit" @click="updateProfile({ signature: newSignature })">保存</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'
import { useAuthStore } from '../stores/auth'
import PostCard from '../components/PostCard.vue'

const auth = useAuthStore()
const router = useRouter()
const friends = ref([])
const myPosts = ref([])
const showNickModal = ref(false)
const showSigModal = ref(false)
const newNickname = ref('')
const newSignature = ref('')

onMounted(async () => {
  await auth.fetchMe()
  try { friends.value = (await api.get('/friends/list')).data } catch (e) {}
  loadPosts()
})

async function updateProfile(data) {
  const fd = new FormData()
  for (const k of Object.keys(data)) fd.append(k, data[k])
  try {
    await api.put('/users/me', fd); await auth.fetchMe()
    showNickModal.value = false; showSigModal.value = false
  } catch (e) { alert(e.message) }
}

async function toggleLike(postId) { await api.post(`/posts/${postId}/like`); loadPosts() }
async function toggleFavorite(postId) { await api.post(`/posts/${postId}/favorite`); loadPosts() }
async function deletePost(postId) {
  if (!confirm('确认删除？')) return
  await api.delete(`/posts/${postId}`); loadPosts()
}
async function loadPosts() {
  try { myPosts.value = (await api.get('/posts/')).data.filter(p => p.user_id === auth.user?.id) } catch (e) {}
}
function handleLogout() { auth.logout(); router.push('/login') }
</script>
