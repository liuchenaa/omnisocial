<template>
  <div class="login-page">
    <div class="login-card">

      <!-- ========== 管理员登录界面 ========== -->
      <template v-if="isAdminMode">
        <div style="text-align:center;margin-bottom:24px">
          <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#4f46e5" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" style="margin-bottom:8px"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
          <h1>管理员登录</h1>
          <p class="subtitle">仅限系统管理员使用</p>
        </div>

        <div v-if="alertMsg" class="alert" :class="alertType">{{ alertMsg }}</div>

        <form @submit.prevent="handleAdminLogin">
          <div class="form-group">
            <label>管理员账号</label>
            <input v-model="form.username" type="text" placeholder="请输入管理员账号" required />
          </div>
          <div class="form-group">
            <label>管理员密码</label>
            <input v-model="form.password" type="password" placeholder="请输入管理员密码" required />
          </div>
          <button type="submit" class="btn btn-primary" :disabled="loading">
            {{ loading ? '验证中...' : '管理员登录' }}
          </button>
        </form>

        <div class="switch-link">
          <a @click="isAdminMode = false; clearForm()">← 返回用户登录</a>
        </div>
      </template>

      <!-- ========== 用户登录/注册界面 ========== -->
      <template v-else>
        <h1>OmniSocial</h1>
        <p class="subtitle">全能社交系统 · 基于论文《多功能社交系统的设计与实现》</p>
        <h3>{{ isRegister ? '注册新账号' : '欢迎回来' }}</h3>

        <div v-if="alertMsg" class="alert" :class="alertType">{{ alertMsg }}</div>

        <form @submit.prevent="handleSubmit">
          <div class="form-group">
            <label>账号</label>
            <input v-model="form.username" type="text" placeholder="请输入账号名（不是昵称）" required />
          </div>

          <div v-if="isRegister" class="form-group">
            <label>昵称</label>
            <input v-model="form.nickname" type="text" placeholder="给自己起个昵称" />
          </div>

          <div class="form-group">
            <label>密码</label>
            <input v-model="form.password" type="password" placeholder="请输入密码" required />
          </div>

          <button type="submit" class="btn btn-primary" :disabled="loading">
            {{ loading ? '请稍候...' : (isRegister ? '注册' : '登录') }}
          </button>
        </form>

        <div class="switch-link" style="margin-bottom:12px">
          <span v-if="!isRegister">还没有账号？</span>
          <span v-else>已有账号？</span>
          <a @click="toggleMode">{{ isRegister ? '去登录' : '立即注册 →' }}</a>
        </div>

        <!-- 管理员入口按钮 -->
        <div class="admin-entry" @click="isAdminMode = true; clearForm()">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0110 0v4"/></svg>
          <span>管理员登录</span>
        </div>
      </template>

    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()

const isAdminMode = ref(false)
const isRegister = ref(false)
const loading = ref(false)
const alertMsg = ref('')
const alertType = ref('alert-success')

const form = reactive({
  username: '',
  password: '',
  nickname: ''
})

function clearForm() {
  alertMsg.value = ''
  form.username = ''
  form.password = ''
  form.nickname = ''
}

function showAlert(msg, type = 'alert-error') {
  alertMsg.value = msg
  alertType.value = type
  setTimeout(() => { alertMsg.value = '' }, 5000)
}

function toggleMode() {
  isRegister.value = !isRegister.value
  clearForm()
}

async function handleSubmit() {
  if (!form.username.trim()) { showAlert('请输入账号名'); return }
  if (!form.password) { showAlert('请输入密码'); return }

  loading.value = true
  alertMsg.value = ''

  try {
    if (isRegister.value) {
      const res = await auth.register(form.username.trim(), form.password, form.nickname.trim())
      showAlert('注册成功！欢迎加入 OmniSocial', 'alert-success')
      setTimeout(() => router.push('/'), 800)
    } else {
      const res = await auth.login(form.username.trim(), form.password, 'user')
      showAlert(`登录成功！欢迎回来，${res.nickname || res.username}`, 'alert-success')
      setTimeout(() => router.push('/'), 800)
    }
  } catch (err) {
    showAlert(err.message || '操作失败', 'alert-error')
  } finally {
    loading.value = false
  }
}

async function handleAdminLogin() {
  if (!form.username.trim()) { showAlert('请输入管理员账号'); return }
  if (!form.password) { showAlert('请输入管理员密码'); return }

  loading.value = true
  alertMsg.value = ''

  try {
    const res = await auth.login(form.username.trim(), form.password, 'admin')
    showAlert('管理员登录成功', 'alert-success')
    setTimeout(() => router.push('/admin'), 800)
  } catch (err) {
    showAlert(err.message || '管理员登录失败', 'alert-error')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.admin-entry {
  display: flex; align-items: center; justify-content: center; gap: 8px;
  padding: 10px; border: 1px dashed #ccc; border-radius: 8px;
  cursor: pointer; color: #999; font-size: 13px; transition: all 0.2s;
}
.admin-entry:hover { border-color: #e74c3c; color: #e74c3c; background: #fff5f5; }
</style>
